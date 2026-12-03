# 04 — Knowledge Graph

## Schema quan sát được

```mermaid
graph LR
  A[Article] -->|MENTIONS| T[Technology]
  A -->|MENTIONS| C[Company]
  A -->|MENTIONS| L[Location]
  J[Job] -->|REQUIRES| T
  J -->|REQUIRES| S[Skill]
  J -->|POSTED_BY / HIRES_FOR| C
  C -->|USES| T
  T -->|RELATED_TO| T
  T -->|BELONGS_TO| CL[Cluster]
  T -->|NEAR_CLUSTER| CL
```

Các quan hệ và label trên được tạo/đọc trong Gold sync, enricher, graph queries và clustering writeback. Schema có thể có thêm labels/properties; sơ đồ này chỉ tóm tắt các quan hệ có bằng chứng trong luồng khảo sát.

## Tạo entity và đồng bộ

- Silver canonicalize tên công nghệ bằng `dp_tech_alias_map` qua `tech_alias_cache`.
- Gold sync dùng URL hash cho Article/Job ID, slug cho một số Company, và `MERGE` để upsert node/edges.
- Article entity có thể đến từ Spring extraction; article sync cũng chạy keyword matcher trên title/content để bổ sung technology.
- Job sync kết hợp các technology/skills có sẵn và keyword extraction.
- Enricher suy ra company–technology từ bài viết và việc làm, technology co-mention trong article tạo `RELATED_TO`, cập nhật counts/trend score và category.

Không nên gọi toàn bộ extraction là deep-learning NER: dictionary/keyword matching và model NER là các cơ chế khác nhau.

## Query-time extraction và graph retrieval

`services/ai-rag-core/app/core/entity_extractor.py` kết hợp technology/job-title dictionary-pattern extraction với NER `NlpHust/ner-vietnamese-electra-base` cho ORG/LOC. `retriever_graph.py` chuẩn hóa alias rồi truy vấn các nhánh việc làm theo technology/title/company/location, công ty theo technology, và technology liên quan. Tên công ty là vấn đề entity resolution tiềm tàng: khớp tên đơn thuần có thể nhập nhằng.

## Enrichment và chất lượng

`neo4j_enricher.py` chứa ghi chú audit rằng suy ra `USES` từ bài viết ít hiệu quả trong snapshot được kiểm tra trước đó: 6/425 công ty có Article mention và 46 cạnh USES được ghi thay vì hàng nghìn kỳ vọng. Đây là số liệu được ghi trong source comment, không phải phép đo mới của lượt audit này. Job-derived `USES` bổ sung tín hiệu từ Job → Company → Technology.

Các rủi ro chất lượng cần nghiên cứu:

- Alias/duplicate entity, đặc biệt tên công ty và công nghệ.
- Tính đúng/sai của `RELATED_TO` dựa trên đồng xuất hiện.
- Độ phủ `USES` và độ mới của các edge.
- Chất lượng các node/edge đi vào vector retrieval, analytics và clustering.
- Sự nhất quán giữa realtime writer và batch sync.

## Trạng thái

Implementation sync/enrichment có trong source. Không truy cập Neo4j, không đếm node/edge hiện tại và không xác nhận graph đang chạy. Các số liệu audit sẵn có cần được ghi rõ nguồn và ngày trong báo cáo học thuật.
