# FoodRadar — rà soát cuối thiết kế v1

Ngày rà soát: 06-12-2026 (Asia/Saigon). Phạm vi: tài liệu thiết kế trên HEAD gốc `84e4e01735ecd0f9dc5b30aa068fe482065a04a9`; không sửa ứng dụng, không chạy runtime. Baseline v1 được chủ dự án chấp thuận 04-12-2026; các amendment có tính quyết định ở đây **Approved by Owner ngày 06-12-2026**. “Resolved in design” chỉ nói tài liệu đã mô tả cách xử lý, không chứng minh PostgreSQL/Redis/Java chạy đúng.

## Ma trận 14 vấn đề

| Issue ID | Severity | Original Problem | Selected Solution | Affected Files | Validation Evidence | Status |
|---|---|---|---|---|---|---|
| P0-01 | P0 | Hai migration V1, thứ tự FK không rõ | [LLD-08](lld/08-database-design.md): V1 identity → V2 profile/favorites → V3 catalog/extensions/FK → V4 ingestion → V5 budgets; seed taxonomy có phiên bản | [LLD-08](lld/08-database-design.md) | Rà soát tĩnh; SQL/Flyway **NOT_RUN** | REQUIRES_TECHNICAL_SPIKE |
| P0-02 | P0 | Đếm queue rồi insert có race, vượt 100 | [LLD-14](lld/14-ingestion-jobs.md), [schema](design/schema.sql), [OpenAPI](../openapi.yaml): advisory xact lock, đếm sau khóa, mọi chuyển tăng non-terminal cùng admission, replay key trước capacity | [LLD-14](lld/14-ingestion-jobs.md), [schema](design/schema.sql), [OpenAPI](../openapi.yaml) | Test 101 concurrent/retry/full **NOT_RUN** | APPROVED_BY_OWNER_2026-12-06 |
| P0-03 | P0 | Sửa taxonomy tại chỗ đổi nghĩa snapshot cũ | [LLD-08](lld/08-database-design.md), [ranker](lld/04-recommendation-module.md), [schema](design/schema.sql): seed bất biến toàn v1, ID không tái dùng, dataset/config/cache có version; phương án B hoãn | [LLD-08](lld/08-database-design.md), [ranker](lld/04-recommendation-module.md), [schema](design/schema.sql) | Test mismatch/determinism **NOT_RUN** | APPROVED_BY_OWNER_2026-12-06 |
| P0-04 | P0 | Retention không phù hợp FK và thiếu thuật toán cleanup | [Ma trận retention](../data/data-and-privacy.md), [LLD-08](lld/08-database-design.md), [LLD-14](lld/14-ingestion-jobs.md), [schema](design/schema.sql): tách file/payload/metadata, giữ row khi FK còn, lock/grace/receipt/file retry | [Ma trận retention](../data/data-and-privacy.md), [LLD-08](lld/08-database-design.md), [LLD-14](lld/14-ingestion-jobs.md), [schema](design/schema.sql) | Cleanup/race/restore **NOT_RUN** | APPROVED_BY_OWNER_2026-12-06 |
| P0-05 | P0 | Phase 0 đòi runtime test trước khi có app | [Roadmap](../planning/implementation-roadmap.md), [test strategy](lld/11-testing-strategy.md): static → spike → runtime theo phase, Phase 0 GO chỉ sau spike/owner review | [Roadmap](../planning/implementation-roadmap.md), [test strategy](lld/11-testing-strategy.md) | Static chỉ chứng minh tài liệu | REQUIRES_TECHNICAL_SPIKE |
| P1-01 | P1 | Jackson/oneOf có thể biến unsupported thành 400 | [LLD-09](lld/09-api-error-contracts.md), [OpenAPI](../openapi.yaml): transport envelope, type trước source compatibility, precedence 400/401/422/503 | [LLD-09](lld/09-api-error-contracts.md), [OpenAPI](../openapi.yaml) | Spike mapper/HTTP **NOT_RUN** | APPROVED_BY_OWNER_2026-12-06 |
| P1-02 | P1 | 50k import bị lẫn với benchmark 100k–1m | [Nguồn](../data/data-source-strategy.md), [benchmark](../engineering/performance-benchmark-plan.md), [LLD-14](lld/14-ingestion-jobs.md): 1k dev, ≤50k import, 1k/10k/100k benchmark, 1m tùy chọn qua seeder cô lập | [Nguồn](../data/data-source-strategy.md), [benchmark](../engineering/performance-benchmark-plan.md), [LLD-14](lld/14-ingestion-jobs.md) | Rà soát giới hạn; benchmark **NOT_RUN** | RESOLVED_IN_DESIGN |
| P1-03 | P1 | `atTime` quá khứ có thể vượt hạn quyền/độ mới | [LLD-02](lld/02-discovery-module.md), [OpenAPI](../openapi.yaml): requestTime cho quyền/version/freshness, visitTime cho lịch; giữ ±7 ngày nhưng không nhận historical search | [LLD-02](lld/02-discovery-module.md), [OpenAPI](../openapi.yaml) | Clock/DST test **NOT_RUN** | APPROVED_BY_OWNER_2026-12-06 |
| P1-04 | P1 | Static validator thiếu uniqueness/graph/effort | [tests/validate_contract.py](../../tests/validate_contract.py): operationId trước map, SRS/trace sets, refs chính xác, roadmap graph/tổng giờ/ngày, ví dụ response | [tests/validate_contract.py](../../tests/validate_contract.py) | Kết quả lệnh ở cuối | RESOLVED_IN_DESIGN |
| P1-05 | P1 | 90 task đều 8h | [Roadmap](../planning/implementation-roadmap.md): estimate 2–16h từng task; baseline 892h +148h reserve, scenario 790/1040/1350h | [Roadmap](../planning/implementation-roadmap.md) | Tổng tự động đối soát; actual effort chưa có | APPROVED_BY_OWNER_2026-12-06 |
| P1-06 | P1 | Nghiệm thu task quá chung | [Roadmap](../planning/implementation-roadmap.md): P0/P1 có tiêu chí riêng; các phase sau nêu đầu ra và cách kiểm chứng theo nhóm, P3.05 có concurrency criteria; refine sau spike | [Roadmap](../planning/implementation-roadmap.md) | Rà soát bàn giấy; cần refine phase sau khi triển khai | PARTIALLY_RESOLVED |
| P1-07 | P1 | Chờ Level 2 mới có portfolio | [Roadmap](../planning/implementation-roadmap.md): M1/M1.5/M2/M2.5/M3/M4 theo phase và evidence, P11 không chặn M3 | [Roadmap](../planning/implementation-roadmap.md) | Mốc chưa đạt | RESOLVED_IN_DESIGN |
| P1-08 | P1 | ADR lịch sử dễ bị hiểu là hiện hành | [ADR index](adr/README.md), ADR-005/006/007/009 có note hiệu lực, ADR-013 có amendment được duyệt by Owner 2026-12-06 | [ADR index](adr/README.md) | 15 ADR giữ lịch sử | RESOLVED_IN_DESIGN |
| P1-09 | P1 | Metadata/README còn Word cũ, số giờ cũ | [README](../../README.md), [change report](../history/change-report.md), [release gate](../operations/release-readiness.md), manifest cập nhật | [README](../../README.md), [change report](../history/change-report.md), [release gate](../operations/release-readiness.md) | Kiểm tra link/manifest ở cuối | RESOLVED_IN_DESIGN |

## Quyết định đã được chủ dự án phê duyệt ngày 06-12-2026

| Quyết định | Trước → chọn / phương án khác | Lý do, đánh đổi và rủi ro còn lại | Xác minh / duyệt |
|---|---|---|---|
| Queue admission | Count rồi insert → advisory transaction lock toàn hệ thống; thay thế: counter row, SERIALIZABLE, reservation slot | Ít state hơn, serialized create/retry; điểm nóng và lock timeout cần đo, deadlock order cần test | 101 create + FAILED retry + replay/full + rollback; **đã được chủ dự án phê duyệt ngày 06-12-2026** |
| Taxonomy | Category ID PK có thể sửa alias → seed immutable toàn v1, ID không tái dùng; thay thế: fully versioned taxonomy | Ít schema/mapping hơn; sửa alias/display cần migration/review, snapshot chỉ tái lập khi còn dữ liệu/config | mismatch, cache, preference cũ, determinism; **đã được chủ dự án phê duyệt ngày 06-12-2026** |
| Retention | Hạn file/job/version độc lập FK → payload purge trước, row metadata giữ khi FK cần; file delete xác minh, receipt theo backup cuối | Phù hợp RESTRICT, nhưng cleanup chậm cần metrics và quyền nguồn có thể yêu cầu dừng phục vụ | FK/race/crash/restore test; **đã được chủ dự án phê duyệt ngày 06-12-2026** |
| Timestamp | `evaluatedAt` mơ hồ → requestTime quyết định quyền/độ mới, visitTime quyết định lịch, ±7 ngày giữ nguyên | Không historical reconstruction; kết quả lịch quá khứ chỉ từ snapshot hiện hành | injected Clock/DST/expired rights; **đã được phê duyệt ngày 06-12-2026** |
| API validation | DTO union có thể trả 400 sớm → envelope kiểm tra cấu trúc/type trước compatibility; thay thế: custom deserializer hai tầng | Giữ 400 vs 422 và tránh gọi provider; thêm mapper cần spike | Jackson/schema/HTTP cases; **đã được chủ dự án phê duyệt ngày 06-12-2026** |
| Phase 0 | Đòi T-ARCH/DATA runtime → static docs và compatibility/DDL spike, runtime chuyển phase | Không có vòng phụ thuộc; P0 vẫn chưa GO | Spike thật + owner baseline; đã được phê duyệt ngày 06-12-2026 |
| Roadmap | 720+120=840h, đều 8h → 892+148=1040h likely | +172h baseline vì concurrency/security/benchmark; ngày chỉ là mô phỏng, chờ bên ngoài chưa tính | thực tế P1/P3/P6/P10 rồi ước lượng lại; **đã được chủ dự án phê duyệt ngày 06-12-2026** |

## Roadmap và phụ thuộc

90 task trước/sau, không đổi phạm vi hoặc ID; 13 phase. Tổng phase P0..P12: **40, 64, 122, 124, 80, 70, 74, 52, 42, 34, 110, 52, 28 = 892h**. Dự phòng 148h, khả dĩ 1040h; lạc quan 790h, bi quan 1350h. P0→P1→P2→P3→P4→P5; P6 sau P2/P3/P4, P7 sau P5/P6, P8→P9→P10→P12. P11 sau P10 và tùy chọn, không chặn portfolio M3. Critical path theo phụ thuộc phase hiện tại là P0→…→P10→P12; trong phase mặc định tuần tự. Chờ giấy phép, chủ dự án quyết định nguồn, thanh toán provider/cloud là external blockers không cộng vào giờ.

| Năng lực | Lạc quan | Khả dĩ | Bi quan |
|---|---|---|---|
| 15h/tuần | 53 tuần / 2027-12-13 | 70 tuần / 2028-04-10 | 90 tuần / 2028-08-28 |
| 25h/tuần | 32 tuần / 2027-07-19 | 42 tuần / 2027-09-27 | 54 tuần / 2027-12-20 |
| 40h/tuần | 20 tuần / 2027-04-26 | 26 tuần / 2027-06-07 | 34 tuần / 2027-08-02 |

Mô phỏng bắt đầu 2026-12-07 **chỉ khi P0 GO**, chưa tính nghỉ/chờ. M1 104h (P0–P1), M1.5 226h (đến P2), M2 430h (đến P4), M2.5 574h (đến P6), M3 840h (P0–P10+P12 trừ P11), M4 892h (thêm P11). [Roadmap](../planning/implementation-roadmap.md) liệt kê tính năng/test/evidence/giới hạn của từng mốc. Không mốc nào đã đạt.

## Đánh giá mức sẵn sàng

Điểm là đánh giá chất lượng **tài liệu** chủ quan theo thang 10, không phải kết quả kiểm thử ứng dụng.

| Tiêu chí | Trước | Sau | Bằng chứng / giới hạn |
|---|---:|---:|---|
| Architecture consistency | 7 | 8 | ADR resolution và lock order; chưa chạy ArchUnit |
| Database design correctness | 5 | 7 | Flyway order/FK graph/retired_at; SQL chưa thực thi |
| Queue concurrency design | 4 | 7 | Admission lock và race test plan; chưa chạy concurrent test |
| Data lifecycle consistency | 4 | 7 | Retention matrix/cleanup state; chưa diễn tập xóa/restore |
| API contract consistency | 6 | 8 | Validation pipeline/time semantics/OpenAPI; chưa có HTTP app |
| Requirements traceability | 7 | 8 | 24 ID và liên kết static; runtime evidence NOT_RUN |
| Testing strategy | 6 | 8 | Static/spike/runtime tách biệt, race cases; chưa test Java |
| Implementation roadmap | 5 | 7 | 90 estimate, arithmetic, milestones; estimate cần hiệu chuẩn |
| Implementation readiness | 3 | 5 | Tài liệu rõ hơn; owner approval, spike và SQL thử còn thiếu |

**CONDITIONAL GO** cho việc tiếp tục Phase 0 technical spike và owner review. **NO-GO chuyển sang Phase 1** cho tới khi amendment được quyết, static validation đạt, compatibility/SQL spike có bằng chứng và Phase 0 được chủ dự án chốt GO. Runtime/security/benchmark/deployment đều NOT_RUN. Không có Java app, migration chạy thật hoặc live demo.

## Việc tiếp theo

1. Các quyết định admission, taxonomy, retention, validation/timestamp, roadmap và gate được chấp thuận ngày 06-12-2026; ngày Accepted của baseline cũ được giữ nguyên.
2. Chạy P0.03/P0.04: pin toolchain/images, build tối thiểu, kiểm chứng Jackson, PostgreSQL/PostGIS/pg_trgm/Redis/Flyway/Testcontainers/Security, thực thi DDL và thứ tự migration trên DB thử; lưu lệnh, digest, log, lỗi.
3. Đối chiếu kết quả với thiết kế, sửa blocker thực tế và chốt baseline; khi Phase 0 GO mới bắt đầu M1 geospatial slice P1.

## Bằng chứng kiểm tra của đợt rà soát

Lệnh thực chạy sau khi cập nhật manifest: `python -m unittest discover -s tests -p 'validate_*.py' -v` **PASS 9/9** (Python của Codex runtime, PYTHONPATH trỏ `.validation-deps` chứa các gói trong `requirements-docs.txt`); `python scripts/document_manifest.py --check` **PASS 62 hash**; `git diff --check` **PASS** (chỉ có cảnh báo Git tự đổi LF→CRLF khi chạm tệp, không có whitespace error). OpenAPI structure/refs/examples, liên kết tài liệu, ma trận 24 requirement, 90 task/13 phase, graph/giờ/ngày và manifest là phạm vi của static checks. Chúng **không** thực thi schema SQL, chứng minh PostgreSQL/Redis/Spring Security, concurrency hay benchmark; các hạng mục đó **NOT_RUN**.
