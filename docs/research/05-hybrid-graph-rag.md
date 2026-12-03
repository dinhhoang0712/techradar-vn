# 05 — Hybrid Graph RAG

## Kiến trúc pipeline

```mermaid
sequenceDiagram
  participant U as Người dùng
  participant J as Spring Chat API
  participant P as FastAPI chat
  participant E as Entity extractor
  participant S as Strategy selector
  participant R as Retrievers
  participant N as Neo4j/Postgres
  participant X as Reranker/context builder
  participant L as LLM
  U->>J: POST chat / stream
  J->>P: request nội bộ
  P->>E: trích entity một lần
  E-->>P: tech/job/company/location
  P->>S: query + entities
  S-->>P: vector luôn; graph/SQL/expansion theo rule
  par Nhánh đã chọn
    P->>R: vector search
    P->>R: graph/expansion/SQL
  end
  R->>N: Neo4j vector/graph, PostgreSQL analytics
  N-->>R: candidates/context
  R-->>X: results
  X->>X: rerank, format evidence/context
  X->>L: prompt
  L-->>J: answer + sources/metadata
  J-->>U: JSON hoặc SSE
```

## Thành phần

| Thành phần | File/function | Input → output | Trạng thái |
|---|---|---|---|
| API | `app/api/routes_chat.py` `chat`, `chat_stream` | request → response/SSE | Implemented; runtime chưa xác minh |
| Lịch sử | `services/chat_service.py`, `memory/conversation.py` | session/user → history | Implemented theo code |
| Query preprocessing | `entity_extractor.extract_query_entities` | query → tech/title/company/location | Dictionary/pattern + NER ORG/LOC |
| Strategy selector | `strategy_selector.select_strategy` | query + entities → branch flags | Rule-based, giải thích qua matched signals |
| Vector retrieval | `retriever.vector_search` | query → Article candidates | Neo4j vector index; top-K 5 tại call site |
| Graph retrieval | `retriever_graph.graph_search` | extracted entities → jobs/companies/related tech | Neo4j Cypher |
| SQL analytics | `retriever_sql.sql_analytics_search` | tech names + months → trend rows | PostgreSQL; default window 6 tháng |
| Graph expansion | `retriever_graph_expand.expand_subgraph` | entity seeds + depth → triples | Depth bị giới hạn; default max hops 2, limit 100 |
| Rerank/context | `reranker.py`, `context_ranker.py` | candidate lists → ranked evidence | BGE reranker config; top-K 5, threshold 0.40 |
| Prompt | `prompt_builder.build_messages` | evidence/history → messages | Implemented |
| Generation | `generator.generate` | messages → text | Provider được config; retry lỗi tạm thời |
| Evidence/format | `pipeline.answer` | answer + sources/analytics/subgraph | Article sources và metadata; chưa chứng minh citation claim-level |
| Evaluation | `scripts/evaluate_rag.py`, `app/evaluation` | question/answer/context → scores | Local proxy và RAGAS mode; eval online tắt mặc định |

## Cơ chế selector và retrieval

Vector luôn chạy. Graph bật khi trích được entity; expansion bật khi có entity, depth 1 mặc định hoặc 2 với ý định multi-hop; SQL analytics bật khi có technology và analytics intent. Nhánh được chọn được chạy đồng thời bằng `asyncio.gather`. Nếu selector tắt, pipeline còn legacy path để làm baseline. Chat vector search dùng `db.index.vector.queryNodes` trong Neo4j. Qdrant writer là một pipeline khác, không được nhầm là chat backend.

## Rerank, context và fallback

Unified reranking chấm article/job/company/analytics theo từng loại. Rerank score dưới 0.40 bị lọc; nếu không có bài nhưng có candidate vector, pipeline có fallback top 3 và đánh dấu low confidence. Prompt ghép article, job/company, analytics, subgraph, user context và history. Điều này tạo cơ hội đánh giá riêng recall, precision, context size và latency từng nhánh.

## Đánh giá hiện có và hạn chế

`evaluate_rag.py` có local mode (word-overlap proxy cho faithfulness, cosine embedding cho relevancy) và RAGAS mode riêng. Ground truth trong script có ghi chú là bản nháp cần người am hiểu duyệt; context precision/recall chỉ có ý nghĩa khi ground truth hợp lệ. Các artifact MLflow ghi nhận bốn run local, mỗi run 13 câu; không có RAGAS scores. Không được gọi local word overlap là RAGAS Faithfulness.

Evidence RAG chủ yếu là danh sách `sources` và context có cấu trúc. Chưa thấy bằng chứng mỗi phát biểu câu trả lời được gắn citation định danh và kiểm chứng tự động theo claim.
