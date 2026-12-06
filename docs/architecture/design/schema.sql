-- Thiết kế vật lý đề xuất, CHƯA phải migration Flyway đã áp dụng.
-- Mục tiêu PostgreSQL 17 + PostGIS 3.6. Chưa kiểm thử extension/giao dịch.
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE EXTENSION IF NOT EXISTS unaccent;

-- identity quản lý người dùng, session family, refresh token và biên nhận xóa.
CREATE TABLE users (
 id uuid PRIMARY KEY, email_normalized varchar(254) NOT NULL UNIQUE,
 password_hash varchar(255) NOT NULL,
 status varchar(16) NOT NULL CHECK (status IN ('ACTIVE','DISABLED')),
 role varchar(16) NOT NULL DEFAULT 'USER' CHECK (role IN ('USER','OPERATOR')),
 created_at timestamptz NOT NULL DEFAULT now(), updated_at timestamptz NOT NULL DEFAULT now(),
 CHECK (length(btrim(email_normalized)) > 0)
);
CREATE TABLE session_families (
 id uuid PRIMARY KEY, user_id uuid NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
 created_at timestamptz NOT NULL, expires_at timestamptz NOT NULL,
 revoked_at timestamptz, CHECK (expires_at > created_at), UNIQUE(id,user_id)
);
CREATE INDEX ix_family_user ON session_families(user_id,id);
CREATE TABLE refresh_sessions (
 id uuid PRIMARY KEY, family_id uuid NOT NULL REFERENCES session_families(id) ON DELETE RESTRICT,
 generation integer NOT NULL CHECK(generation>=0), token_hash bytea NOT NULL UNIQUE,
 hash_key_id varchar(32) NOT NULL, created_at timestamptz NOT NULL,
 expires_at timestamptz NOT NULL, consumed_at timestamptz,
 UNIQUE(family_id,generation), CHECK(expires_at>created_at), CHECK(octet_length(token_hash)=32)
);
CREATE INDEX ix_token_expiry ON refresh_sessions(expires_at);
-- Biên nhận tối thiểu còn lại sau khi xóa tài khoản để đối soát bản sao lưu khi khôi phục.
-- Không giữ FK người dùng, email, token hay định danh có thể đảo ngược tại đây.
CREATE TABLE deletion_receipts (
 id uuid PRIMARY KEY, user_id uuid NOT NULL, deleted_at timestamptz NOT NULL,
 retention_until timestamptz NOT NULL,
 CHECK(retention_until > deleted_at)
);
CREATE INDEX ix_deletion_receipts_retention ON deletion_receipts(retention_until);

-- profile quản lý tùy chọn; chưa có bản ghi tương ứng với phiên bản API 0.
CREATE TABLE user_preferences (
 user_id uuid PRIMARY KEY REFERENCES users(id) ON DELETE RESTRICT,
 favorite_cuisines text[] NOT NULL DEFAULT '{}', dietary_preferences text[] NOT NULL DEFAULT '{}',
 max_budget_vnd integer CHECK(max_budget_vnd BETWEEN 0 AND 10000000),
 version bigint NOT NULL CHECK(version>0), updated_at timestamptz NOT NULL,
 CHECK(cardinality(favorite_cuisines)<=20), CHECK(cardinality(dietary_preferences)<=20)
);
-- favorites chỉ lưu tham chiếu, không lưu bản chụp nội dung nhà cung cấp.
CREATE TABLE favorite_places (
 id uuid PRIMARY KEY, user_id uuid NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
 provider varchar(32) NOT NULL CHECK(provider IN ('GOOGLE_PLACES','FOODRADAR_OWNED','SYNTHETIC')),
 provider_place_id varchar(255) NOT NULL CHECK(length(btrim(provider_place_id))>0),
 created_at timestamptz NOT NULL,
 CONSTRAINT uq_favorite_reference UNIQUE(user_id,provider,provider_place_id)
);
CREATE INDEX ix_favorite_page ON favorite_places(user_id,created_at DESC,id DESC);

-- catalog quản lý các bảng source/dataset/place dưới đây.
CREATE TABLE data_sources (
 id uuid PRIMARY KEY, name text NOT NULL,
 kind varchar(16) NOT NULL CHECK(kind IN ('OWNED','PARTNER','OSM','SYNTHETIC')),
 status varchar(16) NOT NULL CHECK(status IN ('APPROVED','REVOKED')),
 license_uri text NOT NULL, evidence_sha256 char(64) NOT NULL,
 attribution text NOT NULL, permitted_use jsonb NOT NULL,
 permission_expires_at timestamptz, reviewed_at timestamptz NOT NULL,
 CHECK(jsonb_typeof(permitted_use)='object')
);
CREATE TABLE datasets (
 id uuid PRIMARY KEY, source_id uuid NOT NULL REFERENCES data_sources(id) ON DELETE RESTRICT,
 name text NOT NULL, active_version_id uuid,
 environment varchar(16) NOT NULL CHECK(environment IN ('DEMO','PRIVATE','PUBLIC'))
);
CREATE TABLE dataset_versions (
 id uuid PRIMARY KEY, dataset_id uuid NOT NULL REFERENCES datasets(id) ON DELETE RESTRICT,
 state varchar(16) NOT NULL CHECK(state IN ('STAGING','ACTIVE','RETIRED','FAILED')),
 content_sha256 char(64) NOT NULL, normalization_version varchar(40) NOT NULL,
 taxonomy_version varchar(40) NOT NULL,
 created_at timestamptz NOT NULL, published_at timestamptz, retired_at timestamptz,
 UNIQUE(dataset_id,id),
 CHECK ((state='RETIRED') = (retired_at IS NOT NULL))
);
ALTER TABLE datasets ADD CONSTRAINT fk_active_version
 FOREIGN KEY(id,active_version_id) REFERENCES dataset_versions(dataset_id,id) ON DELETE RESTRICT;
CREATE UNIQUE INDEX uq_active_version ON dataset_versions(dataset_id) WHERE state='ACTIVE';
CREATE TABLE place_source_references (
 place_id uuid PRIMARY KEY, dataset_id uuid NOT NULL REFERENCES datasets(id) ON DELETE RESTRICT,
 external_id varchar(255) NOT NULL, UNIQUE(dataset_id,external_id), UNIQUE(dataset_id,place_id)
);
CREATE TABLE owned_places (
 dataset_id uuid NOT NULL, dataset_version_id uuid NOT NULL, place_id uuid NOT NULL,
 display_name varchar(255) NOT NULL, normalized_name text NOT NULL,
 place_type varchar(16) NOT NULL CHECK(place_type IN ('restaurant','cafe','bakery')),
 location geography(Point,4326) NOT NULL, timezone varchar(64) NOT NULL DEFAULT 'Asia/Ho_Chi_Minh',
 rating numeric(2,1), rating_count integer, rating_valid_until timestamptz,
 price_min_vnd integer, price_max_vnd integer, price_valid_until timestamptz,
 hours_valid_from date, hours_valid_through date,
 field_provenance jsonb NOT NULL, row_sha256 char(64) NOT NULL, observed_at timestamptz NOT NULL,
 PRIMARY KEY(dataset_version_id,place_id),
 FOREIGN KEY(dataset_id,dataset_version_id) REFERENCES dataset_versions(dataset_id,id) ON DELETE RESTRICT,
 FOREIGN KEY(dataset_id,place_id) REFERENCES place_source_references(dataset_id,place_id) ON DELETE RESTRICT,
 CHECK(length(btrim(display_name))>0), CHECK(jsonb_typeof(field_provenance)='object'),
 CHECK((rating IS NULL AND rating_count IS NULL AND rating_valid_until IS NULL) OR
       (rating IS NOT NULL AND rating BETWEEN 0 AND 5 AND rating_count IS NOT NULL AND rating_count>0 AND rating_valid_until IS NOT NULL)),
 CHECK((price_min_vnd IS NULL AND price_max_vnd IS NULL AND price_valid_until IS NULL) OR
       (price_min_vnd IS NOT NULL AND price_max_vnd IS NOT NULL AND price_min_vnd>=0 AND
        price_max_vnd>=price_min_vnd AND price_max_vnd<=10000000 AND price_valid_until IS NOT NULL)),
 CHECK((hours_valid_from IS NULL AND hours_valid_through IS NULL) OR
       (hours_valid_from IS NOT NULL AND hours_valid_through IS NOT NULL AND hours_valid_through>=hours_valid_from))
);
CREATE INDEX ix_place_location ON owned_places USING gist(location);
CREATE INDEX ix_place_name ON owned_places USING gin(normalized_name gin_trgm_ops);
CREATE INDEX ix_place_version_type ON owned_places(dataset_version_id,place_type,place_id);
CREATE TABLE food_categories (
 id varchar(40) PRIMARY KEY, kind varchar(16) NOT NULL CHECK(kind IN ('CUISINE','DIETARY','CATEGORY')),
 display_name text NOT NULL, normalized_aliases text[] NOT NULL DEFAULT '{}', taxonomy_version varchar(40) NOT NULL
);
-- Taxonomy v1 chỉ được seed có phiên bản; runtime role không được UPDATE/DELETE hoặc tái dùng ID.
-- dataset_versions.taxonomy_version phải trùng seed và cấu hình ranking tại lúc nhập/công bố.
CREATE TABLE place_categories (
 dataset_version_id uuid NOT NULL, place_id uuid NOT NULL, category_id varchar(40) NOT NULL REFERENCES food_categories(id),
 PRIMARY KEY(dataset_version_id,place_id,category_id),
 FOREIGN KEY(dataset_version_id,place_id) REFERENCES owned_places(dataset_version_id,place_id) ON DELETE CASCADE
);
CREATE INDEX ix_category_candidates ON place_categories(category_id,dataset_version_id,place_id);
CREATE TABLE place_opening_hours (
 dataset_version_id uuid NOT NULL, place_id uuid NOT NULL,
 weekday smallint NOT NULL CHECK(weekday BETWEEN 1 AND 7),
 opens_minute smallint NOT NULL CHECK(opens_minute BETWEEN 0 AND 1439),
 closes_minute smallint NOT NULL CHECK(closes_minute BETWEEN 1 AND 1440),
 PRIMARY KEY(dataset_version_id,place_id,weekday,opens_minute), CHECK(closes_minute>opens_minute),
 FOREIGN KEY(dataset_version_id,place_id) REFERENCES owned_places(dataset_version_id,place_id) ON DELETE CASCADE
);
CREATE TABLE place_opening_exceptions (
 dataset_version_id uuid NOT NULL, place_id uuid NOT NULL, local_date date NOT NULL,
 intervals jsonb NOT NULL, -- bounded validated array of [startMinute,endMinute]; [] means closed
 PRIMARY KEY(dataset_version_id,place_id,local_date), CHECK(jsonb_typeof(intervals)='array'),
 FOREIGN KEY(dataset_version_id,place_id) REFERENCES owned_places(dataset_version_id,place_id) ON DELETE CASCADE
);

-- ingestion quản lý artifact và job. Tham chiếu định danh operator được đặt null
-- tường minh qua ingestion.contract khi xóa tài khoản, không dựa vào FK cascade.
CREATE TABLE import_artifacts (
 id uuid PRIMARY KEY, owner_id uuid REFERENCES users(id) ON DELETE RESTRICT,
 storage_key text NOT NULL UNIQUE, content_sha256 char(64) NOT NULL,
 size_bytes bigint NOT NULL CHECK(size_bytes BETWEEN 1 AND 104857600),
 expires_at timestamptz NOT NULL, format varchar(16) NOT NULL CHECK(format='NDJSON_V1'),
 file_deleted_at timestamptz -- chỉ ghi sau khi đã xóa hoặc xác minh file vắng
);
CREATE TABLE import_jobs (
 id uuid PRIMARY KEY, requested_by uuid REFERENCES users(id) ON DELETE RESTRICT,
 artifact_id uuid NOT NULL REFERENCES import_artifacts(id) ON DELETE RESTRICT,
 dataset_id uuid NOT NULL REFERENCES datasets(id) ON DELETE RESTRICT,
 dataset_version_id uuid NOT NULL UNIQUE REFERENCES dataset_versions(id) ON DELETE RESTRICT,
 base_version_id uuid, idempotency_key varchar(128) NOT NULL, request_sha256 char(64) NOT NULL,
 state varchar(16) NOT NULL CHECK(state IN ('PENDING','RUNNING','RETRYING','COMPLETED','FAILED')),
 attempt integer NOT NULL DEFAULT 0 CHECK(attempt BETWEEN 0 AND 5),
 lease_owner uuid, lease_generation bigint NOT NULL DEFAULT 0 CHECK(lease_generation>=0),
 lease_until timestamptz, next_attempt_at timestamptz NOT NULL,
 checkpoint_line bigint NOT NULL DEFAULT 0 CHECK(checkpoint_line>=0),
 processed bigint NOT NULL DEFAULT 0, accepted bigint NOT NULL DEFAULT 0,
 rejected bigint NOT NULL DEFAULT 0, duplicates bigint NOT NULL DEFAULT 0,
 failure_code varchar(64), retryable boolean NOT NULL DEFAULT false,
 retry_requests integer NOT NULL DEFAULT 0 CHECK(retry_requests BETWEEN 0 AND 3),
 created_at timestamptz NOT NULL, updated_at timestamptz NOT NULL,
 UNIQUE(requested_by,idempotency_key),
 FOREIGN KEY(dataset_id,dataset_version_id) REFERENCES dataset_versions(dataset_id,id) ON DELETE RESTRICT,
 FOREIGN KEY(dataset_id,base_version_id) REFERENCES dataset_versions(dataset_id,id) ON DELETE RESTRICT,
 CHECK(processed=accepted+rejected+duplicates), CHECK(accepted>=0 AND rejected>=0 AND duplicates>=0),
 CHECK((state='RUNNING' AND lease_owner IS NOT NULL AND lease_until IS NOT NULL) OR
       (state<>'RUNNING' AND lease_owner IS NULL AND lease_until IS NULL))
);
CREATE UNIQUE INDEX uq_dataset_inflight_job ON import_jobs(dataset_id)
 WHERE state IN ('PENDING','RUNNING','RETRYING');
CREATE INDEX ix_job_ready ON import_jobs(next_attempt_at,created_at,id) WHERE state IN ('PENDING','RETRYING');
CREATE INDEX ix_job_expired_lease ON import_jobs(lease_until) WHERE state='RUNNING';

-- discovery quản lý xét duyệt yêu cầu bền vững, không đối soát hóa đơn thực tế ước tính.
CREATE TABLE provider_budgets (
 period_kind varchar(8) NOT NULL CHECK(period_kind IN ('DAY','MONTH')),
 period_start date NOT NULL, sku_profile varchar(40) NOT NULL,
 reserved_calls bigint NOT NULL DEFAULT 0 CHECK(reserved_calls>=0),
 cap_calls bigint NOT NULL CHECK(cap_calls>=0), PRIMARY KEY(period_kind,period_start,sku_profile),
 CHECK(reserved_calls<=cap_calls)
);
-- Không có bảng user_interactions, outbox_events, processed_events hay xếp hạng có thể sửa:
-- chưa có trường hợp kinh doanh được chọn. Cấu hình xếp hạng có phiên bản trong Git.
