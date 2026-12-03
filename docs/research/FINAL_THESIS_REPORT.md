# TechRadar VN — Báo cáo nghiên cứu Hybrid Graph RAG

> Bản tổng hợp học thuật tiếng Việt · Chốt bằng chứng runtime: 03-12-2026

# TECHRADAR VN

## Phân tích xu hướng công nghệ và thị trường tuyển dụng IT Việt Nam bằng Hybrid Graph RAG

### Báo cáo nghiên cứu và kiểm toán kỹ thuật hệ thống

**Trọng tâm:** Vector Search · Knowledge Graph · Graph Expansion · Reranking · LLM Grounding  
**Phạm vi ứng dụng:** dữ liệu công nghệ và tuyển dụng IT tại Việt Nam  
**Phiên bản khảo sát:** 1.0  
**Ngày chốt bằng chứng runtime:** 03 tháng 12 năm 2026  
**Môn học:** Giới thiệu Trí tuệ nhân tạo  
**Nhóm thực hiện:** ........................................................  
**Giảng viên hướng dẫn:** ..................................................  
**Trường/Khoa:** ............................................................

---

## Tóm tắt

Báo cáo khảo sát TechRadar VN, một hệ thống tích hợp thu thập và phân tích dữ liệu công nghệ, bài viết và tin tuyển dụng IT tại Việt Nam. Trọng tâm nghiên cứu là pipeline Hybrid Graph Retrieval-Augmented Generation (Hybrid Graph RAG), trong đó truy vấn được xử lý bằng bộ trích xuất thực thể và bộ chọn chiến lược dựa trên luật; vector retrieval lấy bài viết ứng viên từ Neo4j vector index; các nhánh truy vấn đồ thị và PostgreSQL analytics được kích hoạt theo thực thể/ý định; graph expansion mở rộng quan hệ trong giới hạn; reranker xếp hạng lại từng loại evidence; cuối cùng LLM tạo câu trả lời kèm nguồn và metadata. Hệ thống còn có pipeline clustering công nghệ, được mô tả như năng lực bổ trợ cho khám phá xu hướng.

Phương pháp gồm đọc source/config, đối chiếu artifact đánh giá đã lưu, kiểm tra runtime Docker và gửi truy vấn qua giao diện localhost. Clustering phục vụ snapshot `2026-12-03-1135`, gồm 167 technology có nhãn: 117 thuộc 12 cụm và 50 noise. Kiểm tra runtime phát hiện 12 nhãn cụm đều thất bại do Groq model ID không hợp lệ; sau khi sửa cấu hình và chạy lại riêng bước labeling, 9 cụm được LLM chấm mạch lạc, 3 cụm được giữ Mixed/Noise, và UI hiển thị chín cụm. Đây là đánh giá tự động, chưa được chuyên gia miền xác nhận. Hai truy vấn chat thực tế nhận HTTP 200. Câu hỏi React/Vue nhận ba nguồn và đưa ra cảnh báo về giới hạn dữ liệu, nhưng cũng chứa một suy luận nghề nghiệp không được evidence hỗ trợ trực tiếp. Câu hỏi xu hướng tuyển dụng Python sáu tháng không có analytics rows; mô hình đã thừa nhận không đủ chuỗi số liệu để kết luận tăng/giảm.

Artifact RAG cũ gồm bốn biến thể, mỗi biến thể 13 truy vấn. Biến thể Full ghi nhận faithfulness proxy 0,5487, answer relevancy proxy 0,9087 và latency trung bình 15,725 giây. Đây là các metric nội bộ dựa trên word overlap và cosine embedding, không phải điểm RAGAS; mẫu nhỏ, ground truth chưa được duyệt đầy đủ và điều kiện thí nghiệm chưa đủ để kết luận ưu thế tổng quát. Do đó, báo cáo phân biệt rõ implementation, runtime demonstration và kết quả benchmark.

Kết luận chính là TechRadar VN đã hiện thực được một kiến trúc retrieval đa nguồn có thể trình diễn end-to-end, song chất lượng grounding, độ chính xác entity/graph, khả năng abstain và chi phí latency cần một thực nghiệm có kiểm soát trên bộ câu hỏi được chuyên gia duyệt. Báo cáo đề xuất paired ablation, retrieval metrics, claim-level faithfulness, confidence intervals, phân tầng query, đánh giá graph quality và kiểm tra ổn định clustering.

**Từ khóa:** Retrieval-Augmented Generation; Knowledge Graph; Hybrid Retrieval; Vector Search; Cross-Encoder Reranking; Graph Expansion; tuyển dụng IT Việt Nam; clustering.

## Abstract

This report audits TechRadar VN, an integrated platform for analyzing technology and IT recruitment data in Vietnam, with a research focus on Hybrid Graph Retrieval-Augmented Generation. The implemented pipeline combines rule-based query routing, Neo4j vector retrieval, graph queries and bounded graph expansion, PostgreSQL analytics, per-source reranking, context construction, and large language model generation. Source inspection, saved evaluation artifacts, Docker runtime checks, and live localhost queries are treated as distinct evidence classes.

At the observation date, clustering served snapshot `2026-12-03-1135`: 167 labeled technologies, of which 117 were assigned to 12 clusters and 50 were noise. The audit found all 12 cluster labels had failed because the configured Groq model ID was invalid. After correcting the model setting and rerunning only the labeling step, the UI displayed nine clusters labeled coherent by the LLM and three marked mixed/noise; these automated judgments have not been expert validated. Two live chat requests returned HTTP 200. A React-versus-Vue query returned three article sources and explicitly identified missing comparative evidence, while also making one career recommendation that exceeded the retrieved evidence. A six-month Python hiring-trend query returned no SQL analytics rows; the answer stated that the available corpus did not support a temporal trend conclusion.

Previously saved local RAG artifacts contain four variants with 13 questions each. The Full variant recorded a word-overlap faithfulness proxy of 0.5487, embedding-cosine relevancy proxy of 0.9087, and mean latency of 15.725 seconds. These are exploratory internal proxies, not RAGAS scores. The small question set, incomplete expert review, and limited control of experimental conditions prevent broad claims of superiority. The report therefore distinguishes implementation evidence, live demonstration, and benchmark evidence, and proposes a controlled paired evaluation with retrieval metrics, claim-level grounding judgments, confidence intervals, latency, and cost.

**Keywords:** Retrieval-Augmented Generation; Knowledge Graph; hybrid retrieval; vector search; reranking; graph expansion; Vietnamese IT labor market.

## Quy ước đọc báo cáo

- “Đã hiện thực” nghĩa là có code/config tương ứng.
- “Đã chạy” nghĩa là một service/job/request cụ thể đã phản hồi trong lần kiểm tra nêu rõ.
- “Artifact đánh giá” là kết quả đã lưu từ lần chạy trước; không đại diện mặc định cho runtime hiện tại.
- “Đã chứng minh hiệu quả” chỉ dùng khi thiết kế đánh giá đủ kiểm soát và có dữ liệu hỗ trợ; báo cáo này không tuyên bố điều đó cho Hybrid Graph RAG hiện tại.
- Ngày trong báo cáo dùng múi giờ Asia/Ho_Chi_Minh. Ảnh chụp là bằng chứng giao diện tại thời điểm khảo sát, không phải cam kết trạng thái liên tục.

## Danh mục hình ảnh và biểu đồ chính

1. Kiến trúc hệ thống — `docs/images/architecture.png`.
2. Luồng Hybrid Graph RAG — `docs/images/graph-rag.png`.
3. Dashboard công nghệ localhost — Hình 15.1.
4. Graph Explorer localhost — Hình 15.2.
5. Trang phân cụm localhost sau sửa — Hình 15.3; ảnh trước sửa được lưu trong phụ lục.
6. Chat React/Vue localhost — Hình 15.4.
7. So sánh bốn biến thể RAG local — `assets/ablation-metrics.svg`.
8. Phân bố clustered/noise và kết quả nhãn snapshot runtime — `assets/clustering-runtime.svg`.

### Sơ đồ kiến trúc và pipeline

![Kiến trúc TechRadar VN](../images/architecture.png)

**Hình 1.** Kiến trúc các service và kho dữ liệu chính.

![Pipeline Hybrid Graph RAG](../images/graph-rag.png)

**Hình 2.** Luồng truy xuất đa nhánh, xếp hạng lại và sinh câu trả lời.

![So sánh artifact ablation RAG](assets/ablation-metrics.svg)

**Hình 3.** Metric proxy và giới hạn của bốn biến thể đã lưu.

![Phân bố snapshot clustering runtime](assets/clustering-runtime.svg)

**Hình 4.** Phân bố nhãn của snapshot đang phục vụ.

## Bố cục báo cáo

Phần nghiên cứu tổng hợp trình bày bối cảnh, phương pháp khảo sát, kiến trúc, data engineering, Knowledge Graph, Hybrid Graph RAG, AI/ML, runtime và kết quả đánh giá. Các chương chuyên đề mở rộng kiến trúc, pipeline dữ liệu, mô hình đồ thị, triển khai frontend/backend, threat-to-validity và kế hoạch thực nghiệm. Phụ lục runtime ghi lại lịch sử khắc phục lỗi clustering/dedup; chương demo cung cấp ảnh chụp và hai ca truy vấn thật.

## Tài liệu tham khảo học thuật nền

Các công trình sau được dùng làm nền tảng khái niệm; chúng không phải bằng chứng thực nghiệm cho chất lượng TechRadar:

1. P. Lewis et al., “Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks,” *Advances in Neural Information Processing Systems*, vol. 33, 2020.
2. V. Karpukhin et al., “Dense Passage Retrieval for Open-Domain Question Answering,” *Proceedings of EMNLP*, 2020.
3. O. Khattab and M. Zaharia, “ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT,” *Proceedings of SIGIR*, 2020.
4. D. Edge et al., “From Local to Global: A Graph RAG Approach to Query-Focused Summarization,” arXiv:2404.16130, 2024.
5. S. Es, J. James, L. Espinosa-Anke, and S. Schockaert, “RAGAS: Automated Evaluation of Retrieval Augmented Generation,” arXiv:2309.15217, 2023.
6. R. J. G. B. Campello, D. Moulavi, and J. Sander, “Density-Based Clustering Based on Hierarchical Density Estimates,” in *Advances in Knowledge Discovery and Data Mining*, LNCS 7819, 2013, pp. 160–172.
7. N. Reimers and I. Gurevych, “Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks,” *Proceedings of EMNLP-IJCNLP*, 2019.

Các tài liệu tham khảo mô tả phương pháp đã công bố. Chúng không bảo đảm một checkpoint, dữ liệu, cấu hình reranker hoặc hệ thống truy vấn cụ thể đạt cùng kết quả.


---

<!--CHAPTER_0-->
<section class="chapter"><div class="chapter-label">Báo cáo nghiên cứu tổng hợp</div><h1>Báo cáo nghiên cứu kỹ thuật: TechRadar VN</h1>
<p><strong>Tên đề tài:</strong> Phân tích xu hướng công nghệ và thị trường việc làm IT tại Việt Nam bằng đồ thị tri thức, truy xuất tăng cường và học máy<br>
<strong>Phiên bản báo cáo:</strong> 1.0<br>
<strong>Ngày khảo sát source và runtime:</strong> 03-12-2026 (Asia/Ho_Chi_Minh)<br>
<strong>Phạm vi:</strong> mã nguồn trong workspace, cấu hình Docker Compose, artifact thí nghiệm có sẵn và runtime sau khi build/khởi động lại.</p>
<h2>Tóm tắt</h2>
<p>TechRadar VN là ứng dụng phân tích công nghệ và tuyển dụng IT kết hợp các chức năng sản phẩm thông thường với một số pipeline dữ liệu và AI. Kiến trúc triển khai có frontend React, backend Java Spring WebFlux, dịch vụ Python cho Graph RAG và clustering, PostgreSQL, Neo4j, Kafka, Redis, MinIO và các profile tùy chọn cho Qdrant cùng observability.</p>
<p>Điểm kỹ thuật đáng chú ý là chat RAG dùng Neo4j cho cả vector retrieval và graph traversal, có truy vấn phân tích PostgreSQL, chọn nhánh bằng luật, hợp nhất evidence, reranking rồi gọi LLM. Khung RAG nền tảng kết hợp bộ nhớ tham số của mô hình với kho tri thức ngoài [1]. Trong báo cáo này, “hybrid” mô tả việc phối hợp retriever theo luật trong pipeline TechRadar, không phải một mô hình selector được huấn luyện. Qdrant là pipeline vector riêng qua Kafka, không phải vector store mặc định của chat.</p>
<p>Build các image ứng dụng thành công và các service mặc định cùng profile vector/observability đã được khởi chạy. Các GET kiểm tra xác nhận web, Spring API, RAG, clustering, Qdrant, Prometheus, Grafana và Loki phản hồi. Sau khi sửa lỗi và retrain ngày 03-12-2026, clustering phục vụ snapshot MinIO <code>2026-12-03-1135</code>, với 167 technology có nhãn, 117 thuộc 12 cụm và 50 noise. Snapshot <code>2026-07-25-0841</code> là trạng thái serving lịch sử trước lần retrain mới.</p>
<p>Runtime có giới hạn đáng kể: lần khởi động ban đầu với <code>RUN_JOBS_ON_START=true</code> đã chạy các job đồng bộ/ETL, embedding trigger và retrain. Tech dedup và retrain ban đầu thất bại, sau đó đã được sửa và chạy lại thành công theo kết quả ở mục 9.1. Các thao tác khởi động đó đã ghi dữ liệu; chi tiết và phạm vi được lưu trong phụ lục runtime. Trong chính lượt rebuild, không chạy benchmark RAG, test suite hoặc crawler. Ở giai đoạn lập báo cáo ngày 03-12-2026, đã gửi hai truy vấn inference qua UI để thu bằng chứng demo; kết quả và giới hạn được ghi riêng tại <a href="15-live-demo-and-evidence.md">15-live-demo-and-evidence.md</a>.</p>
<p>Kết luận nghiên cứu phù hợp nhất là xem hệ thống như một nền tảng tích hợp nhiều kỹ thuật, sau đó đánh giá thực nghiệm từng khâu riêng biệt. Bằng chứng hiện có hỗ trợ mô tả kiến trúc và một số kết quả clustering/RAG mang tính thăm dò; chưa đủ để khẳng định chất lượng sản phẩm, độ tin cậy khoa học của câu trả lời hoặc ưu thế tổng quát của Hybrid Graph RAG.</p>
<h2>1. Bối cảnh, mục tiêu và câu hỏi nghiên cứu</h2>
<p>Hệ thống hướng tới việc thu thập tin công nghệ và tuyển dụng, chuẩn hóa dữ liệu, xây dựng các liên kết thực thể, phân tích xu hướng, khám phá quan hệ và trả lời câu hỏi tự nhiên. Người dùng mục tiêu gồm kỹ sư phần mềm, nhà tuyển dụng và người ra quyết định về công nghệ/nhân lực.</p>
<p>Các mục tiêu AI có thể kiểm chứng trong source gồm:</p>
<ol>
<li>Truy xuất nội dung liên quan đến câu hỏi từ vector index của Neo4j.</li>
<li>Dùng entity để truy vấn các quan hệ trong Knowledge Graph.</li>
<li>Truy vấn thống kê xu hướng trong PostgreSQL khi intent và thực thể phù hợp.</li>
<li>Xếp hạng lại evidence và tạo câu trả lời qua LLM.</li>
<li>Phân nhóm technology trên feature được trích xuất từ graph, text và tên chuẩn hóa.</li>
</ol>
<p>Các câu hỏi nghiên cứu khả thi:</p>
<ul>
<li>Hybrid retrieval có cải thiện recall/evidence coverage so với vector-only khi giữ nguyên corpus và mô hình không?</li>
<li>Graph expansion depth ảnh hưởng thế nào đến chất lượng context và p95 latency?</li>
<li>Reranker thay đổi thứ hạng evidence và chất lượng câu trả lời đến mức nào?</li>
<li>Rule-based selector có chọn được nhánh phù hợp với từng loại intent không?</li>
<li>Chất lượng entity resolution và độ phủ quan hệ ảnh hưởng thế nào tới graph retrieval?</li>
<li>Feature group nào đóng góp ổn định vào chất lượng clustering khi kiểm soát snapshot, thuật toán và random seed?</li>
</ul>
<p>Đây là câu hỏi đề xuất. Kết quả runtime hoặc metric nội bộ sẵn có không tự trả lời được các câu hỏi trên.</p>
<h2>2. Phương pháp khảo sát và quy ước bằng chứng</h2>
<p>Khảo sát lần theo entry point, route/controller, service, repository/client, lệnh Cypher/SQL, cấu hình, Dockerfile, test và artifact đánh giá. Báo cáo tách bốn lớp bằng chứng:</p>
<ul>
<li><strong>Source/config:</strong> chứng minh code hoặc cấu hình tồn tại.</li>
<li><strong>Artifact:</strong> chứng minh kết quả đã được ghi từ một lần chạy trước.</li>
<li><strong>Runtime:</strong> chứng minh thành phần phản hồi tại thời điểm đo.</li>
<li><strong>Experiment:</strong> chứng minh một quy trình đánh giá với dataset/metric cụ thể đã được chạy.</li>
</ul>
<p>Không suy ra trạng thái đang chạy chỉ từ Compose, và không xem unit test là kiểm chứng end-to-end. Runtime snapshot trong tài liệu là ảnh chụp tại ngày khảo sát, không phải cam kết SLA. Tệp <code>.env</code>, credential và dữ liệu cá nhân không được đưa vào báo cáo.</p>
<p>Các tài liệu chuyên đề, sơ đồ và chỉ mục source:</p>
<ul>
<li><a href="01-project-overview.md">01 — Tổng quan dự án</a></li>
<li><a href="02-system-architecture.md">02 — Kiến trúc hệ thống</a></li>
<li><a href="03-data-engineering.md">03 — Data engineering</a></li>
<li><a href="04-knowledge-graph.md">04 — Knowledge Graph</a></li>
<li><a href="05-hybrid-graph-rag.md">05 — Hybrid Graph RAG</a></li>
<li><a href="06-ai-ml-analysis.md">06 — AI/ML</a></li>
<li><a href="07-backend-frontend.md">07 — Backend và frontend</a></li>
<li><a href="08-testing-and-runtime-audit.md">08 — Kiểm thử và runtime</a></li>
<li><a href="09-experimental-evaluation.md">09 — Thực nghiệm và đánh giá</a></li>
<li><a href="10-optimization-and-research-gaps.md">10 — Tối ưu hóa và khoảng trống nghiên cứu</a></li>
<li><a href="11-technical-evidence-index.md">11 — Chỉ mục bằng chứng kỹ thuật</a></li>
<li><a href="12-runtime-findings.md">12 — Phát hiện runtime trước lượt rebuild</a></li>
<li><a href="13-rebuild-runtime-addendum.md">13 — Phụ lục runtime sau lượt rebuild</a></li>
</ul>
<h2>3. Cấu trúc và kiến trúc</h2>
<pre><code class="language-mermaid">flowchart LR
    U[Người dùng] --&gt; W[React SPA / Nginx]
    W --&gt; B[Spring WebFlux API]
    B --&gt; R[FastAPI Graph RAG]
    B --&gt; C[FastAPI ML Clustering]
    R --&gt; N[(Neo4j: graph + vector index)]
    R --&gt; P[(PostgreSQL: analytics, app data)]
    C --&gt; M[(MinIO: tagged artifacts)]
    C --&gt; N
    K[Kafka] --&gt; DP[Data Platform: Bronze / Silver / Gold]
    DP --&gt; M
    DP --&gt; P
    DP --&gt; N
    K --&gt; E[Embedding consumer]
    E --&gt; Q[(Qdrant)]
    K --&gt; QW[Qdrant writer]
    QW --&gt; Q
    B --&gt; Redis[(Redis)]
    DP --&gt; Redis
    OBS[Prometheus / Loki / Grafana] -. quan sát .-&gt; B
    OBS -. quan sát .-&gt; R
</code></pre>
<p>Sơ đồ thể hiện kiến trúc có trong source/config; các mũi tên không đồng nghĩa mọi chức năng đều được xác minh end-to-end. Cụ thể, RAG chat dùng Neo4j vector index; Qdrant nằm trong pipeline riêng. Spring đóng vai trò API trung tâm cho web và proxy đến dịch vụ AI. Data-platform chạy consumer Kafka, scheduler, ETL và đồng bộ graph.</p>
<table>
<thead>
<tr>
<th>Module</th>
<th>Vai trò</th>
<th>Bằng chứng triển khai</th>
</tr>
</thead>
<tbody>
<tr>
<td><code>apps/web</code></td>
<td>React/TypeScript SPA, gọi API qua Nginx</td>
<td><code>apps/web/src</code>, <code>apps/web/nginx.conf</code></td>
</tr>
<tr>
<td><code>apps/backend</code></td>
<td>Spring Boot 3.4, WebFlux, xác thực, nghiệp vụ, API gateway</td>
<td><code>apps/backend/pom.xml</code>, <code>src/main/java/...</code></td>
</tr>
<tr>
<td><code>services/ai-rag-core</code></td>
<td>FastAPI, retrieval, prompt, LLM, memory và evaluation</td>
<td><code>app/api/routes_chat.py</code>, <code>app/core/pipeline.py</code></td>
</tr>
<tr>
<td><code>services/ml-clustering</code></td>
<td>Snapshot, feature, training, labeling, API và writeback</td>
<td><code>pipelines/stage_01_extract.py</code> đến <code>stage_05_writeback.py</code></td>
</tr>
<tr>
<td><code>data-platform</code></td>
<td>Kafka consumers, Bronze/Silver/Gold, scheduler và sync</td>
<td><code>main.py</code>, <code>bronze/</code>, <code>silver/</code>, <code>gold/</code>, <code>scheduler/</code></td>
</tr>
<tr>
<td><code>services/crawler</code></td>
<td>Thu thập và phát dữ liệu Kafka</td>
<td><code>docker-compose.yml</code>, crawler source; profile <code>crawl</code></td>
</tr>
<tr>
<td><code>embedding-service</code>, <code>qdrant-writer</code></td>
<td>Vector pipeline độc lập cho Qdrant</td>
<td>Compose profile <code>vector</code> và consumer source</td>
</tr>
<tr>
<td><code>infrastructure</code></td>
<td>Metrics/logging tập trung</td>
<td>Compose profile <code>observability</code></td>
</tr>
</tbody>
</table>
<h2>4. Data engineering và mô hình lưu trữ</h2>
<p>Data path có thể mô tả theo:</p>
<pre><code class="language-text">Crawler/API producer
  → Kafka raw_* topics
  → Bronze: object JSON gzip trên MinIO + catalog
  → Silver: extraction/chuẩn hóa và PostgreSQL
  → Gold: analytics, đồng bộ Article/Job/Technology sang Neo4j,
          enrich quan hệ và thuộc tính
  → RAG / dashboard / clustering
</code></pre>
<p>Bronze writer và Silver processor là Kafka consumers trong <code>data-platform/main.py</code>; Gold được lịch hóa trong <code>scheduler/scheduler.py</code>. Các ETL/graph sync quan trọng nằm trong <code>data-platform/gold/neo4j_article_sync.py</code>, <code>neo4j_job_sync.py</code>, <code>pg_etl.py</code> và <code>neo4j_enricher.py</code>. PostgreSQL migrations do Spring/Flyway sở hữu; Python services đọc/ghi các bảng theo vai trò được mô tả trong <code>apps/backend/src/main/resources/db/README.md</code>.</p>
<p>Medallion là mô hình áp dụng trong source, nhưng mỗi bảng không nhất thiết là một tầng vật lý độc lập. MinIO lưu Bronze objects và artifacts clustering; PostgreSQL lưu application data, processed catalogs, run records và analytics; Neo4j lưu graph; Redis phục vụ cache, trạng thái và pub/sub; Qdrant lưu vectors trong profile riêng.</p>
<p>Các rủi ro dữ liệu chính:</p>
<ul>
<li>Sự đồng bộ giữa consumer topics <code>raw_*</code> và <code>extracted_*</code> yêu cầu thứ tự/định danh nhất quán.</li>
<li>Silver xử lý URL conflict theo cách không cập nhật bản ghi cũ (<code>ON CONFLICT ... DO NOTHING</code>), có nguy cơ dữ liệu cũ không được làm mới.</li>
<li>Graph quality phụ thuộc entity normalization, alias map, constraints và nguồn upstream.</li>
<li>Artifact clustering phải được publish theo đúng tag, bucket/prefix và 3 tệp bắt buộc.</li>
</ul>
<p>Runtime thực tế trong lần rebuild ghi nhận data-platform đồng bộ 4.233 article, 815 job và ETL 392 dòng analytics; enricher cập nhật 4.094 <code>COMPANY_USES_TECH</code>, 9.799 <code>RELATED_TO</code>, 400 mention/trend rows và 395 category values. Đây là log kết quả của startup job ngày 03-12-2026, không phải thống kê đầy đủ toàn corpus hay đánh giá chất lượng.</p>
<h2>5. Knowledge Graph và entity processing</h2>
<p>Graph schema trong source bao gồm các thực thể như <code>Article</code>, <code>Job</code>, <code>Company</code>, <code>Technology</code>, <code>Skill</code>, <code>Location</code> cùng nhiều kiểu cạnh phục vụ mention, requirement, employer, usage và liên hệ công nghệ. Ràng buộc unique được khai báo trong <code>data-platform/common/neo4j_schema.py</code>. Graph ingestion/sync sử dụng Cypher <code>MERGE</code>; enrichment tạo hoặc cập nhật các cạnh/thuộc tính dẫn xuất.</p>
<p>Entity processing hiện kết hợp dictionary/alias, pattern matching và model NER được cấu hình trong AI service. Tên technology được chuẩn hóa/resolve qua alias và xử lý dedup; không nên mô tả toàn bộ quy trình là PhoBERT hay deep-learning NER nếu không có model call cụ thể ở stage đó. Trước khi khẳng định graph hoàn chỉnh cần đo:</p>
<ul>
<li>node/edge counts theo label/type;</li>
<li>số node thiếu key properties;</li>
<li>tỷ lệ job liên kết Technology/Company/Location;</li>
<li>duplicate name/ID trước và sau constraints;</li>
<li>độ liên thông, degree distribution và coverage vector;</li>
<li>tỷ lệ thực thể trong corpus được map vào ontology.</li>
</ul>
<p>Knowledge Graph hỗ trợ cả truy vấn nghiệp vụ lẫn graph traversal. PageRank/Louvain tồn tại ở module analytics riêng; không đồng nghĩa mọi chat query gọi GDS. Chi tiết schema và phân tích entity resolution nằm trong <a href="04-knowledge-graph.md">04-knowledge-graph.md</a>.</p>
<h2>6. Hybrid Graph RAG</h2>
<p>Pipeline chat nằm trong <code>services/ai-rag-core/app/core/pipeline.py</code>; route trong <code>app/api/routes_chat.py</code>; backend proxy tại feature chat trong Spring. GraphRAG của Edge et al. xây dựng graph từ tài liệu và community summaries để hỗ trợ câu hỏi tổng quát trên corpus [2]. TechRadar có sẵn Knowledge Graph có cấu trúc và dùng retrieval traversal theo query; hai thiết kế cùng dùng graph nhưng không đồng nhất về indexing, community summarization hay mục tiêu query. Trình tự của TechRadar:</p>
<ol>
<li>Nhận query JSON hoặc luồng SSE.</li>
<li>Trích technology/title/company/location từ query.</li>
<li>Rule-based selector chọn branch. Vector được bật mặc định; graph, SQL analytics và expansion phụ thuộc entity/intent.</li>
<li>Chạy các retrieval branch được chọn; vector search truy cập Neo4j vector index, graph search dùng Cypher và analytics branch truy vấn PostgreSQL.</li>
<li>Mở rộng subgraph trong giới hạn depth/size, hợp nhất evidence.</li>
<li>Reranker xếp hạng candidate; context/prompt builder tạo messages, có thể bổ sung history và user context.</li>
<li>Provider LLM sinh câu trả lời; response gồm nội dung và metadata/source.</li>
</ol>
<table>
<thead>
<tr>
<th>Thành phần</th>
<th>Cơ chế hiện có</th>
<th>Giới hạn bằng chứng</th>
</tr>
</thead>
<tbody>
<tr>
<td>Query/entity</td>
<td>Dictionary, pattern và NER</td>
<td>Chưa có precision/recall entity độc lập</td>
</tr>
<tr>
<td>Strategy selector</td>
<td>Luật theo entity/intent</td>
<td>Không phải ML classifier; chưa benchmark selection accuracy</td>
</tr>
<tr>
<td>Vector search</td>
<td>Neo4j vector index, top-K cấu hình tại call site</td>
<td>Chưa có benchmark retrieval recall mới</td>
</tr>
<tr>
<td>Graph search</td>
<td>Cypher theo entity và quan hệ</td>
<td>Phụ thuộc độ phủ/độ chính xác graph</td>
</tr>
<tr>
<td>SQL analytics</td>
<td>PostgreSQL aggregates theo intent</td>
<td>Cần kiểm định schema, freshness và mẫu số thống kê</td>
</tr>
<tr>
<td>Expansion</td>
<td>Subgraph depth/limit có cấu hình</td>
<td>Tăng context và latency; chưa tối ưu thực nghiệm</td>
</tr>
<tr>
<td>Reranker</td>
<td>BGE reranker, ngưỡng score trong source</td>
<td>Chưa có ablation độc lập trên bộ test duyệt</td>
</tr>
<tr>
<td>Generation</td>
<td>Provider/model lấy từ config</td>
<td>Prompt không chứng minh hallucination được kiểm soát</td>
</tr>
<tr>
<td>Evidence</td>
<td>Sources/metadata trả về</td>
<td>Chưa chứng minh citation được gắn và xác minh ở mức từng claim</td>
</tr>
</tbody>
</table>
<p><code>asyncio.gather</code> cho phép các nhánh retrieval được chọn chạy đồng thời. Nếu selector bị tắt, code có legacy path dùng làm baseline. Qdrant không thay thế Neo4j trong chat mặc định. Phân tích chi tiết từng call site và giới hạn xem <a href="05-hybrid-graph-rag.md">05-hybrid-graph-rag.md</a>.</p>
<h2>7. AI, NLP và clustering</h2>
<p>AI service cấu hình E5 embeddings, BGE reranker ONNX, Vietnamese NER và một LLM provider. Đây là inference components; không tìm thấy bằng chứng đủ để tuyên bố các transformer model được fine-tune riêng cho TechRadar trong pipeline hiện có. Cần phân biệt model download, inference, model training và evaluation.</p>
<p>Clustering pipeline gồm snapshot từ Neo4j, feature engineering, train/select model, sinh cluster labels và writeback. Feature có thể gồm Node2Vec, text/TF-IDF, alias/name và graph features tùy config. HDBSCAN xây dựng hierarchy dựa trên mật độ và trích xuất cụm ổn định từ hierarchy [4]; đây là cơ sở thuật toán, không phải bằng chứng rằng cấu hình hiện tại tối ưu. HDBSCAN là lựa chọn champion được ghi trong experiment artifacts; PCA/UMAP và các thuật toán khác phải được xem theo pipeline/config cụ thể, không suy luận chúng cùng chạy trong serving API. <code>AppStore</code> tải <code>best_labels.parquet</code>, <code>cluster_labels.json</code>, <code>technologies.parquet</code> từ MinIO hoặc local filesystem.</p>
<p>Kết quả runtime sau rebuild: tag <code>2026-07-25-0841</code>, 170 dòng labels; 131 technology thuộc 26 cụm, 39 noise. Snapshot technology parquet riêng có 407 dòng, nhưng health API thống kê các technology trong map labels, vì thế con số serving <code>n_techs_total=170</code> không phải tổng số technology trong file raw snapshot. Snapshot tag <code>2026-07-25-1009</code> thiếu object; Compose hiện ghim mặc định service sang <code>0841</code>.</p>
<p>Retrain khởi động tự động thất bại ở <code>pipelines.stage_03_train</code>: <code>ImportError: cannot import name 'FallbackAsyncAdaptedQueuePool' from sqlalchemy.pool</code>; container cài SQLAlchemy <code>2.1.9</code>. Stage 04 labeling, stage 05 writeback và publish MinIO chưa chạy trong lần đó. Đây là lỗi dependency tương thích cần xử lý trước khi tuyên bố pipeline retrain end-to-end hoạt động.</p>
<h2>8. Backend, frontend và tích hợp</h2>
<p>Spring WebFlux cung cấp các API về tài khoản, analytics, graph, chat, clustering, công ty, nghề nghiệp, notification, feed/messaging và admin. Frontend React gọi qua Nginx proxy; các trang sản phẩm hiện diện trong source. API catalog và user journey có tại <a href="07-backend-frontend.md">07-backend-frontend.md</a>.</p>
<p>Các GET runtime đạt HTTP 200 trong lần xác minh: Web (<code>5173/</code>), Spring (<code>8080/api/v1/health</code>), RAG (<code>8000/health</code>), Clustering (<code>8001/health</code>), Qdrant (<code>6333/</code>), Prometheus (<code>9090/-/healthy</code>), Grafana (<code>3001/api/health</code>) và Loki (<code>3100/ready</code>, sau khi khởi động). Đây là smoke checks cho availability, không kiểm chứng mọi endpoint/nghiệp vụ.</p>
<h2>9. Build và runtime audit</h2>
<p>Đã build thành công 8 image ứng dụng: web, backend, crawler, embedding-service, qdrant-writer, ai-rag-core, ml-clustering và data-platform. Compose pull image cho Kafka, PostgreSQL, Neo4j, Redis, MinIO, Qdrant, MailHog và stack observability. Build backend dùng <code>mvn clean package -DskipTests</code>; lượt này không chạy test suite.</p>
<p>Đã khởi chạy stack mặc định, profile <code>vector</code> và profile <code>observability</code>. Crawler vẫn dừng vì profile <code>crawl</code> không được bật; không phát sinh lượt crawl mới. Tại thời điểm kiểm tra, các API health chính và datastore healthchecks phản hồi. <code>data-platform</code>, embedding consumer, Qdrant writer, Kafka, Promtail và một số container không có HTTP healthcheck riêng; trạng thái process/consumer được kiểm tra qua Docker và logs.</p>
<p>Khởi động data-platform thực thi nhiều job do <code>RUN_JOBS_ON_START=true</code> trong môi trường Compose hiện tại:</p>
<ul>
<li>Neo4j article/job sync và PostgreSQL gold ETL hoàn thành.</li>
<li>Neo4j enricher hoàn thành với số lượng update nêu tại mục 4.</li>
<li>Embed trigger trả <code>started</code>; RAG xử lý và ghi log không có Article mới cần embed.</li>
<li>Tech dedup nhận Groq HTTP 400 <code>json_validate_failed</code>.</li>
<li>Clustering retrain lỗi ở stage 03 do SQLAlchemy/DVC import conflict.</li>
<li>Consumer groups đang active gồm data-platform bronze/silver, embedding articles/jobs, Qdrant writer, Neo4j writer, notification dispatcher và <code>techradar-group</code>.</li>
</ul>
<p>Vì startup jobs đã ghi dữ liệu theo thiết kế, trạng thái database sau rebuild không còn là snapshot chỉ đọc của audit trước. Chi tiết lần chạy đầu ở <a href="13-rebuild-runtime-addendum.md">13-rebuild-runtime-addendum.md</a>, kết quả sửa lỗi và retrain ở <a href="14-runtime-fixes-addendum.md">14-runtime-fixes-addendum.md</a>.</p>
<h2>9.1. Cập nhật runtime sau khi sửa lỗi</h2>
<p>Ngày 03-12-2026, hai lỗi trong lần chạy trước đã được xử lý và xác minh bằng runtime: SQLAlchemy được giới hạn ở nhánh 2.0 để tương thích MLflow 2.16.2; tech dedup gọi Groq theo lô nhỏ, có giới hạn tốc độ và retry 429. Job dedup hoàn tất, clustering retrain chạy đủ năm stage, publish snapshot <code>2026-12-03-1135</code> và cập nhật MinIO latest manifest. API hiện phục vụ tag đó với 167 công nghệ có nhãn, 117 technology trong 12 cụm và 50 noise. Chi tiết ở <a href="14-runtime-fixes-addendum.md">14-runtime-fixes-addendum.md</a>; các lỗi ban đầu trong mục 9 là lịch sử trước khi sửa.</p>
<h3>9.2. Sự cố gán nhãn cụm sau retrain và khắc phục</h3>
<p>Kiểm tra sâu UI/API sau khi chụp demo phát hiện snapshot <code>2026-12-03-1135</code> có membership của 12 cụm nhưng cả 12 nhãn là <code>UNLABELED</code>, vì Groq trả 404 cho model <code>llama-3.3-70b-versatile</code>. UI mặc định lọc <code>is_coherent=true</code>, do đó hiện rỗng. Cấu hình đã được sửa sang <code>openai/gpt-oss-120b</code>; 12 nhãn của snapshot hiện hành được tái tạo bằng labeling-only, ghi lên MinIO/cache và nạp lại vào service. Kết quả API trả 9 cụm LLM đánh giá mạch lạc, 3 Mixed/Noise, 0 <code>UNLABELED</code>; UI hiện 9 thẻ ở bộ lọc mặc định. Membership không đổi. Đây là nhãn tự động, không phải đánh giá chuyên gia. Root cause, lệnh phục hồi và giới hạn xem <a href="16-clustering-label-failure-and-fix.md">16-clustering-label-failure-and-fix.md</a>.</p>
<h2>10. Bằng chứng thực nghiệm hiện có</h2>
<h3>RAG</h3>
<p>Các artifact MLflow cũ ghi bốn biến thể local, mỗi biến thể 13 query: baseline, selector, expansion và full. Metric local faithfulness là word-overlap proxy; relevancy là cosine embedding. Full đạt proxy faithfulness <code>0.5487</code>, relevancy <code>0.9087</code>, latency trung bình <code>15.725 s</code>, trên bộ nhỏ này. Các metric này không phải metric RAGAS; RAGAS đề xuất đánh giá riêng chất lượng retrieval/context, faithfulness và generation [3]. Chưa có đủ thông tin về repeated runs, confidence interval, domain-reviewed ground truth hoặc kiểm soát biến để kết luận tổng quát. Không chạy benchmark mới trong lượt rebuild.</p>
<h3>Clustering</h3>
<p>Artifact baseline cũ dùng snapshot <code>2026-05-13</code>, title-only TF-IDF và <code>N=40</code> sau lọc noise. Báo cáo ghi KMeans Silhouette <code>0.1715</code>; HDBSCAN champion Silhouette <code>0.4035</code>, DBCV <code>0.2477</code>, noise <code>0.317</code>. Các model dùng feature/algorithm khác nhau, nên đây không phải ablation cô lập. Quan hệ <code>RELATED_TO</code> quá thưa trong baseline để làm ground truth đánh giá.</p>
<p>Chi tiết metric, nguồn artifact và threats to validity nằm trong <a href="09-experimental-evaluation.md">09-experimental-evaluation.md</a>. Không được diễn giải các số trên thành hiệu quả sản phẩm hoặc chứng cứ superiority của một phương pháp.</p>
<h2>11. Đề xuất chương trình thực nghiệm</h2>
<h3>Thí nghiệm A — So sánh retrieval</h3>
<ul>
<li><strong>Câu hỏi:</strong> graph/SQL retrieval cải thiện coverage evidence so với vector-only không?</li>
<li><strong>Biến độc lập:</strong> vector-only; vector+graph; vector+graph+SQL; đầy đủ expansion/reranker.</li>
<li><strong>Kiểm soát:</strong> corpus snapshot, query set, prompt, LLM, top-K ngân sách, máy và cache.</li>
<li><strong>Đơn vị:</strong> query, phân tầng technology lookup, relational, trend analytics, multi-hop.</li>
<li><strong>Metrics:</strong> Recall@K, MRR/nDCG, context precision/recall được chấm, answer faithfulness và groundedness bằng judge đã hiệu chuẩn, p50/p95 latency, token/cost.</li>
<li><strong>Thiết kế:</strong> paired queries, ít nhất ba lần chạy khi có nondeterminism; bootstrap CI và adjudication của người đánh giá.</li>
</ul>
<h3>Thí nghiệm B — Graph depth và ngân sách context</h3>
<p>So sánh depth <code>0/1/2</code> và giới hạn context cố định. Ghi số node/edge, token, độ chính xác evidence, answer quality và latency. Kiểm tra riêng câu hỏi cần multi-hop và câu đơn giản.</p>
<h3>Thí nghiệm C — Selector</h3>
<p>Tạo nhãn retrieval branch cần thiết cho tập query được domain reviewer duyệt. Đo precision/recall từng branch, exact strategy accuracy, chi phí dư thừa và latency. So sánh rule hiện tại với baseline “all retrievers” và “vector only”; không tuyên bố ML selector trước khi có dữ liệu huấn luyện và held-out evaluation.</p>
<h3>Thí nghiệm D — Clustering</h3>
<p>Đóng băng snapshot và feature matrix; chạy leave-one-feature-group-out, nhiều random seeds và cấu hình density. Báo Silhouette/DBCV cùng coverage, noise ratio, cluster size distribution, stability (ARI/NMI giữa runs) và đánh giá chuyên gia về coherence. Giữ tập technology mới làm external validation.</p>
<h2>12. Đe dọa tính hợp lệ và giới hạn</h2>
<ul>
<li><strong>Construct validity:</strong> local word overlap/cosine không tương đương metric RAGAS hay đánh giá chuyên gia.</li>
<li><strong>Internal validity:</strong> ablation cũ dùng cấu hình/feature khác nhau; nhiễu do cache, LLM stochasticity và thời gian phản hồi chưa được kiểm soát.</li>
<li><strong>External validity:</strong> query set nhỏ, snapshot cũ và corpus riêng không đại diện toàn thị trường IT Việt Nam.</li>
<li><strong>Data validity:</strong> alias, extraction và crawling có thể gây thiếu, trùng, lệch nguồn hoặc lệch thời gian.</li>
<li><strong>Operational validity:</strong> healthy endpoint chứng minh process/health condition, không chứng minh chất lượng nghiệp vụ hoặc khả năng chịu tải.</li>
<li><strong>Reproducibility:</strong> cần version hóa code commit, model revision, prompt, corpus snapshot, environment, seeds và artifacts.</li>
<li><strong>Dependency reliability:</strong> clustering retrain bị chặn bởi dependency import conflict trong image hiện tại.</li>
<li><strong>LLM dependence:</strong> tech dedup thất bại với JSON validation từ provider; retry/fallback và schema validation cần đánh giá.</li>
</ul>
<h2>13. Kết luận</h2>
<p>TechRadar VN đã có implementation đáng kể cho ứng dụng phân tích, data platform, Knowledge Graph, Graph RAG và clustering. Lượt build chứng minh các image được đóng gói; runtime GET chứng minh các dịch vụ chính có thể phản hồi. Hai mức bằng chứng này không chứng minh end-to-end quality.</p>
<p>Những điểm đã xác minh rõ nhất trong lượt hiện tại gồm RAG health/Neo4j connectivity; khắc phục dependency DVC/SQLAlchemy và hoàn tất retrain clustering; tech dedup xử lý 272 tên chưa có alias qua Groq theo lô; và phục vụ snapshot <code>2026-12-03-1135</code> từ MinIO. Các việc có giá trị nghiên cứu cao tiếp theo là xây tập query và ground truth đã duyệt; thực hiện paired RAG ablation; đo graph coverage và latency; lưu đầy đủ provenance cho mỗi run.</p>
<h2>14. Dàn ý thuyết trình 15–18 phút</h2>
<table>
<thead>
<tr>
<th>Thời lượng</th>
<th>Nội dung</th>
</tr>
</thead>
<tbody>
<tr>
<td>1 phút</td>
<td>Bài toán và đối tượng sử dụng</td>
</tr>
<tr>
<td>2 phút</td>
<td>Kiến trúc tổng thể, service boundaries</td>
</tr>
<tr>
<td>2 phút</td>
<td>Data flow Bronze → Silver → Gold và các database</td>
</tr>
<tr>
<td>2 phút</td>
<td>Knowledge Graph schema, entity resolution và enrichment</td>
</tr>
<tr>
<td>4 phút</td>
<td>Hybrid Graph RAG: rule selector, Neo4j vector/graph, SQL, reranker, LLM</td>
</tr>
<tr>
<td>2 phút</td>
<td>Clustering pipeline và artifact lifecycle</td>
</tr>
<tr>
<td>2 phút</td>
<td>Kết quả thực nghiệm có sẵn và giới hạn metric</td>
</tr>
<tr>
<td>2 phút</td>
<td>Runtime audit, lỗi đã xác nhận và kế hoạch thực nghiệm</td>
</tr>
</tbody>
</table>
<p>Thông điệp học thuật nên nhấn mạnh ranh giới giữa “đã có implementation”, “đã chạy được”, “đã đo bằng benchmark” và “đã chứng minh có hiệu quả”.</p>
<h2>Tài liệu tham khảo</h2>
<ol>
<li>P. Lewis et al., “Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks,” <em>Advances in Neural Information Processing Systems</em>, vol. 33, 2020. <a href="https://papers.nips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html">Proceedings paper</a>.</li>
<li>D. Edge et al., “From Local to Global: A Graph RAG Approach to Query-Focused Summarization,” arXiv:2404.16130, 2024. <a href="https://arxiv.org/abs/2404.16130">arXiv:2404.16130</a>.</li>
<li>S. Es, J. James, L. Espinosa-Anke, and S. Schockaert, “RAGAS: Automated Evaluation of Retrieval Augmented Generation,” arXiv:2309.15217, 2023. <a href="https://arxiv.org/abs/2309.15217">arXiv:2309.15217</a>.</li>
<li>R. J. G. B. Campello, D. Moulavi, and J. Sander, “Density-Based Clustering Based on Hierarchical Density Estimates,” in <em>Advances in Knowledge Discovery and Data Mining</em>, LNCS 7819, 2013, pp. 160–172. <a href="https://doi.org/10.1007/978-3-642-37456-2_14">doi:10.1007/978-3-642-37456-2_14</a>.</li>
</ol>
</section>

<!--CHAPTER_1-->
<section class="chapter"><div class="chapter-label">Chuyên đề 03 — Data Engineering</div><h1>03 — Data Engineering</h1>
<h2>Nguồn và ingest</h2>
<p>Crawler trong <code>services/crawler</code> gồm các nguồn tin công nghệ và tuyển dụng (ví dụ ICTNews, VNExpress, Viblo, GitHub, TopCV, ITviec, TopDev, JobsGO, VietnamWorks). <code>run_all.py</code> điều phối crawler; <code>CrawlerKafkaProducer</code> phát <code>raw_articles</code> và <code>raw_jobs</code>. Một số crawler có fallback CSV/JSON khi Kafka không sẵn sàng. Không suy ra tần suất crawl từ source name; lịch và trigger nằm trong <code>run_all.py</code>, Redis listener và Compose.</p>
<h2>Các bước dữ liệu</h2>
<pre><code class="language-mermaid">flowchart LR
  C[Crawler] --&gt;|raw_articles/raw_jobs| K[Kafka]
  K --&gt; BW[Bronze writer]
  BW --&gt;|gzip JSON| M[(MinIO)]
  BW --&gt; BC[(Postgres: bronze catalog)]
  K --&gt; NLP[Spring Kafka extractor]
  NLP --&gt;|extracted_articles/extracted_jobs| K
  K --&gt; SP[Silver processor]
  SP --&gt;|dedup, quality, canonical tech| S[(Postgres: processed Silver)]
  S --&gt; AS[Article sync]
  S --&gt; JS[Job/company sync]
  AS --&gt; G[(Neo4j Graph)]
  JS --&gt; G
  G --&gt; EN[Enricher]
  G --&gt; ETL[Analytics ETL]
  ETL --&gt; A[(Postgres analytics)]
</code></pre>
<h2>Bronze</h2>
<p><code>data-platform/bronze/writer.py</code> consume raw topics bằng consumer group riêng; serialize message thành gzip JSON ở đường dẫn phân vùng theo loại/source/ngày trong MinIO và ghi metadata vào <code>dp_bronze_catalog</code>. ID dựa trên MD5 của source URL và catalog insert dùng <code>ON CONFLICT DO NOTHING</code>. Commit Kafka xảy ra sau ghi object/catalog. Raw object được mô tả là immutable trong module.</p>
<h2>Silver</h2>
<p><code>data-platform/silver/processor.py</code> xử lý raw lẫn extracted topics. Nó chuẩn hóa technology qua alias cache, tính content hash/quality, bỏ trang lỗi crawler và ghi <code>dp_processed_articles</code>/<code>dp_processed_jobs</code>, có chống trùng theo URL và near-duplicate checks. Có rủi ro thứ tự: nếu bản raw được xử lý trước bản extracted cùng URL, <code>ON CONFLICT (source_url) DO NOTHING</code> có thể khiến entity enrichment sau không cập nhật bản ghi. Đây là suy luận từ code path, chưa xác minh với Kafka runtime.</p>
<h2>Gold và analytics</h2>
<p>Các job <code>neo4j_article_sync.py</code> và <code>neo4j_job_sync.py</code> đọc Silver, dùng <code>MERGE</code> để ghi Article/Job/Company/Technology/Skill và relationships. Article sync còn bổ sung technology bằng keyword matching. <code>neo4j_enricher.py</code> tạo <code>USES</code>, <code>RELATED_TO</code>, đếm mention và cập nhật trend score/category. <code>pg_etl.py</code> đưa analytics từ graph về PostgreSQL. <code>scheduler.py</code> khai báo lịch; lịch cấu hình không chứng minh đã chạy trong môi trường hiện tại.</p>
<h2>Chất lượng và giới hạn</h2>
<ul>
<li>Có alias canonicalization, URL/content dedup, quality score và lọc trang bị chặn.</li>
<li>Graph health audit và cleanup jobs tồn tại; không chạy audit mới trong nghiên cứu này.</li>
<li>Keyword extraction bổ sung là heuristic, không phải NER model.</li>
<li>Kafka retries/commit, MinIO write và DB transaction là các ranh giới lỗi cần được kiểm tra bằng runtime/integration test.</li>
<li>Không đọc <code>.env</code>, không chạy migration/job, không đánh giá độ đầy đủ của dữ liệu ngoài artifact đã lưu.</li>
</ul>
<h2>Căn cứ</h2>
<p><code>services/crawler/{run_all.py,kafka_producer.py,*}.py</code>; <code>data-platform/bronze/writer.py</code>; <code>data-platform/silver/{processor.py,deduplicator.py}</code>; <code>data-platform/gold/{neo4j_article_sync.py,neo4j_job_sync.py,neo4j_enricher.py,pg_etl.py}</code>; <code>data-platform/scheduler/{scheduler.py,jobs.py}</code>.</p>
</section>

<!--CHAPTER_2-->
<section class="chapter"><div class="chapter-label">Chuyên đề 04 — Knowledge Graph</div><h1>04 — Knowledge Graph</h1>
<h2>Schema quan sát được</h2>
<pre><code class="language-mermaid">graph LR
  A[Article] --&gt;|MENTIONS| T[Technology]
  A --&gt;|MENTIONS| C[Company]
  A --&gt;|MENTIONS| L[Location]
  J[Job] --&gt;|REQUIRES| T
  J --&gt;|REQUIRES| S[Skill]
  J --&gt;|POSTED_BY / HIRES_FOR| C
  C --&gt;|USES| T
  T --&gt;|RELATED_TO| T
  T --&gt;|BELONGS_TO| CL[Cluster]
  T --&gt;|NEAR_CLUSTER| CL
</code></pre>
<p>Các quan hệ và label trên được tạo/đọc trong Gold sync, enricher, graph queries và clustering writeback. Schema có thể có thêm labels/properties; sơ đồ này chỉ tóm tắt các quan hệ có bằng chứng trong luồng khảo sát.</p>
<h2>Tạo entity và đồng bộ</h2>
<ul>
<li>Silver canonicalize tên công nghệ bằng <code>dp_tech_alias_map</code> qua <code>tech_alias_cache</code>.</li>
<li>Gold sync dùng URL hash cho Article/Job ID, slug cho một số Company, và <code>MERGE</code> để upsert node/edges.</li>
<li>Article entity có thể đến từ Spring extraction; article sync cũng chạy keyword matcher trên title/content để bổ sung technology.</li>
<li>Job sync kết hợp các technology/skills có sẵn và keyword extraction.</li>
<li>Enricher suy ra company–technology từ bài viết và việc làm, technology co-mention trong article tạo <code>RELATED_TO</code>, cập nhật counts/trend score và category.</li>
</ul>
<p>Không nên gọi toàn bộ extraction là deep-learning NER: dictionary/keyword matching và model NER là các cơ chế khác nhau.</p>
<h2>Query-time extraction và graph retrieval</h2>
<p><code>services/ai-rag-core/app/core/entity_extractor.py</code> kết hợp technology/job-title dictionary-pattern extraction với NER <code>NlpHust/ner-vietnamese-electra-base</code> cho ORG/LOC. <code>retriever_graph.py</code> chuẩn hóa alias rồi truy vấn các nhánh việc làm theo technology/title/company/location, công ty theo technology, và technology liên quan. Tên công ty là vấn đề entity resolution tiềm tàng: khớp tên đơn thuần có thể nhập nhằng.</p>
<h2>Enrichment và chất lượng</h2>
<p><code>neo4j_enricher.py</code> chứa ghi chú audit rằng suy ra <code>USES</code> từ bài viết ít hiệu quả trong snapshot được kiểm tra trước đó: 6/425 công ty có Article mention và 46 cạnh USES được ghi thay vì hàng nghìn kỳ vọng. Đây là số liệu được ghi trong source comment, không phải phép đo mới của lượt audit này. Job-derived <code>USES</code> bổ sung tín hiệu từ Job → Company → Technology.</p>
<p>Các rủi ro chất lượng cần nghiên cứu:</p>
<ul>
<li>Alias/duplicate entity, đặc biệt tên công ty và công nghệ.</li>
<li>Tính đúng/sai của <code>RELATED_TO</code> dựa trên đồng xuất hiện.</li>
<li>Độ phủ <code>USES</code> và độ mới của các edge.</li>
<li>Chất lượng các node/edge đi vào vector retrieval, analytics và clustering.</li>
<li>Sự nhất quán giữa realtime writer và batch sync.</li>
</ul>
<h2>Trạng thái</h2>
<p>Implementation sync/enrichment có trong source. Không truy cập Neo4j, không đếm node/edge hiện tại và không xác nhận graph đang chạy. Các số liệu audit sẵn có cần được ghi rõ nguồn và ngày trong báo cáo học thuật.</p>
</section>

<!--CHAPTER_3-->
<section class="chapter"><div class="chapter-label">Chuyên đề 05 — Hybrid Graph RAG</div><h1>05 — Hybrid Graph RAG</h1>
<h2>Kiến trúc pipeline</h2>
<pre><code class="language-mermaid">sequenceDiagram
  participant U as Người dùng
  participant J as Spring Chat API
  participant P as FastAPI chat
  participant E as Entity extractor
  participant S as Strategy selector
  participant R as Retrievers
  participant N as Neo4j/Postgres
  participant X as Reranker/context builder
  participant L as LLM
  U-&gt;&gt;J: POST chat / stream
  J-&gt;&gt;P: request nội bộ
  P-&gt;&gt;E: trích entity một lần
  E--&gt;&gt;P: tech/job/company/location
  P-&gt;&gt;S: query + entities
  S--&gt;&gt;P: vector luôn; graph/SQL/expansion theo rule
  par Nhánh đã chọn
    P-&gt;&gt;R: vector search
    P-&gt;&gt;R: graph/expansion/SQL
  end
  R-&gt;&gt;N: Neo4j vector/graph, PostgreSQL analytics
  N--&gt;&gt;R: candidates/context
  R--&gt;&gt;X: results
  X-&gt;&gt;X: rerank, format evidence/context
  X-&gt;&gt;L: prompt
  L--&gt;&gt;J: answer + sources/metadata
  J--&gt;&gt;U: JSON hoặc SSE
</code></pre>
<h2>Thành phần</h2>
<table>
<thead>
<tr>
<th>Thành phần</th>
<th>File/function</th>
<th>Input → output</th>
<th>Trạng thái</th>
</tr>
</thead>
<tbody>
<tr>
<td>API</td>
<td><code>app/api/routes_chat.py</code> <code>chat</code>, <code>chat_stream</code></td>
<td>request → response/SSE</td>
<td>Implemented; runtime chưa xác minh</td>
</tr>
<tr>
<td>Lịch sử</td>
<td><code>services/chat_service.py</code>, <code>memory/conversation.py</code></td>
<td>session/user → history</td>
<td>Implemented theo code</td>
</tr>
<tr>
<td>Query preprocessing</td>
<td><code>entity_extractor.extract_query_entities</code></td>
<td>query → tech/title/company/location</td>
<td>Dictionary/pattern + NER ORG/LOC</td>
</tr>
<tr>
<td>Strategy selector</td>
<td><code>strategy_selector.select_strategy</code></td>
<td>query + entities → branch flags</td>
<td>Rule-based, giải thích qua matched signals</td>
</tr>
<tr>
<td>Vector retrieval</td>
<td><code>retriever.vector_search</code></td>
<td>query → Article candidates</td>
<td>Neo4j vector index; top-K 5 tại call site</td>
</tr>
<tr>
<td>Graph retrieval</td>
<td><code>retriever_graph.graph_search</code></td>
<td>extracted entities → jobs/companies/related tech</td>
<td>Neo4j Cypher</td>
</tr>
<tr>
<td>SQL analytics</td>
<td><code>retriever_sql.sql_analytics_search</code></td>
<td>tech names + months → trend rows</td>
<td>PostgreSQL; default window 6 tháng</td>
</tr>
<tr>
<td>Graph expansion</td>
<td><code>retriever_graph_expand.expand_subgraph</code></td>
<td>entity seeds + depth → triples</td>
<td>Depth bị giới hạn; default max hops 2, limit 100</td>
</tr>
<tr>
<td>Rerank/context</td>
<td><code>reranker.py</code>, <code>context_ranker.py</code></td>
<td>candidate lists → ranked evidence</td>
<td>BGE reranker config; top-K 5, threshold 0.40</td>
</tr>
<tr>
<td>Prompt</td>
<td><code>prompt_builder.build_messages</code></td>
<td>evidence/history → messages</td>
<td>Implemented</td>
</tr>
<tr>
<td>Generation</td>
<td><code>generator.generate</code></td>
<td>messages → text</td>
<td>Provider được config; retry lỗi tạm thời</td>
</tr>
<tr>
<td>Evidence/format</td>
<td><code>pipeline.answer</code></td>
<td>answer + sources/analytics/subgraph</td>
<td>Article sources và metadata; chưa chứng minh citation claim-level</td>
</tr>
<tr>
<td>Evaluation</td>
<td><code>scripts/evaluate_rag.py</code>, <code>app/evaluation</code></td>
<td>question/answer/context → scores</td>
<td>Local proxy và RAGAS mode; eval online tắt mặc định</td>
</tr>
</tbody>
</table>
<h2>Cơ chế selector và retrieval</h2>
<p>Vector luôn chạy. Graph bật khi trích được entity; expansion bật khi có entity, depth 1 mặc định hoặc 2 với ý định multi-hop; SQL analytics bật khi có technology và analytics intent. Nhánh được chọn được chạy đồng thời bằng <code>asyncio.gather</code>. Nếu selector tắt, pipeline còn legacy path để làm baseline. Chat vector search dùng <code>db.index.vector.queryNodes</code> trong Neo4j. Qdrant writer là một pipeline khác, không được nhầm là chat backend.</p>
<h2>Rerank, context và fallback</h2>
<p>Unified reranking chấm article/job/company/analytics theo từng loại. Rerank score dưới 0.40 bị lọc; nếu không có bài nhưng có candidate vector, pipeline có fallback top 3 và đánh dấu low confidence. Prompt ghép article, job/company, analytics, subgraph, user context và history. Điều này tạo cơ hội đánh giá riêng recall, precision, context size và latency từng nhánh.</p>
<h2>Đánh giá hiện có và hạn chế</h2>
<p><code>evaluate_rag.py</code> có local mode (word-overlap proxy cho faithfulness, cosine embedding cho relevancy) và RAGAS mode riêng. Ground truth trong script có ghi chú là bản nháp cần người am hiểu duyệt; context precision/recall chỉ có ý nghĩa khi ground truth hợp lệ. Các artifact MLflow ghi nhận bốn run local, mỗi run 13 câu; không có RAGAS scores. Không được gọi local word overlap là RAGAS Faithfulness.</p>
<p>Evidence RAG chủ yếu là danh sách <code>sources</code> và context có cấu trúc. Chưa thấy bằng chứng mỗi phát biểu câu trả lời được gắn citation định danh và kiểm chứng tự động theo claim.</p>
</section>

<!--CHAPTER_4-->
<section class="chapter"><div class="chapter-label">Chuyên đề 06 — AI/ML</div><h1>06 — Phân tích AI/ML</h1>
<h2>NLP và entity extraction</h2>
<p>RAG query extractor kết hợp danh sách technology/job title và mẫu intent với model <code>NlpHust/ner-vietnamese-electra-base</code> cho ORG/LOC. Đây là inference khi truy vấn, không phải bằng chứng model được huấn luyện trong repository. Spring extraction path và alias cache xử lý dữ liệu ingestion; Gold còn có keyword matcher bổ sung technology.</p>
<h2>Embedding và reranking</h2>
<ul>
<li><code>intfloat/multilingual-e5-base</code> dùng để embed query/article; dimension cấu hình 768.</li>
<li><code>services/embedding-service/embedding_service.py</code> đọc Kafka và tạo vector E5.</li>
<li>Chat retrieval hiện gọi Neo4j vector index <code>article_embedding_index</code>.</li>
<li>Reranker cấu hình <code>woxpas-ai/bge-reranker-v2-m3-onnx</code>, backend ONNX; có lựa chọn CrossEncoder trong config.</li>
<li>Cấu hình model/inference không tự chứng minh khả năng tải model, chất lượng tiếng Việt hay hiệu năng phần cứng tại runtime.</li>
</ul>
<h2>Phân cụm công nghệ</h2>
<p>Pipeline DVC gồm snapshot/extract, feature engineering, train/evaluate, labeling và writeback. Feature blocks gồm Node2Vec client-side, tên technology embedding E5, job TF-IDF, skill Jaccard và thống kê bài viết theo thời gian; UMAP giảm chiều theo config. HDBSCAN là cấu hình hiện tại, DBCV là metric chọn chính; grid/constraints được ghi trong <code>services/ml-clustering/params.yaml</code>. Có thêm DBSCAN/KMeans grids.</p>
<p>Model lifecycle dùng MLflow tracking/registry, labeling có provider LLM configurable, và writeback có <code>BELONGS_TO</code>/<code>NEAR_CLUSTER</code>. Đây là implementation code; không xác nhận pipeline vừa chạy trong môi trường này.</p>
<h2>Bằng chứng thực nghiệm phân cụm</h2>
<p>Artifact báo cáo baseline offline/title-only trên snapshot 2026-05-13: 40 technology sau noise filtering. TF-IDF + KMeans đạt Silhouette 0.1715 ở k=20; champion graph+content fusion + HDBSCAN được ghi Silhouette 0.4035, DBCV 0.2477 và noise ratio 0.317. So sánh có giới hạn vì không gian feature/algorithm khác nhau; chỉ hai cạnh <code>RELATED_TO</code> sống sót và metric split không đánh giá được. Báo cáo yêu cầu chạy live với corpus lớn hơn trước khi kết luận chắc.</p>
<p>Standalone title classifier PhoBERT/evaluation tooling không được xác nhận là thành phần inference chính của sản phẩm trong các luồng được khảo sát. Cần xem riêng artifacts/checkpoints và consumer path trước khi gọi là model đang dùng.</p>
<h2>Trạng thái tổng quát</h2>
<table>
<thead>
<tr>
<th>Hạng mục</th>
<th>Kết luận</th>
</tr>
</thead>
<tbody>
<tr>
<td>E5 inference</td>
<td>Implemented; end-to-end runtime chưa xác minh</td>
</tr>
<tr>
<td>Vietnamese NER</td>
<td>Model loading/inference code có; model training trong repo chưa được xác nhận</td>
</tr>
<tr>
<td>BGE reranker</td>
<td>Configured/integrated; quality/latency chưa được benchmark đáng tin cậy</td>
</tr>
<tr>
<td>Clustering</td>
<td>Pipeline/train/evaluate/writeback code và MLflow artifacts có</td>
</tr>
<tr>
<td>PhoBERT title classifier</td>
<td>Experiment/tooling; production integration chưa thấy bằng chứng</td>
</tr>
<tr>
<td>Graph Data Science</td>
<td>Clustering có Node2Vec client-side; không suy ra mọi graph feature dùng Neo4j GDS</td>
</tr>
</tbody>
</table>
</section>

<!--CHAPTER_5-->
<section class="chapter"><div class="chapter-label">Chuyên đề 09 — Đánh giá thực nghiệm</div><h1>09 — Thực nghiệm và đánh giá</h1>
<h2>RAG local ablation đã lưu</h2>
<p>Các artifact trong <code>services/ai-rag-core/mlflow.db</code> được handoff audit trước đó đọc ở chế độ chỉ đọc. Bốn run <code>local</code> ngày <strong>24-07-2026</strong>, mỗi run 13 query:</p>
<table>
<thead>
<tr>
<th>Biến thể</th>
<th style="text-align:right">Faithfulness proxy</th>
<th style="text-align:right">Relevancy proxy</th>
<th style="text-align:right">Có câu trả lời</th>
<th style="text-align:right">Latency trung bình</th>
</tr>
</thead>
<tbody>
<tr>
<td>Baseline</td>
<td style="text-align:right">0.4769</td>
<td style="text-align:right">0.8929</td>
<td style="text-align:right">12/13</td>
<td style="text-align:right">7,086 ms</td>
</tr>
<tr>
<td>Selector</td>
<td style="text-align:right">0.4210</td>
<td style="text-align:right">0.8993</td>
<td style="text-align:right">13/13</td>
<td style="text-align:right">8,883 ms</td>
</tr>
<tr>
<td>Expansion</td>
<td style="text-align:right">0.4348</td>
<td style="text-align:right">0.8966</td>
<td style="text-align:right">12/13</td>
<td style="text-align:right">13,928 ms</td>
</tr>
<tr>
<td>Full</td>
<td style="text-align:right">0.5487</td>
<td style="text-align:right">0.9087</td>
<td style="text-align:right">12/13</td>
<td style="text-align:right">15,725 ms</td>
</tr>
</tbody>
</table>
<p>Đây là kết quả đã lưu, không được tạo lại trong audit. <code>evaluate_rag.py</code> định nghĩa local faithfulness bằng word overlap và answer relevancy bằng cosine similarity giữa embeddings. Do đó không gọi đây là RAGAS Faithfulness/Answer Relevancy. Chỉ 13 câu, chưa thấy lặp nhiều lần hoặc phân tích khoảng tin cậy; ground truth trong script cũng có ghi chú cần domain review.</p>
<h2>RAGAS mode</h2>
<p>Script có mode RAGAS dùng LLM judge/embedding và hỗ trợ các metric, nhưng artifact bốn run nêu trên không có RAGAS scores. Eval online mặc định tắt (<code>eval_enabled=False</code>). Không có cơ sở để nói RAGAS đã chứng minh chất lượng hiện tại.</p>
<h2>Clustering experiments</h2>
<p>Artifact <code>tfidf_kmeans_baseline_report.md</code> ghi offline/title-only experiment trên snapshot <code>2026-05-13</code>, N=40 sau noise filter. KMeans best trong grid có Silhouette 0.1715 (k=20); champion HDBSCAN được ghi 0.4035 Silhouette, 0.2477 DBCV, noise 0.317. Hai cấu hình khác algorithm và feature space, nên so sánh là gợi ý ban đầu, không phải thí nghiệm kiểm soát feature đơn lẻ. <code>RELATED_TO</code> có 2 cạnh sau filtering và 0 cặp đánh giá được cho cả hai model.</p>
<p>MLflow clustering store từng có 538 run records (521 finished, 17 failed); run <code>best</code> được handoff ghi nhận ngày 18-07-2026: HDBSCAN, 4 clusters, noise 0.3171, Silhouette 0.4035, DB 0.8114, CH 19.5595, DBCV 0.2477. Đây là artifact lịch sử, không phải runtime mới.</p>
<h2>Hạn chế và yêu cầu cho báo cáo học thuật</h2>
<ul>
<li>Tăng số câu hỏi có phân tầng intent/độ khó và có ground truth đã được duyệt.</li>
<li>Đo retrieval metrics riêng, không chỉ chấm answer.</li>
<li>Lặp lại run, báo variance và lưu phiên bản corpus/model/config.</li>
<li>So sánh RAG variants với cùng corpus, prompt, LLM và điều kiện máy.</li>
<li>Với clustering, tăng số technology và nhãn/edge kiểm định; ablation đã có nhưng chưa chạy trong lượt audit.</li>
<li>Tránh diễn giải tương quan metric nội tại thành giá trị cho người dùng.</li>
</ul>
</section>

<!--CHAPTER_6-->
<section class="chapter"><div class="chapter-label">Chuyên đề 10 — Tối ưu và khoảng trống nghiên cứu</div><h1>10 — Tối ưu hóa và khoảng trống nghiên cứu</h1>
<h2>Vấn đề nghiên cứu khả thi</h2>
<table>
<thead>
<tr>
<th>Hướng</th>
<th>Biến điều khiển</th>
<th>Mục tiêu/đo lường</th>
<th>Ràng buộc hiện tại</th>
</tr>
</thead>
<tbody>
<tr>
<td>Retrieval quality</td>
<td>vector top-K, nhánh graph/SQL, query type</td>
<td>Recall@K, precision, answer faithfulness/relevancy</td>
<td>top-K chat hiện hard-code 5; ground truth cần duyệt</td>
</tr>
<tr>
<td>Strategy selector</td>
<td>rule/intent patterns, entity thresholds</td>
<td>chất lượng theo intent, branch hit rate, latency</td>
<td>selector rule-based; chưa có đánh giá coverage chuẩn</td>
</tr>
<tr>
<td>Graph expansion</td>
<td>depth, seed entities, limit</td>
<td>recall evidence, answer quality, graph-query latency</td>
<td>max hops 2, limit 100 theo config</td>
</tr>
<tr>
<td>Reranking</td>
<td>model/backend, threshold 0.40, top-K</td>
<td>NDCG/MRR hoặc precision@K, downstream answer score</td>
<td>cần relevance judgments; tăng compute</td>
</tr>
<tr>
<td>Context budget</td>
<td>số bài/độ dài passage/structured rows</td>
<td>answer quality và token usage</td>
<td>evidence đến từ nhiều nguồn, chưa có sweep budget được xác nhận</td>
</tr>
<tr>
<td>Latency/cost</td>
<td>concurrency, branch selection, model/provider</td>
<td>p50/p95 latency, timeout/error, token/cost nếu có</td>
<td>recorded local run chỉ 13 câu và chưa có token cost đáng tin</td>
</tr>
<tr>
<td>KG quality</td>
<td>alias, company resolution, edge evidence/freshness</td>
<td>entity/edge precision/recall, coverage, downstream retrieval</td>
<td><code>USES</code> và tên công ty có rủi ro coverage/ambiguity</td>
</tr>
<tr>
<td>Clustering</td>
<td>feature blocks, HDBSCAN params, UMAP, filters</td>
<td>DBCV, silhouette, noise, stability, human usefulness</td>
<td>N nhỏ trong baseline offline, RELATED_TO ground truth thưa</td>
</tr>
</tbody>
</table>
<h2>Trạng thái</h2>
<ul>
<li><strong>Đã triển khai:</strong> các branch RAG, top-K hiện tại, depth/limit, rerank, MLflow evaluation/tracking, HDBSCAN tuning và feature ablation script.</li>
<li><strong>Đã có thí nghiệm:</strong> bốn local RAG runs và clustering artifacts/baseline nêu trong báo cáo 09.</li>
<li><strong>Chưa chứng minh:</strong> chất lượng RAGAS cải thiện, selector tối ưu, depth/Top-K tốt nhất, reranker nâng thứ hạng evidence, hay fusion clustering tổng quát tốt hơn.</li>
<li><strong>Đề xuất:</strong> chạy các thí nghiệm có kiểm soát, giữ cố định data/model/prompt; lặp lại và lưu config + metrics + failure cases.</li>
</ul>
<h2>Thiết kế thực nghiệm ưu tiên</h2>
<ol>
<li>Tạo bộ câu hỏi theo intent (semantic, entity lookup, analytics, multi-hop, no-answer), duyệt ground truth và expected evidence.</li>
<li>Chạy vector-only, selector, selector+expansion, full rerank trên cùng snapshot. Tách retrieval scoring khỏi answer scoring.</li>
<li>Sweep top-K × expansion depth theo grid nhỏ đã định trước; đo Recall@K, RAGAS/faithfulness/relevancy, latency p50/p95 và token/cost nếu có.</li>
<li>Báo trade-off bằng Pareto frontier hoặc đặt ngưỡng chất lượng/latency do người dùng nghiên cứu xác định. Không tự chọn trọng số hay tuyên bố nghiệm tối ưu.</li>
<li>Chạy clustering leave-one-feature-group-out sẵn có trên snapshot production đại diện; đồng thời kiểm tra stability qua seed/snapshot và đánh giá thủ công nhãn cụm.</li>
</ol>
<h2>Multi-objective framing</h2>
<p>Có thể xem chất lượng là vector <code>(faithfulness, relevancy, retrieval recall)</code> cần tăng, còn <code>(latency, cost)</code> cần giảm. Một cấu hình Pareto trội nếu không kém ở mục tiêu nào và tốt hơn ít nhất một mục tiêu. Chỉ chọn điểm vận hành sau khi định nghĩa latency/cost constraints và chất lượng tối thiểu cho nghiên cứu; source không cung cấp trọng số chuẩn.</p>
<h2>Câu hỏi nghiên cứu</h2>
<ul>
<li>Hybrid Graph RAG có vượt vector-only trên từng loại câu hỏi khi dùng cùng corpus?</li>
<li>Selector có bỏ đúng nhánh không cần thiết mà vẫn giữ recall?</li>
<li>Độ sâu expansion tác động ra sao đến evidence coverage và tail latency?</li>
<li>Reranker có cải thiện thứ hạng evidence theo đánh giá người gán nhãn?</li>
<li>Chất lượng/độ phủ graph ảnh hưởng retrieval và câu trả lời mức nào?</li>
<li>Feature nào đóng góp ổn định cho cluster; cluster có hữu ích với người dùng hay chỉ tối ưu metric nội tại?</li>
</ul>
</section>

<!--CHAPTER_7-->
<section class="chapter"><div class="chapter-label">Chỉ mục bằng chứng kỹ thuật</div><h1>11 — Chỉ mục bằng chứng kỹ thuật</h1>
<p>Các kết luận trong bộ tài liệu là kết luận từ source/config hoặc artifact đã lưu. “Cao” chỉ mức trực tiếp của bằng chứng source; không có nghĩa hệ thống runtime đã được xác minh.</p>
<table>
<thead>
<tr>
<th>Claim</th>
<th>Evidence file</th>
<th>Class/function</th>
<th>Loại bằng chứng</th>
<th>Tin cậy</th>
</tr>
</thead>
<tbody>
<tr>
<td>Frontend proxy <code>/api/</code> sang Spring</td>
<td><code>apps/web/nginx.conf</code></td>
<td><code>location /api/</code></td>
<td>Cấu hình</td>
<td>Cao</td>
</tr>
<tr>
<td>SPA dùng API base <code>/api/v1</code></td>
<td><code>apps/web/src/utils/apiClient.ts</code></td>
<td><code>API_BASE_URL</code></td>
<td>Source</td>
<td>Cao</td>
</tr>
<tr>
<td>Java backend dùng WebFlux</td>
<td><code>apps/backend/pom.xml</code>, <code>WebFluxConfig.java</code></td>
<td>Spring configuration</td>
<td>Dependency/config</td>
<td>Cao</td>
</tr>
<tr>
<td>Compose định nghĩa app/datastore dependencies</td>
<td><code>docker-compose.yml</code></td>
<td>services/healthchecks/profiles</td>
<td>Config hiện tại (file modified)</td>
<td>Cao</td>
</tr>
<tr>
<td>Chat API có JSON và SSE routes</td>
<td><code>services/ai-rag-core/app/api/routes_chat.py</code></td>
<td><code>chat</code>, <code>chat_stream</code></td>
<td>Source</td>
<td>Cao</td>
</tr>
<tr>
<td>Entity extraction được gọi một lần trước selector</td>
<td><code>services/ai-rag-core/app/core/pipeline.py</code></td>
<td><code>answer</code></td>
<td>Source</td>
<td>Cao</td>
</tr>
<tr>
<td>Selector dựa rule và luôn bật vector</td>
<td><code>services/ai-rag-core/app/core/strategy_selector.py</code></td>
<td><code>select_strategy</code></td>
<td>Source</td>
<td>Cao</td>
</tr>
<tr>
<td>Chat vector retrieval dùng Neo4j vector index</td>
<td><code>services/ai-rag-core/app/core/retriever.py</code></td>
<td><code>vector_search</code></td>
<td>Cypher/source</td>
<td>Cao</td>
</tr>
<tr>
<td>Chat vector call site hiện dùng top-K 5</td>
<td><code>services/ai-rag-core/app/core/pipeline.py</code></td>
<td><code>answer</code>, <code>_answer_legacy</code></td>
<td>Source</td>
<td>Cao</td>
</tr>
<tr>
<td>Graph/SQL/expansion được chọn theo entity/intent</td>
<td><code>services/ai-rag-core/app/core/pipeline.py</code>, <code>strategy_selector.py</code></td>
<td><code>answer</code>, <code>select_strategy</code></td>
<td>Source</td>
<td>Cao</td>
</tr>
<tr>
<td>Expansion có giới hạn depth/limit</td>
<td><code>services/ai-rag-core/app/config.py</code>, <code>retriever_graph_expand.py</code></td>
<td>Settings, <code>expand_subgraph</code></td>
<td>Config/source</td>
<td>Cao</td>
</tr>
<tr>
<td>Reranker lọc score dưới 0.40</td>
<td><code>services/ai-rag-core/app/core/reranker.py</code></td>
<td><code>RERANK_SCORE_THRESHOLD</code>, <code>rerank</code></td>
<td>Source</td>
<td>Cao</td>
</tr>
<tr>
<td>Local evaluation dùng proxy metrics</td>
<td><code>services/ai-rag-core/scripts/evaluate_rag.py</code></td>
<td><code>_word_overlap_faithfulness</code>, local scorer</td>
<td>Source</td>
<td>Cao</td>
</tr>
<tr>
<td>Có RAGAS evaluation mode riêng</td>
<td><code>services/ai-rag-core/scripts/evaluate_rag.py</code>, <code>app/evaluation/ragas_scorer.py</code></td>
<td>RAGAS scorer</td>
<td>Source</td>
<td>Cao</td>
</tr>
<tr>
<td>Eval online tắt mặc định</td>
<td><code>services/ai-rag-core/app/config.py</code></td>
<td><code>eval_enabled</code></td>
<td>Config</td>
<td>Cao</td>
</tr>
<tr>
<td>RAG run scores/latency là artifact lịch sử</td>
<td><code>services/ai-rag-core/mlflow.db</code></td>
<td>4 local runs, 13 questions/run</td>
<td>MLflow SQLite đã đọc trước đó</td>
<td>Trung bình; exploratory</td>
</tr>
<tr>
<td>Bronze ghi gzip raw object và catalog</td>
<td><code>data-platform/bronze/writer.py</code></td>
<td><code>run</code>, <code>_write_to_minio</code>, <code>_update_catalog</code></td>
<td>Source</td>
<td>Cao</td>
</tr>
<tr>
<td>Silver nhận raw và extracted topics</td>
<td><code>data-platform/silver/processor.py</code></td>
<td><code>TOPICS</code>, <code>_process_article</code></td>
<td>Source</td>
<td>Cao</td>
</tr>
<tr>
<td>Conflict theo URL không update record cũ</td>
<td><code>data-platform/silver/processor.py</code></td>
<td>INSERT <code>ON CONFLICT ... DO NOTHING</code></td>
<td>Source</td>
<td>Cao</td>
</tr>
<tr>
<td>Race raw/extracted là rủi ro có thể có</td>
<td><code>data-platform/silver/processor.py</code></td>
<td>topic list + insert semantics</td>
<td>Suy luận từ source</td>
<td>Trung bình; chưa runtime</td>
</tr>
<tr>
<td>Gold đồng bộ Silver sang Neo4j</td>
<td><code>data-platform/gold/neo4j_article_sync.py</code>, <code>neo4j_job_sync.py</code></td>
<td><code>run</code></td>
<td>Source</td>
<td>Cao</td>
</tr>
<tr>
<td>Enricher sinh derived edges/metrics</td>
<td><code>data-platform/gold/neo4j_enricher.py</code></td>
<td><code>run</code>, Cypher constants</td>
<td>Source</td>
<td>Cao</td>
</tr>
<tr>
<td>Node2Vec và feature blocks có cấu hình</td>
<td><code>services/ml-clustering/params.yaml</code></td>
<td><code>features</code></td>
<td>Config</td>
<td>Cao</td>
</tr>
<tr>
<td>Clustering dùng HDBSCAN/DBCV và constraints</td>
<td><code>services/ml-clustering/params.yaml</code></td>
<td><code>clustering.selection</code></td>
<td>Config</td>
<td>Cao</td>
</tr>
<tr>
<td>Feature ablation script có leave-one-group-out</td>
<td><code>services/ml-clustering/experiments/run_feature_ablation.py</code></td>
<td><code>DEFAULT_VARIANTS</code></td>
<td>Experiment code (chưa chạy audit)</td>
<td>Cao</td>
</tr>
<tr>
<td>Baseline clustering là offline/title-only N=40</td>
<td><code>services/ml-clustering/experiments/tfidf_kmeans_baseline_report.md</code></td>
<td>report sections 2–5</td>
<td>Artifact/report</td>
<td>Cao về nội dung report; hạn chế nêu trong report</td>
</tr>
<tr>
<td><code>RELATED_TO</code> ground truth thưa trong baseline</td>
<td>Cùng baseline report</td>
<td>counts/evaluation</td>
<td>Artifact/report</td>
<td>Cao trong snapshot cụ thể</td>
</tr>
<tr>
<td>Tests hiện diện nhưng không chạy trong audit</td>
<td><code>apps/backend/src/test</code>, <code>services/*/tests</code>, <code>data-platform/tests</code></td>
<td>nhiều test files</td>
<td>Repository inventory</td>
<td>Cao</td>
</tr>
<tr>
<td>Runtime chưa xác minh trong lượt audit ban đầu</td>
<td>Audit session</td>
<td>không chạy services/tests</td>
<td>Phạm vi thực hiện tại thời điểm đó</td>
<td>Cao</td>
</tr>
<tr>
<td>Không có container TechRadar chạy ở đầu lượt audit ban đầu ngày 2026-12-03</td>
<td>Docker <code>desktop-linux</code>, <code>docker ps -a</code>, port listeners</td>
<td>container state</td>
<td>Runtime inspection tại thời điểm đó</td>
<td>Cao tại thời điểm kiểm tra</td>
</tr>
<tr>
<td>Exit 137 không chứng minh OOM</td>
<td>Docker inspect state</td>
<td><code>OOMKilled=false</code>, finished timestamps</td>
<td>Runtime metadata</td>
<td>Cao</td>
</tr>
<tr>
<td>Clustering trả 503 do store rỗng sau MinIO artifact load failure</td>
<td><code>techradar-clustering</code> logs + <code>services/ml-clustering/app/store.py</code>, <code>app/main.py</code></td>
<td><code>AppStore</code>, <code>/health</code></td>
<td>Runtime log + source</td>
<td>Cao cho triệu chứng; nguyên nhân MinIO sâu hơn cần live verification</td>
</tr>
<tr>
<td>RAG provider trả 401 expired API key trong run 2026-11-29</td>
<td><code>techradar-rag</code> logs</td>
<td>LLM provider error</td>
<td>Runtime log</td>
<td>Cao cho lần chạy đó; không xác định credential hiện tại</td>
</tr>
<tr>
<td><code>ai_request</code> insert xung đột constraint PostgreSQL</td>
<td><code>V4__integrity_and_indexes.sql</code>, <code>PostgresActivityLogRepository.java</code>, <code>AiProxyRequestHandler.java</code>; <code>techradar-postgres</code> logs</td>
<td><code>chk_activity_type</code>, <code>recordAiRequest</code></td>
<td>Source + runtime log</td>
<td>Cao</td>
</tr>
<tr>
<td>Data Platform từng gặp Neo4j connection refused</td>
<td><code>techradar-data-platform</code> logs ngày 2026-10-06</td>
<td>Article Sync scheduler</td>
<td>Runtime log</td>
<td>Cao cho lần chạy đó, không đại diện lần chạy sau</td>
</tr>
<tr>
<td>Groq key mới được nạp vào RAG mà không đưa giá trị vào tài liệu</td>
<td><code>.env</code> ignored + <code>docker-compose.yml</code> interpolation; container env kiểm tra bằng presence flag</td>
<td><code>GROQ_API_KEY</code></td>
<td>Local runtime configuration</td>
<td>Cao</td>
</tr>
<tr>
<td>Groq chat completion hoạt động sau đổi model</td>
<td>RAG internal route smoke request, 2026-12-03</td>
<td><code>/internal/ai/llm-summary</code></td>
<td>Runtime HTTP 200, non-empty response</td>
<td>Cao cho request đơn lẻ</td>
</tr>
<tr>
<td>RAG và các dependency nền healthy trong lần audit trước rebuild</td>
<td>Docker health + <code>GET /health</code></td>
<td><code>techradar-rag</code>, Postgres, Neo4j, Redis</td>
<td>Runtime check lịch sử</td>
<td>Cao tại thời điểm kiểm tra</td>
</tr>
<tr>
<td>Các service ingestion và Spring chưa được khởi động trong lần audit trước rebuild</td>
<td>Docker Compose status</td>
<td>Spring API, crawler, Data Platform, ML clustering, embedding/Qdrant</td>
<td>Runtime scope lịch sử</td>
<td>Cao tại thời điểm kiểm tra</td>
</tr>
<tr>
<td>Tám application images build thành công ngày 2026-12-03</td>
<td>Docker Compose build output</td>
<td>web, backend, crawler, embedding, qdrant-writer, RAG, clustering, data-platform</td>
<td>Build log</td>
<td>Cao</td>
</tr>
<tr>
<td>Web, Spring API, RAG, clustering, Qdrant, Prometheus, Grafana, Loki phản hồi GET 200 sau rebuild</td>
<td>HTTP GET probes</td>
<td>runtime addendum 13</td>
<td>Runtime HTTP</td>
<td>Cao tại thời điểm kiểm tra</td>
</tr>
<tr>
<td>Clustering phục vụ tag <code>2026-07-25-0841</code> với 170 labels, 131 clustered, 39 noise, 26 clusters</td>
<td><code>techradar-clustering</code> <code>/health</code></td>
<td><code>AppStore</code>, health route</td>
<td>Runtime HTTP + artifact</td>
<td>Cao cho thời điểm kiểm tra</td>
</tr>
<tr>
<td>Startup jobs chạy vì <code>RUN_JOBS_ON_START=true</code></td>
<td>container env presence + data-platform logs</td>
<td><code>main.py</code>, <code>scheduler.jobs</code></td>
<td>Runtime config/log</td>
<td>Cao</td>
</tr>
<tr>
<td>ETL/sync/enrichment khởi động hoàn tất với 392, 815, 4,233 và các aggregate enricher đã ghi nhận</td>
<td><code>techradar-data-platform</code> logs</td>
<td><code>job_gold_pg_etl</code>, <code>job_neo4j_job_sync</code>, <code>job_neo4j_article_sync</code>, <code>job_neo4j_enricher</code></td>
<td>Runtime job logs</td>
<td>Cao cho lượt chạy đó</td>
</tr>
<tr>
<td>Tech dedup thất bại với Groq JSON validation error</td>
<td><code>techradar-data-platform</code> logs</td>
<td><code>job_tech_dedup</code></td>
<td>Runtime error</td>
<td>Cao cho lượt chạy đó</td>
</tr>
<tr>
<td>Clustering retrain dừng ở stage 03 do thiếu <code>FallbackAsyncAdaptedQueuePool</code> trong <code>sqlalchemy.pool</code>; runtime SQLAlchemy 2.1.9</td>
<td><code>techradar-clustering</code> logs, pipeline status, package version</td>
<td><code>pipelines.stage_03_train</code></td>
<td>Runtime exception</td>
<td>Cao cho lượt chạy đó</td>
</tr>
<tr>
<td>Kafka consumer groups đang hoạt động sau profile vector/data-platform startup</td>
<td>Kafka consumer groups list</td>
<td>broker metadata</td>
<td>Runtime read-only query</td>
<td>Cao tại thời điểm kiểm tra</td>
</tr>
<tr>
<td>RAG benchmark/chat inference và test suites chưa chạy trong lượt rebuild</td>
<td>Audit session</td>
<td>no benchmark/test/inference command</td>
<td>Phạm vi thực hiện</td>
<td>Cao</td>
</tr>
<tr>
<td>Snapshot <code>2026-12-03-1135</code> có 167 technology labels: 117 clustered, 50 noise, 12 membership clusters</td>
<td><code>GET /health</code> + MinIO artifacts</td>
<td><code>AppStore</code></td>
<td>Runtime HTTP + artifact</td>
<td>Cao cho counts, không phải chất lượng labels</td>
</tr>
<tr>
<td>UI clusters rỗng do 12 labels là <code>UNLABELED</code>/<code>is_coherent=false</code>, không phải bug filter</td>
<td><code>GET /clusters?is_coherent=true/false</code>, <code>cluster_labels.json</code>, Groq error trong <code>description</code></td>
<td><code>list_clusters</code>, <code>ClusterDashboard</code></td>
<td>Runtime API + artifact + source</td>
<td>Cao</td>
</tr>
<tr>
<td>Root cause là Groq HTTP 404 cho <code>llama-3.3-70b-versatile</code></td>
<td>MinIO <code>cluster_labels.json</code></td>
<td>persisted per-cluster failure reason</td>
<td>Runtime artifact</td>
<td>Cao cho snapshot cụ thể</td>
</tr>
<tr>
<td>Sau relabel-only: 9 coherent LLM labels, 3 Mixed/Noise, 0 UNLABELED; UI hiện 9 thẻ</td>
<td>MinIO labels + Spring API filters + localhost screenshot</td>
<td><code>GET /clusters</code>, <code>/clustering/clusters</code>, UI <code>/clusters</code></td>
<td>Runtime artifact + HTTP + screenshot</td>
<td>Cao cho output; coherence chưa expert-validated</td>
</tr>
<tr>
<td>Model đã đổi sang <code>openai/gpt-oss-120b</code>; availability và JSON mode đã smoke-verified</td>
<td>Groq Models API + one JSON completion; config source</td>
<td><code>params.yaml</code>, <code>LabelingParams</code>, <code>call_gemini</code></td>
<td>Provider API + source</td>
<td>Cao tại thời điểm xác nhận</td>
</tr>
<tr>
<td>Full retrain thử tag <code>2026-12-03-1220</code> chưa được publish sau Docker Desktop backend mất route</td>
<td>Docker Desktop backend logs + pipeline timestamps/latest manifest</td>
<td><code>routes_pipeline._run_pipeline</code></td>
<td>Runtime log</td>
<td>Cao về mất kết nối và trạng thái publish; nguyên nhân sâu hơn chưa xác định</td>
</tr>
</tbody>
</table>
<h2>Quy ước trích dẫn</h2>
<p>Đường dẫn là repo-relative và có thể tìm trực tiếp trong workspace. Khi trích dẫn số thực nghiệm, nêu ngày/run/snapshot, loại metric và hạn chế. Không dùng nội dung README làm bằng chứng duy nhất cho một implementation nếu source tương ứng có sẵn.</p>
</section>

<!--CHAPTER_8-->
<section class="chapter"><div class="chapter-label">Phụ lục runtime: sửa lỗi và retrain</div><h1>14 — Runtime fixes and retraining result</h1>
<p><strong>Date:</strong> 2026-12-03 (Asia/Ho_Chi_Minh)<br>
<strong>Purpose:</strong> Record the fixes and follow-up runtime checks after the failures documented in <a href="13-rebuild-runtime-addendum.md">13-rebuild-runtime-addendum.md</a>. This addendum supersedes its clustering and tech-dedup status; the earlier observations remain part of the audit history.</p>
<h2>Fixes</h2>
<p>The clustering image now constrains SQLAlchemy to <code>&gt;=2.0,&lt;2.1</code> in both full and API requirements. MLflow 2.16.2 imports <code>FallbackAsyncAdaptedQueuePool</code> from <code>sqlalchemy.pool</code>; the symbol is absent from the previously installed SQLAlchemy 2.1.9. The rebuilt image resolved SQLAlchemy 2.0.58, and importing the MLflow pool class succeeded.</p>
<p>Tech dedup now submits unresolved technology names to Groq in batches of 10, waits 7 seconds between batches, and retries rate-limit responses with bounded backoff using the provider’s retry headers when present. The first end-to-end attempt with batches of 20 exposed Groq’s 8,000-token-per-minute limit after batch 6; it stopped before applying LLM-produced decisions. The retry with smaller batches completed all 28 batches. A separate four-name Groq call also returned JSON that both application parsers accepted.</p>
<p>Clustering retrain now writes <code>latest.json</code> to MinIO after all snapshot artifacts have uploaded. Compose defaults <code>MLCLUSTER_SNAPSHOT_TAG</code> to <code>latest</code>, which resolves this manifest to the completed snapshot and lets serving adopt future successful retrains without editing the tag manually.</p>
<h2>Runtime results</h2>
<p>The retrain triggered on 2026-12-03 completed all five DVC stages in 291 seconds under tag <code>2026-12-03-1135</code>. The pipeline published:</p>
<ul>
<li><code>models/2026-12-03-1135/best_labels.parquet</code></li>
<li><code>labels/2026-12-03-1135/cluster_labels.json</code></li>
<li><code>raw/snapshot_2026-12-03-1135/technologies.parquet</code></li>
<li><code>models/2026-12-03-1135/near_clusters.json</code></li>
</ul>
<p>The MinIO latest manifest now resolves to <code>2026-12-03-1135</code>. After rebuilding and recreating clustering, <code>GET /health</code> returned <code>status=ok</code>, <code>data_available=true</code>, source <code>minio</code>, and the new snapshot: 167 labeled technologies, 117 assigned to 12 clusters, and 50 noise points.</p>
<p>The manually triggered tech-dedup job completed successfully for 272 unresolved names: four high-confidence merges and 268 category assignments; no entries were sent to the review queue. The job also applied existing aliases before its LLM phase. The runtime configuration used Groq model <code>openai/gpt-oss-120b</code>; its credential value is not recorded here.</p>
<p><code>RUN_JOBS_ON_START</code> is now <code>false</code> in the local <code>.env</code> and was also passed to the Compose command that recreated data-platform, so ordinary restarts will not repeat the initial sync/ETL/retrain jobs. Scheduled and manual job triggers remain available. Data-platform and clustering are running; clustering is healthy.</p>
<h2>Verification limits and data effects</h2>
<p>The clustering pipeline wrote its local DVC/MLflow artifacts, wrote back its configured clustering relationships, uploaded the four snapshot files, and advanced the MinIO latest manifest. Tech dedup changed Neo4j by merging four high-confidence duplicate nodes and changed PostgreSQL category/alias records. These are intentional effects of rerunning the previously failed jobs.</p>
<p>No test suite was run. Runtime verification consisted of dependency import, one small Groq JSON call, the complete scheduled dedup code path, retrain status and logs, MinIO publication, and the clustering health endpoint. The successful run establishes that these jobs completed with the observed runtime data and configuration; it does not establish general clustering quality or dedup accuracy.</p>
<h2>Follow-up correction — cluster labels</h2>
<p>A later UI/API audit found that the retrain’s membership artifacts were published, but Stage 04 had not produced usable labels: all 12 entries were <code>UNLABELED</code> because clustering still configured the unavailable Groq model <code>llama-3.3-70b-versatile</code>. The health response counted membership clusters, not label success, so <code>n_clusters=12</code> alone did not establish that the UI could display them. The model was corrected to <code>openai/gpt-oss-120b</code>; the existing served snapshot was relabeled without changing assignments. Current serving data has 9 LLM-labeled coherent clusters, 3 Mixed/Noise clusters and no <code>UNLABELED</code> labels. See <a href="16-clustering-label-failure-and-fix.md">16-clustering-label-failure-and-fix.md</a> for evidence and limits.</p>
</section>

<!--CHAPTER_9-->
<section class="chapter"><div class="chapter-label">Demo localhost và bằng chứng trực quan</div><h1>15 — Demo localhost và bằng chứng trực quan</h1>
<h2>15.1 Phạm vi ghi nhận</h2>
<p>Các ảnh trong mục này được chụp ngày <strong>03-12-2026</strong> từ web app đang chạy tại <code>localhost:5173</code>, sau khi đăng nhập bằng tài khoản phát triển do chủ dự án cung cấp. Ảnh chứng minh giao diện và dữ liệu được hiển thị ở lần quan sát; chúng không thay cho benchmark hoặc xác minh mọi bản ghi phía dưới.</p>
<p>Các truy vấn chat được gửi qua giao diện ứng dụng. Vì chat tạo lịch sử hội thoại, thao tác này có ghi một số bản ghi hội thoại vào PostgreSQL. Không có mật khẩu, token, API key, email cá nhân hoặc thông tin hồ sơ người dùng nào được đưa vào ảnh hay báo cáo.</p>
<h2>15.2 Bằng chứng giao diện</h2>
<h3>Dashboard công nghệ</h3>
<p><img src="assets/runtime-dashboard.png" alt="Dashboard TechRadar VN chụp từ localhost"></p>
<p><strong>Hình 15.1.</strong> Dashboard công nghệ. Giao diện tại thời điểm chụp hiển thị các thẻ công nghệ theo số lượng job và biểu đồ chuỗi thời gian. Các giá trị này là số liệu hiển thị của ứng dụng ở lần chụp, không được diễn giải thành tốc độ tăng trưởng nếu không kiểm tra định nghĩa chỉ số, khoảng thời gian, nguồn và truy vấn phía server.</p>
<h3>Knowledge Graph Explorer</h3>
<p><img src="assets/runtime-graph-explorer.png" alt="Graph Explorer TechRadar VN chụp từ localhost"></p>
<p><strong>Hình 15.2.</strong> Graph Explorer hiển thị 151 node trong trạng thái lọc mặc định. Hình chụp chứng minh component có thể truy vấn và dựng đồ thị ở giao diện; cách bố trí dạng radial không biểu diễn vị trí địa lý, độ lớn ảnh hưởng nhân quả hoặc chất lượng liên kết.</p>
<h3>Trang phân cụm công nghệ</h3>
<p><img src="assets/runtime-clustering.png" alt="Trang phân cụm công nghệ localhost"></p>
<p><strong>Hình 15.3.</strong> Sau khi sửa nhãn snapshot đang phục vụ, giao diện hiển thị chín thẻ được LLM đánh giá <code>is_coherent=true</code>. Ba cụm được gắn Mixed/Noise và chỉ hiện khi bật bộ lọc “Hiện cả cụm chưa mạch lạc”. Đây là đầu ra gán nhãn tự động, chưa được chuyên gia miền kiểm chứng.</p>
<p>Ảnh trước khi sửa được lưu riêng tại <code>assets/runtime-clustering-before-fix.png</code>; khi đó giao diện báo “Không tìm thấy cụm nào phù hợp.”</p>
<h3>Nguyên nhân và sửa lỗi gán nhãn cụm</h3>
<p>Artifact snapshot <code>2026-12-03-1135</code> có 12 membership clusters nhưng toàn bộ <code>cluster_labels.json</code> là <code>UNLABELED</code>, <code>confidence=0</code>, <code>is_coherent=false</code>. Trường <code>description</code> của từng cụm chứa lỗi Groq HTTP 404: model <code>llama-3.3-70b-versatile</code> không tồn tại hoặc không được cấp quyền. UI gọi <code>/clustering/clusters?is_coherent=true</code> theo mặc định; vì vậy giao diện rỗng là hệ quả đúng của metadata lỗi.</p>
<p>Sửa cấu hình model mặc định và <code>params.yaml</code> sang <code>openai/gpt-oss-120b</code>; xác nhận model đang active qua Groq Models API và một request JSON có <code>response_format=json_object</code>. Sau đó chạy riêng bước relabel trên 12 cụm của snapshot đang phục vụ, dùng danh sách thành viên mẫu đã lưu trong artifact; không chạy lại snapshot extraction/feature generation/clustering. Artifact <code>labels/2026-12-03-1135/cluster_labels.json</code> được cập nhật trong MinIO và cache phục vụ, rồi clustering service được nạp lại.</p>
<p>Kết quả xác minh sau sửa: 9/12 cluster được LLM đánh giá mạch lạc, 3/12 được giữ Mixed/Noise, không còn <code>UNLABELED</code>. Spring API trả 9 kết quả với <code>is_coherent=true</code>, 3 với <code>false</code>, và 12 khi không lọc; UI hiển thị chín thẻ. Không có sửa đổi membership/cluster assignments trong lần relabel.</p>
<p>Một lần full retrain thử tiếp sau cập nhật model dừng khi Docker Desktop Linux backend mất kết nối mạng nội bộ (<code>192.168.65.7:2376: no route to host</code>) lúc pipeline còn ở feature stage. Backend được khởi động lại; snapshot <code>latest</code> vẫn là <code>2026-12-03-1135</code>. Lần khắc phục cuối dùng relabel-only để tránh lặp lại các bước nặng và giới hạn phạm vi ghi dữ liệu. Artifact thử nghiệm snapshot <code>2026-12-03-1220</code> chưa được publish.</p>
<h3>Chat với câu hỏi so sánh React và Vue</h3>
<p><img src="assets/runtime-chat-hybrid-rag.png" alt="Phiên chat Hybrid Graph RAG với câu hỏi React và Vue"></p>
<p><strong>Hình 15.4.</strong> Phiên chat thực tế qua giao diện. Người dùng hỏi so sánh React và Vue dựa trên nguồn bài viết và quan hệ công nghệ. Hệ thống trả ba nguồn, nêu React xuất hiện trong ba bài và Vue trong một bài, đồng thời cảnh báo không có dữ liệu so sánh hiệu năng, cộng đồng hoặc lương.</p>
<p>Đáp án cũng suy diễn rằng liên kết Vue–Spring Boot là một lựa chọn tốt cho người có kỹ năng Java. Câu này không được hỗ trợ trực tiếp bởi bằng chứng truy xuất trong ảnh. Vì vậy, ví dụ được dùng để minh họa cả khả năng nêu nguồn/giới hạn lẫn rủi ro suy luận vượt quá evidence; không được xem nguyên văn câu trả lời là kết luận nghiên cứu.</p>
<h2>15.3 Hai truy vấn runtime và cách diễn giải</h2>
<table>
<thead>
<tr>
<th>Truy vấn</th>
<th>Strategy metadata</th>
<th>Evidence nhận được</th>
<th>Diễn giải thận trọng</th>
</tr>
</thead>
<tbody>
<tr>
<td>So sánh React và Vue theo bài viết và quan hệ công nghệ</td>
<td><code>use_graph=true</code>, expansion depth 2, SQL analytics bật</td>
<td>HTTP 200; 3 bài viết được trả về; câu trả lời hiển thị 3 nguồn</td>
<td>Có thể trình diễn phối hợp truy xuất và tạo câu trả lời. Một số quan hệ graph không liên quan chặt và một khuyến nghị nghề nghiệp vượt quá dữ liệu; cần đánh giá claim-level.</td>
</tr>
<tr>
<td>Nhu cầu tuyển dụng Python thay đổi thế nào trong sáu tháng gần đây?</td>
<td><code>use_graph=true</code>, expansion depth 1, SQL analytics bật</td>
<td>HTTP 200; <code>analytics_count=0</code>; 3 bài viết nguồn nhưng không có chuỗi số liệu tuyển dụng theo tháng</td>
<td>Mô hình đã nói rõ không thể xác định xu hướng tăng/giảm do thiếu số liệu so sánh. Đây là ví dụ hữu ích về abstention tương đối phù hợp, nhưng chưa có tiêu chuẩn chấm độc lập để tuyên bố độ tin cậy tổng quát.</td>
</tr>
</tbody>
</table>
<p>Một nguồn trong truy vấn Python có ngày <strong>2026-06-29</strong>, nhưng chỉ một bài viết không tạo thành chuỗi tuyển dụng sáu tháng. Các nguồn bổ sung có ngày 2025, nên không hỗ trợ suy luận về khoảng thời gian được hỏi. Bài học thực nghiệm là recency và loại dữ liệu phải được kiểm tra riêng; bài viết xu hướng công nghệ không đồng nghĩa với số liệu job posting.</p>
<h2>15.4 Phân biệt các loại bằng chứng</h2>
<ol>
<li><strong>Ảnh giao diện:</strong> chứng minh trạng thái giao diện được render và nội dung hiển thị tại thời điểm chụp.</li>
<li><strong>HTTP response:</strong> chứng minh một request cụ thể nhận response thành công và metadata tương ứng.</li>
<li><strong>Strategy metadata:</strong> chứng minh code đã chọn hoặc khai báo nhánh retrieval cho request đó; không tự chứng minh mỗi nhánh đã trả evidence có ích.</li>
<li><strong>Artifact benchmark:</strong> ghi lại kết quả một bộ đánh giá có điều kiện và phiên bản nhất định; không thay thế đánh giá lặp lại trên tập test độc lập.</li>
<li><strong>Source/config:</strong> mô tả hành vi được lập trình; không khẳng định hành vi đó luôn xảy ra trong mọi runtime.</li>
</ol>
<h2>15.5 Danh mục ảnh dùng cho báo cáo và slide</h2>
<ul>
<li><code>assets/runtime-dashboard.png</code> — dashboard tổng quan.</li>
<li><code>assets/runtime-graph-explorer.png</code> — đồ thị tri thức tương tác.</li>
<li><code>assets/runtime-clustering-before-fix.png</code> — bằng chứng trạng thái UI trước sửa.</li>
<li><code>assets/runtime-clustering.png</code> — trang phân cụm sau khi nạp nhãn mới.</li>
<li><code>assets/runtime-chat-hybrid-rag.png</code> — chat evidence qua UI.</li>
<li><code>assets/ablation-metrics.svg</code> — biểu đồ metric local proxy từ artifact ngày 24-07-2026.</li>
<li><code>assets/clustering-runtime.svg</code> — phân bố 167 nhãn snapshot ngày 03-12-2026.</li>
</ul>
<p>Biểu đồ SVG là hình dựng từ số liệu trong artifact/runtime được mô tả, không phải ảnh chụp màn hình sản phẩm. Các chú thích nguồn và thời điểm phải được giữ lại khi dùng trong slide.</p>
</section>

<!--CHAPTER_10-->
<section class="chapter"><div class="chapter-label">Phụ lục sự cố clustering: nguyên nhân gốc và sửa lỗi</div><h1>16 — Phân tích nguyên nhân gốc và sửa lỗi gán nhãn clustering</h1>
<h2>Triệu chứng</h2>
<p>Runtime health của clustering báo snapshot <code>2026-12-03-1135</code>, 167 technology có nhãn, 117 công nghệ nằm trong 12 clusters và 50 noise. Tuy vậy, <code>/clusters?is_coherent=true</code> trả mảng rỗng; UI mặc định gọi đúng bộ lọc này và hiển thị “Không tìm thấy cụm nào phù hợp”.</p>
<h2>Truy nguyên qua các lớp</h2>
<ol>
<li><strong>UI:</strong> <code>ClusterDashboard</code> gọi <code>getClusters(true)</code> khi “Hiện cả cụm chưa mạch lạc” đang tắt.</li>
<li><strong>Spring API:</strong> truyền nguyên query parameter <code>is_coherent=true</code> tới Python clustering service. Kết quả rỗng không do mapping list hoặc React rendering.</li>
<li><strong>Python API:</strong> lọc nhãn dựa trên <code>info[&quot;is_coherent&quot;]</code>; <code>GET /clusters?is_coherent=false</code> trả 12 records, trong khi <code>true</code> trả 0.</li>
<li><strong>Artifact MinIO:</strong> cả 12 records có <code>label=UNLABELED</code>, <code>confidence=0</code>, <code>is_coherent=false</code>; <code>description</code> lưu provider error cụ thể.</li>
<li><strong>Provider:</strong> lỗi là HTTP 404 <code>model_not_found</code> cho <code>llama-3.3-70b-versatile</code>. Đây là cấu hình model đã không còn sử dụng được với key/provider tại runtime; không phải lỗi thuật toán clustering, bộ lọc UI hay dữ liệu quan hệ.</li>
</ol>
<h2>Sửa lỗi</h2>
<ul>
<li>Cập nhật <code>labeling.groq_model</code> trong <code>services/ml-clustering/params.yaml</code> và default Pydantic tại <code>conf/config.py</code> thành <code>openai/gpt-oss-120b</code>.</li>
<li>Xác nhận Groq Models API đánh dấu model active và một completion với <code>response_format=json_object</code> trả JSON hợp lệ.</li>
<li>Siết validator để bắt buộc <code>is_coherent</code> là JSON boolean và yêu cầu <code>coherence_reason</code>; trước đây trường coherence thiếu có thể bị mặc định thành <code>true</code>, còn chuỗi <code>&quot;false&quot;</code> cũng bị Python ép thành <code>true</code>.</li>
<li>Thêm <code>scripts/relabel_served_snapshot.py</code> để chạy lại labeling cho artifact membership đang phục vụ. Script từ chối chạy nếu tag thay đổi, không có members hoặc model output thiếu kiểu/nhãn bắt buộc; chỉ publish khi đủ toàn bộ 12 nhãn.</li>
<li>Publish JSON labels mới lên MinIO và ghi cùng nội dung vào persistent cache của AppStore. Sau đó recreate clustering để nạp artifact; kiểm tra Spring API và UI.</li>
</ul>
<p>Đây là relabel-only trên snapshot membership hiện có. Không thay đổi <code>best_labels.parquet</code>, cluster membership, noise assignment hoặc Neo4j <code>BELONGS_TO</code>.</p>
<h2>Kết quả sau sửa</h2>
<table>
<thead>
<tr>
<th>Kiểm tra</th>
<th style="text-align:right">Kết quả</th>
</tr>
</thead>
<tbody>
<tr>
<td>Snapshot đang phục vụ</td>
<td style="text-align:right"><code>2026-12-03-1135</code></td>
</tr>
<tr>
<td>Công nghệ trong snapshot</td>
<td style="text-align:right">167</td>
</tr>
<tr>
<td>Thuộc cụm / noise</td>
<td style="text-align:right">117 / 50</td>
</tr>
<tr>
<td>Tổng cụm có nhãn</td>
<td style="text-align:right">12</td>
</tr>
<tr>
<td><code>is_coherent=true</code> từ labeling LLM</td>
<td style="text-align:right">9</td>
</tr>
<tr>
<td>Mixed/Noise (<code>is_coherent=false</code>)</td>
<td style="text-align:right">3</td>
</tr>
<tr>
<td><code>UNLABELED</code></td>
<td style="text-align:right">0</td>
</tr>
<tr>
<td>Spring API <code>is_coherent=true</code></td>
<td style="text-align:right">9 records</td>
</tr>
<tr>
<td>Spring API <code>is_coherent=false</code></td>
<td style="text-align:right">3 records</td>
</tr>
<tr>
<td>Spring API không lọc</td>
<td style="text-align:right">12 records</td>
</tr>
<tr>
<td>UI mặc định</td>
<td style="text-align:right">Hiển thị 9 thẻ</td>
</tr>
</tbody>
</table>
<p><code>is_coherent</code> ở đây là phân loại do LLM tạo dựa trên các tên công nghệ mẫu của cluster. Không có chuyên gia miền chấm độc lập; không được diễn giải 9 là số cụm đã chứng minh coherence khoa học. Các cluster còn lại hiện được gắn nhãn Mixed/Noise và được giữ lại trong bộ lọc “Hiện cả cụm chưa mạch lạc”.</p>
<h2>Pipeline retrain bị gián đoạn</h2>
<p>Sau khi cập nhật model, một full retrain thử được trigger với tag tạm <code>2026-12-03-1220</code>. Pipeline bắt đầu stage extraction rồi feature generation, nhưng Docker Desktop backend mất kết nối tới Linux engine (<code>192.168.65.7:2376: no route to host</code>); health/API và Docker API cùng timeout. WSL distribution được khởi động lại và các container lên lại, nhưng background retrain đã bị kết thúc trước labeling/publish. Snapshot latest vẫn là <code>2026-12-03-1135</code>; tag thử chưa được publish.</p>
<p>Để giảm phạm vi tính toán sau khi xác định root cause, phương án cuối chạy riêng labeling trên snapshot đang phục vụ. Không kết luận từ full retrain thử rằng stage labeling hoặc model đã hoàn tất; bằng chứng fix là artifact relabel, API response và screenshot UI sau khi nạp lại.</p>
<h2>Phòng ngừa tái diễn</h2>
<ul>
<li>Giữ <code>groq_model</code> tường minh trong DVC params để artifact run ghi lại provider/model.</li>
<li>Trước retrain, kiểm tra model availability và JSON output với schema đủ trường.</li>
<li>Phân biệt lỗi labeling với chất lượng membership: API health cần báo cả <code>n_labeled</code>, <code>n_unlabeled</code>, <code>n_coherent</code> và <code>label_model</code>.</li>
<li>Cho phép serving giữ snapshot hiện tại khi relabel thất bại; không publish nhãn <code>UNLABELED</code> như thể pipeline nhãn thành công.</li>
<li>Cân nhắc retry có điều kiện: retry lỗi transient/429/5xx; fail nhanh lỗi cấu hình 4xx cố định như 404.</li>
</ul>
</section>

<!--CHAPTER_11-->
<section class="chapter"><div class="chapter-label">Tài liệu nền tảng AI</div><h1>AI Platform — TechRadar VN</h1>
<p>Tài liệu kỹ thuật đầy đủ cho các AI services trong hệ thống TechRadar VN.</p>
<hr>
<h2>📚 Mục lục</h2>
<ol>
<li><a href="#1-t%E1%BB%95ng-quan">Tổng quan</a></li>
<li><a href="#2-ai-rag-core-service">ai-rag-core Service</a></li>
<li><a href="#3-ml-clustering-service">ml-clustering Service</a></li>
<li><a href="#4-supporting-services">Supporting Services</a></li>
<li><a href="#5-t%C3%ADch-h%E1%BB%A3p-v%E1%BB%9Bi-spring-boot">Tích hợp với Spring Boot</a></li>
<li><a href="#6-deployment">Deployment</a></li>
<li><a href="#7-monitoring--debugging">Monitoring &amp; Debugging</a></li>
</ol>
<hr>
<h2>1. Tổng quan</h2>
<p>AI Platform bao gồm 2 Python services chính và các supporting services:</p>
<h3>Services chính</h3>
<table>
<thead>
<tr>
<th>Service</th>
<th>Port</th>
<th>Mô tải</th>
</tr>
</thead>
<tbody>
<tr>
<td><strong>ai-rag-core</strong></td>
<td>8000</td>
<td>Graph RAG chatbot, recommendation, forecast, career assistant, mock interview</td>
</tr>
<tr>
<td><strong>ml-clustering</strong></td>
<td>8001</td>
<td>HDBSCAN clustering pipeline + serving</td>
</tr>
</tbody>
</table>
<h3>Supporting services</h3>
<table>
<thead>
<tr>
<th>Service</th>
<th>Mô tả</th>
</tr>
</thead>
<tbody>
<tr>
<td><strong>crawler</strong></td>
<td>Web crawlers cho 9 nguồn dữ liệu</td>
</tr>
<tr>
<td><strong>embedding-service</strong></td>
<td>Kafka consumer (<code>extracted_articles</code>/<code>extracted_jobs</code>) → sinh embedding → publish <code>article_vectors</code>/<code>job_vectors</code> (Kafka), profile <code>vector</code></td>
</tr>
<tr>
<td><strong>qdrant-writer</strong></td>
<td>Kafka consumer → ghi embedding vào Qdrant (optional)</td>
</tr>
</tbody>
</table>
<h3>Phân tách trách nhiệm</h3>
<table>
<thead>
<tr>
<th>Chức năng</th>
<th>Spring Boot</th>
<th>Python</th>
</tr>
</thead>
<tbody>
<tr>
<td>Authentication &amp; Authorization</td>
<td>✅ JWT, SecurityConfig</td>
<td>❌</td>
</tr>
<tr>
<td>Schema PostgreSQL</td>
<td>✅ Flyway migrations</td>
<td>❌ (chỉ đọc)</td>
</tr>
<tr>
<td>Business logic CRUD</td>
<td>✅</td>
<td>❌</td>
</tr>
<tr>
<td>RAG + LLM</td>
<td>❌</td>
<td>✅ ai-rag-core</td>
</tr>
<tr>
<td>ML clustering</td>
<td>❌</td>
<td>✅ ml-clustering</td>
</tr>
<tr>
<td>Data ingestion</td>
<td>❌</td>
<td>✅ crawler, embedding-service</td>
</tr>
</tbody>
</table>
<h3>Bảo mật nội bộ</h3>
<p>Spring Boot gắn header <code>X-Internal-Auth: &lt;INTERNAL_API_TOKEN&gt;</code> vào tất cả request đến Python. Python kiểm tra header này — nếu token được cấu hình, request không có header hợp lệ bị từ chối 401.</p>
<hr>
<h2>2. ai-rag-core Service</h2>
<p><strong>ai-rag-core</strong> là FastAPI service (port 8000) cung cấp các AI capabilities: Graph RAG chatbot, recommendation, forecast, career assistant, summarization, report generation, AI agent, và AI mock interview (mới).</p>
<h3>2.1 Architecture</h3>
<pre><code>ai-rag-core/
├── app/
│   ├── api/              # API routes &amp; schemas
│   ├── core/             # RAG pipeline components
│   ├── services/         # Business logic services
│   ├── agent/            # LangChain agent
│   ├── memory/           # Conversation &amp; user memory
│   ├── evaluation/       # RAGAS evaluation
│   ├── monitoring/       # Prometheus metrics
│   ├── db/               # Database clients (Neo4j, PostgreSQL)
│   └── prompts/          # Prompt templates
├── scripts/              # Utility scripts
└── tests/
</code></pre>
<h3>2.2 API Endpoints</h3>
<table>
<thead>
<tr>
<th>Method</th>
<th>Path</th>
<th>Auth</th>
<th>Mô tả</th>
</tr>
</thead>
<tbody>
<tr>
<td>GET</td>
<td><code>/health</code></td>
<td>Public</td>
<td>Health check</td>
</tr>
<tr>
<td>GET</td>
<td><code>/metrics</code></td>
<td>Public</td>
<td>Prometheus metrics</td>
</tr>
<tr>
<td>POST</td>
<td><code>/chat</code></td>
<td>X-Internal-Auth</td>
<td>Chat RAG (non-streaming)</td>
</tr>
<tr>
<td>POST</td>
<td><code>/chat/stream</code></td>
<td>X-Internal-Auth</td>
<td>Chat RAG (SSE streaming)</td>
</tr>
<tr>
<td>GET</td>
<td><code>/chat/session/{id}/messages</code></td>
<td>X-Internal-Auth</td>
<td>Lịch sử hội thoại</td>
</tr>
<tr>
<td>POST</td>
<td><code>/embed/trigger</code></td>
<td>X-Embed-Secret</td>
<td>Trigger embedding bài báo mới</td>
</tr>
<tr>
<td>GET</td>
<td><code>/embed/status</code></td>
<td>X-Internal-Auth</td>
<td>Trạng thái embedding job</td>
</tr>
<tr>
<td>POST</td>
<td><code>/recommend</code></td>
<td>X-Internal-Auth</td>
<td>Gợi ý công nghệ</td>
</tr>
<tr>
<td>POST</td>
<td><code>/forecast</code></td>
<td>X-Internal-Auth</td>
<td>Dự báo xu hướng</td>
</tr>
<tr>
<td>POST</td>
<td><code>/career</code></td>
<td>X-Internal-Auth</td>
<td>Tư vấn career path</td>
</tr>
<tr>
<td>POST</td>
<td><code>/summarize</code></td>
<td>X-Internal-Auth</td>
<td>Tóm tắt xu hướng công nghệ</td>
</tr>
<tr>
<td>POST</td>
<td><code>/report</code></td>
<td>X-Internal-Auth</td>
<td>Báo cáo xu hướng theo kỳ</td>
</tr>
<tr>
<td>POST</td>
<td><code>/agent</code></td>
<td>X-Internal-Auth</td>
<td>AI Agent (multi-tool)</td>
</tr>
<tr>
<td>POST</td>
<td><code>/interview</code></td>
<td>X-Internal-Auth</td>
<td>AI mock interview, stateless (xem §2.4)</td>
</tr>
<tr>
<td>POST</td>
<td><code>/company-insight</code></td>
<td>X-Internal-Auth</td>
<td>Tóm tắt AI về hồ sơ tuyển dụng/tech stack công ty (<code>routes_company_insight.py</code>)</td>
</tr>
<tr>
<td>POST</td>
<td><code>/internal/ai/llm-summary</code></td>
<td>X-Internal-Auth</td>
<td>Tóm tắt bằng LLM cho tính năng Compare (<code>routes_internal.py</code>)</td>
</tr>
<tr>
<td>POST</td>
<td><code>/internal/ai/moderation-suggestion</code></td>
<td>X-Internal-Auth</td>
<td>Gợi ý kiểm duyệt nội dung report cho admin (<code>routes_internal.py</code>)</td>
</tr>
</tbody>
</table>
<h3>2.3 RAG Pipeline (Adaptive Hybrid Graph RAG)</h3>
<p>Pipeline <strong>thích ứng (adaptive)</strong>: một Strategy Selector dựa trên luật (rule-based, xem dưới)
quyết định nhánh nào thực sự cần chạy cho từng câu hỏi, thay vì luôn chạy cố định tất cả các
nguồn. <code>vector_search</code> luôn chạy (baseline, không bao giờ bị tắt); <code>graph_search</code>, mở rộng đồ thị
đa bước (graph expansion), và <code>sql_analytics_search</code> chỉ chạy khi Strategy Selector bật cờ tương
ứng. Có thể tắt toàn bộ phần adaptive để quay về hành vi cũ (luôn chạy tất cả) qua
<code>strategy_selector_enabled=False</code> — dùng cho A/B ablation, xem §2.6.</p>
<h4>Luồng xử lý</h4>
<pre><code>query + user_id + session_id
        │
        ├── [0] Load conversation history (PostgreSQL, sliding window 10 turns)
        │
        ├── [1] extract_query_entities(query)  — hoist 1 lần, dùng chung cho mọi nhánh dưới
        │         NER: dictionary lookup → regex pattern → NLPHust NER
        │         Alias normalization: k8s → Kubernetes, nodejs → Node.js
        │
        ├── [2] select_strategy(query, extracted)  — Strategy Selector (rule-based, capability-based)
        │         3 quyết định ĐỘC LẬP, không loại trừ nhau:
        │           use_graph              — có thực thể (tech/company/job title/location) không
        │           graph_expansion_depth  — 0/1/2, tuỳ tín hiệu so sánh/đa bước (MULTIHOP_INTENT_PATTERNS)
        │           use_sql_analytics      — có tech entity VÀ tín hiệu phân tích/xu hướng (ANALYTICS_INTENT_PATTERNS)
        │         Một câu hỏi có thể bật ĐỒNG THỜI nhiều nhánh (vd &quot;Xu hướng lương Java&quot; bật cả
        │         use_graph lẫn use_sql_analytics) — không phân loại vào 1 type cố định.
        │
        ├── [3] Parallel asyncio.gather() theo tasks dict (chỉ chứa nhánh thực sự cần chạy)
        │     ├── vector_search(query, top_k=5)          — luôn chạy
        │     │     embed query → Neo4j vector index → top-20 Article
        │     ├── graph_search(query, extracted)          — nếu use_graph
        │     │     Cypher (graph_queries.py) → Job + Company + Technology, 1-hop
        │     ├── expand_subgraph(tech_names, company_names, depth)  — nếu graph_expansion_depth &gt; 0
        │     │     subgraph_expand_query() — 1-2 hop, ORDER BY pagerank_score (đọc GDS score có
        │     │     sẵn từ apps/backend, xem docs/DATABASE.md §4.1) → triple phẳng kèm hop-distance
        │     ├── sql_analytics_search(tech_names, months=6)  — nếu use_sql_analytics
        │     │     PostgreSQL tech_analytics (Gold ETL)
        │     └── get_user_context(user_id)               — nếu có user_id
        │           PostgreSQL user_profile.preferences_json
        │
        ├── [4] rerank_context(query, articles, jobs, companies, sql_rows)  — unified rerank
        │         Rerank RIÊNG từng loại nguồn (không gộp 1 batch — điểm cross-encoder không hiệu
        │         chỉnh được giữa các miền văn bản khác nhau), cùng BGE reranker (ONNX, CPU),
        │         ngưỡng 0.40. Triple từ graph expansion KHÔNG qua rerank (đã anchor theo entity,
        │         đã cap/dedup bằng Cypher).
        │
        ├── [5] Fallback nếu không tìm thấy gì
        │         trả về &quot;Không tìm thấy thông tin...&quot;
        │
        ├── [6] Build prompt
        │         system_prompt + history + rag_template, gồm 4 khối context (article/job/company+
        │         analytics/subgraph — khối subgraph nhóm triple theo hop, không phải danh sách phẳng)
        │
        ├── [7] LLM generate (OpenAI gpt-4o-mini, Gemini, hoặc Groq)
        │         retry tối đa 3 lần khi 429/503
        │
        └── [8] Evaluation (fire-and-forget) — xem §2.6
</code></pre>
<p>Response trả thêm 2 field so với trước: <code>subgraph</code> (JSON-LD tối giản của các triple mở rộng,
<code>null</code> nếu không expansion) và <code>strategy</code> (<code>{use_graph, graph_expansion_depth, use_sql_analytics, matched_signals}</code> — giải thích được Strategy Selector đã quyết định gì cho
câu hỏi này, phục vụ explainability/debug).</p>
<p><code>pipeline.py</code> (non-streaming) và <code>pipeline_stream.py</code> (SSE streaming) triển khai <strong>song song, cố
ý trùng lặp logic</strong> (không share qua module chung) để tương thích cách test hiện tại monkeypatch
từng module riêng — mọi thay đổi ở 1 file phải tự tay áp dụng sang file kia, không có cơ chế
chống trôi (drift).</p>
<h4>Chi tiết từng bước</h4>
<p><strong>Vector Search</strong>: Embed câu hỏi với prefix &quot;query: &quot; → tìm trong Neo4j vector index (768d cosine)</p>
<p><strong>Graph Traversal</strong>: NER pipeline trích xuất entity (dictionary lookup → regex pattern → NLPHust NER). Alias normalization tự động: <code>k8s → Kubernetes</code>, <code>nodejs → Node.js</code></p>
<p><strong>Graph Expansion</strong>: mở rộng 1-2 hop từ thực thể đã trích xuất (không phải node cụ thể matched bởi
graph search — seed độc lập để giữ song song hoá), depth do Strategy Selector quyết định, clamp
theo <code>graph_max_hops</code>. Tận dụng <code>pagerank_score</code> đã tính sẵn bởi backend Java (GDS) để ưu tiên
công nghệ trung tâm khi kết quả bị cắt bởi <code>graph_expansion_limit</code>.</p>
<p><strong>SQL Analytics</strong>: Đọc từ <code>tech_analytics</code> table (Gold ETL rebuild mỗi đêm)</p>
<p><strong>Rerank</strong>: BGE reranker chấm điểm cross-encoder, ngưỡng 0.40, chạy riêng theo từng loại nguồn (unified rerank)</p>
<p><strong>Build Prompt</strong>: System prompt + conversation history + RAG context (article + job/company + analytics + subgraph, nhóm theo hop + user context)</p>
<h3>2.4 Services</h3>
<h4>Recommendation Service</h4>
<p>Gợi ý công nghệ dựa trên graph traversal và analytics:</p>
<pre><code class="language-json">POST /recommend
{
  &quot;user_id&quot;: &quot;uuid | null&quot;,
  &quot;current_techs&quot;: [&quot;React&quot;, &quot;TypeScript&quot;],
  &quot;limit&quot;: 10
}
</code></pre>
<p><strong>Algorithm</strong>:</p>
<ol>
<li>Neo4j graph traversal tìm tech liên quan</li>
<li>SQL analytics lấy growth rate</li>
<li>Weighted score: 0.6 × co-occurrence + 0.4 × growth</li>
<li>LLM explain recommendation</li>
</ol>
<h4>Forecast Service</h4>
<p>Dự báo xu hướng công nghệ với statistical signals:</p>
<pre><code class="language-json">POST /forecast
{
  &quot;technology&quot;: &quot;React&quot;,
  &quot;horizon_months&quot;: 6
}
</code></pre>
<p><strong>Signals</strong>:</p>
<ul>
<li>Linear slope (numpy.polyfit)</li>
<li>Momentum MoM (3 tháng gần nhất)</li>
<li>Sentiment (Neo4j article sentiment)</li>
<li>Job demand change</li>
<li>Volatility</li>
</ul>
<h4>Career Assistant</h4>
<p>Tư vấn career path với skill gap analysis:</p>
<pre><code class="language-json">POST /career
{
  &quot;user_id&quot;: &quot;uuid | null&quot;,
  &quot;target_role&quot;: &quot;Senior Backend Developer&quot;,
  &quot;current_skills&quot;: [&quot;Python&quot;, &quot;FastAPI&quot;]
}
</code></pre>
<p><strong>Logic</strong>:</p>
<ol>
<li>Neo4j tìm skills yêu cầu cho target role</li>
<li>Tính skill gap: required - current</li>
<li>SQL analytics lấy job demand</li>
<li>LLM sinh roadmap markdown</li>
</ol>
<h4>Summarization Service</h4>
<p>Tóm tắt tin tức công nghệ theo kỳ:</p>
<pre><code class="language-json">POST /summarize
{
  &quot;tech_name&quot;: &quot;Kubernetes&quot;,
  &quot;period&quot;: &quot;2024-Q4&quot;,
  &quot;format&quot;: &quot;bullet&quot;
}
</code></pre>
<p><strong>Period formats</strong>: <code>&quot;2024-Q4&quot;</code>, <code>&quot;2024-12&quot;</code>, <code>&quot;2024&quot;</code>, <code>null</code> (3 tháng gần nhất)</p>
<h4>Report Generator</h4>
<p>Báo cáo xu hướng công nghệ theo kỳ:</p>
<pre><code class="language-json">POST /report
{
  &quot;period&quot;: &quot;2024-Q4&quot;,
  &quot;top_n&quot;: 10,
  &quot;format&quot;: &quot;markdown&quot;
}
</code></pre>
<p><strong>Data sources</strong>: PostgreSQL (top-growing tech) + Neo4j (top-mentioned tech)</p>
<h4>AI Agent (LangChain)</h4>
<p>Multi-tool agent với 4 tools:</p>
<table>
<thead>
<tr>
<th>Tool</th>
<th>Mô tả</th>
</tr>
</thead>
<tbody>
<tr>
<td><code>search_knowledge</code></td>
<td>RAG search (article + job + analytics)</td>
</tr>
<tr>
<td><code>recommend_technologies</code></td>
<td>Gợi ý tech liên quan</td>
</tr>
<tr>
<td><code>forecast_technology</code></td>
<td>Dự báo xu hướng</td>
</tr>
<tr>
<td><code>summarize_technology</code></td>
<td>Tóm tắt tin tức</td>
</tr>
</tbody>
</table>
<h4>AI Interview (NEW)</h4>
<p>Phỏng vấn thử với AI — <strong>stateless</strong>: không lưu session phía server (khác <code>/chat</code>, giống
<code>/career</code>/<code>/recommend</code>). Trạng thái được suy ra hoàn toàn từ độ dài <code>history</code> do client gửi mỗi
lượt (<code>app/services/interview_service.py</code>):</p>
<pre><code>POST /interview
{
  &quot;target_role&quot;: &quot;Senior Backend Developer&quot;,
  &quot;target_company&quot;: &quot;Tiki&quot;,          // optional
  &quot;history&quot;: []                       // [] = bắt đầu buổi mới
}
</code></pre>
<ul>
<li><strong><code>len(history) == 0</code></strong> (mở đầu): tra Neo4j lấy 1 job posting thật khớp <code>target_role</code>
(+ <code>target_company</code> nếu có) qua <code>Job-[:POSTED_BY|HIRES_FOR]-&gt;Company</code> (<code>graph_queries.py</code>,
<code>JOBS_BY_TITLE_AND_COMPANY</code>, fallback về <code>JOBS_BY_TITLE</code> dùng chung với RAG chat nếu không có
company hoặc không tìm thấy, fallback tiếp về câu nhắc chung chung nếu Neo4j lỗi/không có kết
quả) → LLM sinh 1 câu hỏi mở đầu (<code>interview_opening_template.txt</code>) → trả <code>next_question</code>,
<code>turn=1</code>.</li>
<li><strong><code>0 &lt; len(history) &lt; 5</code></strong> (giữa buổi): 1 LLM call vừa chấm điểm câu trả lời gần nhất vừa sinh
câu hỏi tiếp theo, parse theo delimiter cố định <code>---FEEDBACK---</code>/<code>---QUESTION---</code>
(<code>interview_turn_template.txt</code>) → trả <code>feedback_on_last_answer</code>, <code>next_question</code>, <code>turn</code>.</li>
<li><strong><code>len(history) &gt;= 5</code></strong> (<code>MAX_TURNS</code>): LLM sinh nhận xét tổng kết (<code>interview_final_template.txt</code>),
điểm số lấy từ dòng <code>SCORE: N/10</code> cuối cùng (regex, clamp 0-10, mặc định 5 nếu model không theo
đúng format) → trả <code>is_final=true</code>, <code>final_summary: {score, summary}</code>.</li>
</ul>
<p><strong>Response fields:</strong> <code>next_question</code>, <code>feedback_on_last_answer</code>, <code>is_final</code>, <code>turn</code>, <code>final_summary</code>
(<code>{score, summary}</code> hoặc <code>null</code>).</p>
<p><strong>Lưu ý khác với các route AI khác:</strong> <code>routes_interview.py</code> KHÔNG có <code>try/except</code> quanh lời gọi
LLM (khác <code>/chat</code> và <code>/internal/ai/llm-summary</code>, cả 2 đều catch → trả <code>HTTPException</code> có status
code rõ ràng) — nếu <code>generate()</code> hết retry, lỗi sẽ trồi lên thành <code>500</code> mặc định của FastAPI,
không có <code>detail</code> mô tả. Neo4j lookup thì có catch (log warning, fallback sang text chung chung).</p>
<h3>2.5 Memory</h3>
<h4>Conversation Memory</h4>
<p>Sliding window 10 turns từ PostgreSQL <code>chat_message</code> table.</p>
<h4>User Long-term Memory</h4>
<p>Lưu trong <code>user_profile.preferences_json</code>:</p>
<pre><code class="language-json">{
  &quot;interested_techs&quot;: [&quot;React&quot;, &quot;TypeScript&quot;, &quot;Node.js&quot;],
  &quot;current_role&quot;: &quot;Frontend Developer&quot;,
  &quot;experience_years&quot;: 3,
  &quot;tech_interactions&quot;: {
    &quot;React&quot;: 12,
    &quot;Next.js&quot;: 7
  }
}
</code></pre>
<p>Increment interaction counter fire-and-forget sau mỗi chat.</p>
<h3>2.6 Monitoring</h3>
<h4>Prometheus Metrics</h4>
<p>Endpoint: <code>GET /metrics</code></p>
<table>
<thead>
<tr>
<th>Metric</th>
<th>Type</th>
<th>Labels</th>
</tr>
</thead>
<tbody>
<tr>
<td><code>ai_rag_requests_total</code></td>
<td>Counter</td>
<td>endpoint, status, llm_provider</td>
</tr>
<tr>
<td><code>ai_rag_latency_seconds</code></td>
<td>Histogram</td>
<td>endpoint, stage</td>
</tr>
<tr>
<td><code>ai_rag_llm_tokens_total</code></td>
<td>Counter</td>
<td>provider, model, token_type</td>
</tr>
<tr>
<td><code>ai_rag_retrieval_results</code></td>
<td>Histogram</td>
<td>source</td>
</tr>
</tbody>
</table>
<p><strong>Stages</strong>: <code>retrieval</code>, <code>rerank</code>, <code>llm</code>, <code>total</code></p>
<h4>Evaluation (<code>scripts/evaluate_rag.py</code>)</h4>
<p>2 chế độ, chọn qua <code>EVAL_METRICS_MODE</code>:</p>
<ul>
<li><strong><code>local</code></strong> (mặc định) — không dùng LLM: faithfulness ước lượng bằng word-overlap, relevancy
bằng cosine similarity embedding. Dựng thêm chế độ này vì quota miễn phí Groq/Gemini dễ cạn khi
chạy RAGAS thật nhiều lần trong lúc ablation — số liệu chỉ mang tính proxy, không thay thế RAGAS
chuẩn.</li>
<li><strong><code>ragas</code></strong> — RAGAS thật (<code>faithfulness</code>, <code>answer_relevancy</code>, và <code>context_precision</code>/
<code>context_recall</code> nếu câu hỏi có <code>ground_truth</code> khác rỗng trong <code>TEST_QUERIES</code>), judge model qua
Groq (<code>ChatGroq</code>, model lấy từ <code>LLM_MODEL</code>; runtime hiện tại <code>openai/gpt-oss-120b</code>) + <code>HuggingFaceEmbeddings</code>.</li>
</ul>
<p>Cả 2 chế độ log vào MLflow (experiment <code>rag_evaluation</code>, kèm tham số <code>variant</code>/
<code>strategy_selector_enabled</code>/<code>graph_expansion_enabled</code>/<code>unified_rerank_enabled</code> để so sánh ablation)
→ <code>mlflow ui</code>. <code>TEST_QUERIES</code>’s <code>ground_truth</code> là dữ liệu tra trực tiếp Postgres/Neo4j (độc lập với
pipeline đang được đánh giá) — xem <code>docs/GRAPH_RAG_KG_REPORT.md</code> §3.1 để biết cách soạn và trạng
thái duyệt hiện tại.</p>
<h3>2.7 Configuration</h3>
<table>
<thead>
<tr>
<th>Env var</th>
<th>Default</th>
<th>Mô tả</th>
</tr>
</thead>
<tbody>
<tr>
<td><code>NEO4J_URI</code></td>
<td>—</td>
<td>URI Neo4j (self-hosted qua docker-compose — dự án từng chạy AuraDB, đã migrate)</td>
</tr>
<tr>
<td><code>OPENAI_API_KEY</code></td>
<td>—</td>
<td>API key OpenAI</td>
</tr>
<tr>
<td><code>GEMINI_API_KEY</code></td>
<td>—</td>
<td>API key Gemini</td>
</tr>
<tr>
<td><code>GROQ_API_KEY</code></td>
<td>—</td>
<td>API key Groq</td>
</tr>
<tr>
<td><code>LLM_PROVIDER</code></td>
<td><code>openai</code></td>
<td><code>&quot;openai&quot;</code> | <code>&quot;gemini&quot;</code> | <code>&quot;groq&quot;</code></td>
</tr>
<tr>
<td><code>LLM_MODEL</code></td>
<td><code>gpt-4o-mini</code></td>
<td>Model LLM</td>
</tr>
<tr>
<td><code>POSTGRES_HOST</code></td>
<td><code>localhost</code></td>
<td>PostgreSQL host</td>
</tr>
<tr>
<td><code>INTERNAL_API_TOKEN</code></td>
<td><code>&quot;&quot;</code></td>
<td>Token kiểm tra từ Spring</td>
</tr>
<tr>
<td><code>EMBED_SECRET</code></td>
<td><code>changeme</code></td>
<td>Secret cho <code>/embed/trigger</code></td>
</tr>
<tr>
<td><code>EVAL_ENABLED</code></td>
<td><code>false</code></td>
<td>Bật RAGAS evaluation</td>
</tr>
<tr>
<td><code>EVAL_METRICS_MODE</code></td>
<td><code>local</code></td>
<td><code>&quot;local&quot;</code> (proxy, không LLM) | <code>&quot;ragas&quot;</code> (RAGAS thật, cần Groq quota) — xem §2.6</td>
</tr>
<tr>
<td><code>SQL_ANALYTICS_MONTHS</code></td>
<td><code>6</code></td>
<td>Khoảng thời gian đọc tech_analytics</td>
</tr>
<tr>
<td><code>STRATEGY_SELECTOR_ENABLED</code></td>
<td><code>true</code></td>
<td>Bật Strategy Selector (adaptive); <code>false</code> = quay về hành vi cũ, luôn chạy mọi nhánh — dùng cho ablation §2.3</td>
</tr>
<tr>
<td><code>GRAPH_EXPANSION_ENABLED</code></td>
<td><code>true</code></td>
<td>Bật mở rộng đồ thị đa bước</td>
</tr>
<tr>
<td><code>GRAPH_MAX_HOPS</code></td>
<td><code>2</code></td>
<td>Trần an toàn cho <code>graph_expansion_depth</code> (Strategy Selector không được vượt qua)</td>
</tr>
<tr>
<td><code>GRAPH_EXPANSION_LIMIT</code></td>
<td><code>100</code></td>
<td>Số triple tối đa trả về mỗi lần mở rộng đồ thị</td>
</tr>
<tr>
<td><code>UNIFIED_RERANK_ENABLED</code></td>
<td><code>true</code></td>
<td>Bật rerank riêng từng loại nguồn (article/job/company/analytics)</td>
</tr>
<tr>
<td><code>RERANK_TOP_K</code></td>
<td><code>5</code></td>
<td>Số kết quả giữ lại sau rerank mỗi loại nguồn</td>
</tr>
</tbody>
</table>
<h3>2.8 Running the Service</h3>
<p><strong>Local development:</strong></p>
<pre><code class="language-bash">cd services/ai-rag-core
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
MODEL_WARMUP=background uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
</code></pre>
<p><strong>Docker:</strong></p>
<pre><code class="language-bash">docker compose up ai-rag-core
</code></pre>
<p><strong>Health check:</strong></p>
<pre><code class="language-bash">curl http://localhost:8000/health
curl http://localhost:8000/metrics
</code></pre>
<p><strong>Swagger UI:</strong> <a href="http://localhost:8000/docs">http://localhost:8000/docs</a></p>
<p><strong>RAM requirement</strong>: tối thiểu 4GB (embedder ~500MB + reranker ~1GB + app ~500MB)</p>
<hr>
<h2>3. ml-clustering Service</h2>
<p><strong>ml-clustering</strong> là FastAPI service (port 8001) cung cấp HDBSCAN clustering pipeline và serving cho technology clustering.</p>
<h3>3.1 Architecture</h3>
<pre><code>ml-clustering/
├── app/                    # FastAPI serving
│   ├── main.py             # App + routes
│   ├── store.py            # Load + cache artifacts
│   ├── schemas.py          # Pydantic models
│   └── routes_pipeline.py # Pipeline trigger &amp; status
├── conf/
│   └── config.py           # Settings
├── pipelines/             # 5-stage pipeline
│   ├── stage_01_extract.py
│   ├── stage_02_features.py
│   ├── stage_03_train.py
│   ├── stage_04_label.py
│   └── stage_05_writeback.py
├── src/                   # ML code
│   ├── data/              # Neo4j loader
│   ├── features/          # Feature extraction (tech_aliases.py, noise_filter.py, ...)
│   ├── clustering/        # HDBSCAN training
│   ├── labeling/          # LLM labeling
│   └── tracking/          # MLflow logging
├── scripts/               # Portability tooling (KHÔNG phải pipeline chính, chạy tay/1 lần)
│   ├── seed_related_to.py            # Seed RELATED_TO ground truth thủ công vào Neo4j
│   ├── export_tech_alias_seed.py     # Export dp_tech_alias_map (Postgres) → conf/seed_data/tech_alias_seed.json
│   ├── publish_git_artifacts.sh       # Publish model artifact qua git (thay MinIO, miễn phí/portable)
│   └── adopt_git_artifacts.sh         # Adopt lại artifact từ git trên máy khác
├── conf/seed_data/         # Seed file check-in vào git — nguồn &quot;ground truth&quot;/canonical portable
│   ├── related_to_seed.json          # Cặp Technology RELATED_TO curate thủ công
│   └── tech_alias_seed.json          # Export tĩnh của dp_tech_alias_map — merge vào TECH_ALIAS_MAP
├── params.yaml            # Hyperparameters (DVC)
├── dvc.yaml               # Pipeline definition
└── data/                  # DVC-tracked artifacts
</code></pre>
<blockquote>
<p><strong><code>tech_aliases.py</code> dùng 2 nguồn alias:</strong> <code>TECH_ALIAS_MAP</code> hardcode trong source (bao gồm cả
tên design tool và tiếng Việt như “học máy”/“trí tuệ nhân tạo” mà <code>dp_tech_alias_map</code> không
có) VÀ <code>conf/seed_data/tech_alias_seed.json</code> (export tĩnh từ <code>dp_tech_alias_map</code> — xem
<a href="./DATABASE.md"><code>docs/DATABASE.md</code></a> §4.3). 2 map được merge lúc import module, <strong>seed đè lên
hardcoded khi trùng key</strong> vì seed phản ánh đúng canonical name đang thực sự được ghi vào Neo4j
sống (write-time canonicalization + <code>tech_dedup</code>). Seed file là snapshot tĩnh — chạy lại
<code>python -m scripts.export_tech_alias_seed</code> để cập nhật khi <code>dp_tech_alias_map</code> có alias mới
đáng kể (không tự động, không có Postgres runtime dependency trong service này).</p>
</blockquote>
<h3>3.2 Pipeline 5 Stages</h3>
<p>Pipeline HDBSCAN chạy tuần tự qua 5 stages:</p>
<pre><code>Neo4j (self-hosted, docker-compose)
     │
     ▼
Stage 1 — EXTRACT
  Tải dữ liệu từ Neo4j xuống Parquet
     │
     ▼
Stage 2 — FEATURES
  Xây dựng feature matrix:
  - Alias normalization
  - Noise filter
  - Name embedding (E5 → PCA)
  - Graph features
  - Job TF-IDF
  - UMAP 32d
     │
     ▼
Stage 3 — TRAIN
  Grid search HDBSCAN hyperparameters
  Chọn best theo primary_metric (Silhouette/DBCV/...)
  MLflow log trials
  Register model — chỉ promote &quot;champion&quot; nếu thắng champion cũ
     │
     ▼
Stage 4 — LABEL
  GPT-4o-mini sinh cluster labels
  - label (tiếng Việt)
  - domain
  - description
  - is_coherent
     │
     ▼
Stage 5 — WRITEBACK
  Ghi kết quả về Neo4j (optional)
</code></pre>
<blockquote>
<p><strong>Alias normalization (Stage 2)</strong> dùng <code>src/features/tech_aliases.py</code> §3.1 ở trên — merge trùng
lặp ngay trên snapshot Parquet của lần train đó, không đụng Neo4j sống. Tự nó không còn hoàn
toàn độc lập với <code>dp_tech_alias_map</code> nữa: kể từ khi có <code>conf/seed_data/tech_alias_seed.json</code>
(export tĩnh từ <code>dp_tech_alias_map</code>, seed đè lên hardcoded khi trùng key), 2 nguồn alias đã
thống nhất tên canonical (vd không còn lệch <code>&quot;Vue&quot;</code> (<code>dp_tech_alias_map</code>) vs <code>&quot;Vue.js&quot;</code>
(<code>TECH_ALIAS_MAP</code> cũ)) — nhưng vẫn cần chạy lại <code>python -m scripts.export_tech_alias_seed</code>
thủ công để cập nhật seed khi có alias mới, không tự động.</p>
</blockquote>
<blockquote>
<p><strong>Champion/Challenger gate (Stage 3 → <code>register_best_model</code>, <code>src/tracking/mlflow_logger.py</code>)</strong>:
model mới <strong>luôn</strong> được đăng ký vào MLflow Model Registry (giữ lịch sử version để xem lại),
nhưng chỉ được gán alias <code>champion</code> nếu <code>primary_metric</code> của nó tốt hơn hoặc bằng champion
đang serve — cùng chiều so sánh với <code>select_best_trial</code> (<code>src/clustering/tuner.py</code>, hàm dùng
chung <code>normalize_metric_for_comparison</code>: silhouette/calinski_harabasz/dbcv càng cao càng tốt,
davies_bouldin càng thấp càng tốt). Chưa có champion (lần train đầu tiên) → promote thẳng.
Model mới thua → <strong>giữ nguyên</strong> champion cũ, model mới vẫn nằm trong Registry nhưng không
được serve. Trước đây gán <code>champion</code> vô điều kiện — 1 lần retrain ra kết quả tệ hơn (data
xấu, hyperparameter kém…) sẽ âm thầm ghi đè model tốt hơn đang chạy.</p>
</blockquote>
<h3>3.3 API Endpoints</h3>
<table>
<thead>
<tr>
<th>Method</th>
<th>Path</th>
<th>Auth</th>
<th>Mô tả</th>
</tr>
</thead>
<tbody>
<tr>
<td>GET</td>
<td><code>/health</code></td>
<td>Public</td>
<td>Health check + snapshot info — trả <strong>503</strong> (không phải 200 giả) khi artifact chưa load được (<code>data_available=false</code>)</td>
</tr>
<tr>
<td>POST</td>
<td><code>/pipeline/trigger</code></td>
<td>X-Internal-Auth</td>
<td>Trigger pipeline retrain</td>
</tr>
<tr>
<td>GET</td>
<td><code>/pipeline/status</code></td>
<td>Public</td>
<td>Pipeline status</td>
</tr>
<tr>
<td>GET</td>
<td><code>/clusters</code></td>
<td>Public</td>
<td>Danh sách clusters</td>
</tr>
<tr>
<td>GET</td>
<td><code>/clusters/{id}</code></td>
<td>Public</td>
<td>Chi tiết cluster</td>
</tr>
<tr>
<td>GET</td>
<td><code>/tech/{name}/cluster</code></td>
<td>Public</td>
<td>Tra cứu cluster của tech — tech chưa có trong snapshot vẫn có thể trả <code>provisional=true</code> nếu khớp đủ giống tech đã biết</td>
</tr>
<tr>
<td>POST</td>
<td><code>/predict/batch</code></td>
<td>Public</td>
<td>Batch lookup, trả thêm <code>n_provisional</code></td>
</tr>
</tbody>
</table>
<h3>3.4 Cluster Serving</h3>
<p><strong>GET /clusters</strong></p>
<pre><code class="language-json">[
  {
    &quot;cluster_id&quot;: 0,
    &quot;label&quot;: &quot;Frontend Frameworks&quot;,
    &quot;label_en&quot;: &quot;Frontend Frameworks&quot;,
    &quot;domain&quot;: &quot;Frontend&quot;,
    &quot;confidence&quot;: 0.92,
    &quot;is_coherent&quot;: true,
    &quot;n_members&quot;: 24
  }
]
</code></pre>
<p>Query params: <code>?is_coherent=true</code> để lọc chỉ cluster coherent.</p>
<p><strong>GET /tech/{tech_name}/cluster</strong></p>
<pre><code class="language-json">{
  &quot;tech_name&quot;: &quot;React&quot;,
  &quot;cluster_id&quot;: 0,
  &quot;label&quot;: &quot;Frontend Frameworks&quot;,
  &quot;found&quot;: true
}
</code></pre>
<p><strong>POST /predict/batch</strong></p>
<pre><code class="language-json">{
  &quot;tech_names&quot;: [&quot;React&quot;, &quot;Kubernetes&quot;, &quot;UnknownTech&quot;]
}
</code></pre>
<blockquote>
<p><strong>Provisional lookup (tech chưa có trong snapshot):</strong> tech thật sự mới (chưa từng crawl,
hoặc mới ingest sau lần train gần nhất) phải đợi tới lần retrain kế tiếp mới được HDBSCAN
phân cụm thật — <code>Stage 3 — TRAIN</code> không hỗ trợ incremental fit. Để không trả 404 trắng
trong lúc chờ, <code>AppStore.find_nearest_known_tech()</code> (<code>app/store.py</code>) so tên tech mới với
mọi tên đã biết bằng <code>difflib</code> (string similarity thuần, <strong>không</strong> dùng embedding model —
container serving cố tình không có <code>torch</code>/<code>sentence-transformers</code>, xem <code>requirements-api.txt</code>)
— nếu đủ giống (<code>ratio() ≥ 0.72</code>) và tech khớp không phải noise, trả về cluster của nó kèm
<code>&quot;found&quot;: false, &quot;provisional&quot;: true, &quot;matched_via&quot;: &quot;&lt;tên đã biết&gt;&quot;, &quot;match_score&quot;: 0.86</code>.
Đây là suy luận thô theo MẶT CHỮ, không hiểu ngữ nghĩa (khó khớp <code>&quot;K8s&quot;</code> ~ <code>&quot;Kubernetes&quot;</code> trừ
khi đã có sẵn alias <code>dp_tech_alias_map</code> chuẩn hoá tên trước khi tới đây) — chỉ 404 khi không
tìm được ứng viên nào đủ giống. <code>POST /predict/batch</code> trả thêm <code>n_provisional</code> tách biệt
khỏi <code>n_found</code>/<code>n_not_found</code> để caller biết kết quả nào là tạm.</p>
</blockquote>
<h3>3.5 Pipeline Trigger</h3>
<p><strong>POST /pipeline/trigger</strong></p>
<p>Khởi động pipeline retrain trong background thread. Trả về ngay lập tức.</p>
<pre><code class="language-bash">curl -X POST http://localhost:8001/pipeline/trigger \
  -H &quot;X-Internal-Auth: techradar-internal-secret&quot;
</code></pre>
<p><strong>GET /pipeline/status</strong> - Theo dõi tiến độ:</p>
<pre><code class="language-json">{
  &quot;status&quot;: &quot;running&quot;,
  &quot;started_at&quot;: &quot;2025-01-15T06:00:00+00:00&quot;,
  &quot;current_stage&quot;: &quot;pipelines.stage_03_train&quot;,
  &quot;error&quot;: null
}
</code></pre>
<p><strong>Lịch tự động</strong>: Chủ nhật 06:00 Asia/Ho_Chi_Minh (APScheduler trong data-platform). <code>job_retrain_clustering</code> không chỉ fire-and-forget: sau khi trigger, nó <strong>poll <code>/pipeline/status</code> định kỳ</strong> cho tới khi pipeline xong (hoặc timeout) rồi ghi kết quả thật vào <code>dp_pipeline_runs</code> — xem <a href="./DATA_PLATFORM.md#clustering-retrain"><code>DATA_PLATFORM.md</code> — Clustering Retrain</a>.</p>
<h3>3.6 Configuration</h3>
<table>
<thead>
<tr>
<th>Env var</th>
<th>Default</th>
<th>Mô tả</th>
</tr>
</thead>
<tbody>
<tr>
<td><code>NEO4J_URI</code></td>
<td>—</td>
<td>URI Neo4j (self-hosted)</td>
</tr>
<tr>
<td><code>NEO4J_PASSWORD</code></td>
<td>—</td>
<td>Mật khẩu Neo4j</td>
</tr>
<tr>
<td><code>OPENAI_API_KEY</code></td>
<td>—</td>
<td>API key GPT-4o-mini (stage 4)</td>
</tr>
<tr>
<td><code>INTERNAL_API_TOKEN</code></td>
<td><code>&quot;&quot;</code></td>
<td>Token kiểm tra <code>/pipeline/trigger</code></td>
</tr>
<tr>
<td><code>MLCLUSTER_MINIO_BUCKET</code></td>
<td><code>&quot;&quot;</code></td>
<td>MinIO bucket artifacts (local nếu trống)</td>
</tr>
<tr>
<td><code>MLCLUSTER_SNAPSHOT_TAG</code></td>
<td><code>latest</code></td>
<td>Tag snapshot để load</td>
</tr>
</tbody>
</table>
<p><strong>Hyperparameters (params.yaml):</strong></p>
<pre><code class="language-yaml">extract:
  snapshot_tag: &quot;&quot;
features:
  min_job_count: 3
  umap_n_components: 32
  pca_n_components: 64
train:
  min_clusters: 12
  max_clusters: 28
  max_noise_ratio: 0.60
  min_cluster_size: [10, 15, 20]
  min_samples: [3, 5, 8]
label:
  model: gpt-4o-mini
</code></pre>
<h3>3.7 Running the Service</h3>
<p><strong>Chạy pipeline thủ công:</strong></p>
<pre><code class="language-bash">cd services/ml-clustering
pip install -r requirements.txt
dvc repro
</code></pre>
<p><strong>Chạy API serving:</strong></p>
<pre><code class="language-bash">pip install -r requirements-api.txt
uvicorn app.main:app --port 8001 --reload
</code></pre>
<p><strong>Docker:</strong></p>
<pre><code class="language-bash">docker compose up ml-clustering
</code></pre>
<p><strong>RAM requirement</strong>:</p>
<ul>
<li>Serving: 512 MB</li>
<li>Pipeline: 8 GB</li>
</ul>
<hr>
<h2>4. Supporting Services</h2>
<h3>4.1 Crawler Service</h3>
<p>Web crawlers cho 8 nguồn dữ liệu:</p>
<table>
<thead>
<tr>
<th>Crawler</th>
<th>Nguồn</th>
<th>Loại dữ liệu</th>
</tr>
</thead>
<tbody>
<tr>
<td>VNExpress.py</td>
<td>vnexpress.net</td>
<td>Bài viết công nghệ</td>
</tr>
<tr>
<td>GenK.py</td>
<td>genk.vn</td>
<td>Bài viết công nghệ</td>
</tr>
<tr>
<td>DanTri.py</td>
<td>dantri.com.vn</td>
<td>Bài viết công nghệ</td>
</tr>
<tr>
<td>ICTNews.py</td>
<td>ictnews.vn</td>
<td>Bài viết ICT</td>
</tr>
<tr>
<td>Viblo.py</td>
<td>viblo.asia</td>
<td>Bài viết kỹ thuật</td>
</tr>
<tr>
<td>GitHub.py</td>
<td>api.github.com</td>
<td>Repository trending</td>
</tr>
<tr>
<td>ITviec.py</td>
<td>itviec.com</td>
<td>Tin tuyển dụng IT</td>
</tr>
<tr>
<td>TopCV.py</td>
<td>topcv.vn</td>
<td>Tin tuyển dụng</td>
</tr>
</tbody>
</table>
<p><strong>Chạy theo lịch</strong>: <code>run_all.py</code> chạy tuần tự tất cả crawlers, lặp mỗi <code>CRAWL_INTERVAL_HOURS</code> (default: 6 giờ).</p>
<p><strong>Docker (opt-in):</strong></p>
<pre><code class="language-bash">docker compose --profile crawl up crawler
</code></pre>
<h3>4.2 Embedding Service</h3>
<p><strong>Khác với <code>ai-rag-core</code>’s <code>/embed/trigger</code></strong> — đây là 2 luồng embedding hoàn toàn tách biệt, không
phải cùng một cơ chế:</p>
<ul>
<li><code>ai-rag-core</code> <code>POST /embed/trigger</code> (crawler gọi qua <code>X-Embed-Secret</code>): đọc Article trực tiếp từ
Neo4j, embed, ghi thẳng lên property <code>Article.embedding</code> trong Neo4j (dùng cho vector search nội
bộ khi KHÔNG bật profile <code>vector</code>).</li>
<li><strong><code>embedding-service</code></strong> (service riêng, container <code>techradar-embedding</code>, chỉ chạy khi bật profile
<code>vector</code>): Kafka consumer trên topic <code>extracted_articles</code>/<code>extracted_jobs</code> (không phải
<code>raw.articles</code>) → sinh embedding → publish sang topic Kafka <code>article_vectors</code>/<code>job_vectors</code> —
KHÔNG ghi trực tiếp vào Neo4j.</li>
</ul>
<h3>4.3 Qdrant Writer</h3>
<p>Kafka consumer trên <code>article_vectors</code>/<code>job_vectors</code> (output của <code>embedding-service</code> ở trên) → ghi
vào Qdrant collection (vector store thay thế cho Neo4j vector index). Chỉ chạy khi dùng profile
<code>vector</code>.</p>
<pre><code class="language-bash">docker compose --profile vector up qdrant qdrant-writer
</code></pre>
<hr>
<h2>5. Tích hợp với Spring Boot</h2>
<h3>5.1 Spring Boot gọi Python</h3>
<blockquote>
<p><strong>Cập nhật kiến trúc gateway:</strong> <code>/chat</code>, <code>/chat/stream</code> có client riêng, typed
(<code>RagProxyService</code>). Còn <code>/recommend /forecast /career /summarize(</code>/chat/summarize<code>) /report /agent /interview</code> giờ đi qua <strong>một</strong> module gateway dùng chung là <code>features/aiproxy</code>
(<code>PythonAiProxyClient</code>/<code>AiProxyPort</code>) thay vì 6 module/client riêng biệt như trước — xem
<a href="./BACKEND_GUIDE.md"><code>docs/BACKEND_GUIDE.md</code></a> §4.16. Phía <code>ai-rag-core</code> (Python) <strong>không đổi</strong>:
mỗi route vẫn là 1 file <code>routes_*.py</code> riêng như liệt kê ở §2.2/§2.4.</p>
</blockquote>
<p>Pattern <code>WebClient</code> chung (cả <code>RagProxyService</code> lẫn <code>PythonAiProxyClient</code> đều theo pattern này,
khác biệt là <code>PythonAiProxyClient</code> forward <code>Map&lt;String,Object&gt;</code> nguyên văn, không có DTO):</p>
<pre><code class="language-java">@Value(&quot;${app.python.ai.base-url:http://localhost:8000}&quot;)
private String aiBaseUrl;

@Value(&quot;${app.python.internal-token:}&quot;)
private String internalToken;

private WebClient webClient() {
    WebClient.Builder builder = webClientBuilder.baseUrl(aiBaseUrl);
    if (internalToken != null &amp;&amp; !internalToken.isBlank()) {
        builder = builder.defaultHeader(&quot;X-Internal-Auth&quot;, internalToken);
    }
    return builder.build();
}
</code></pre>
<h3>5.2 Endpoint Mapping</h3>
<table>
<thead>
<tr>
<th>Spring Boot</th>
<th>Python (ai-rag-core)</th>
<th>Python (ml-clustering)</th>
</tr>
</thead>
<tbody>
<tr>
<td>POST <code>/api/v1/chat</code></td>
<td>POST <code>/chat</code></td>
<td>-</td>
</tr>
<tr>
<td>POST <code>/api/v1/chat/stream</code></td>
<td>POST <code>/chat/stream</code></td>
<td>-</td>
</tr>
<tr>
<td>POST <code>/api/v1/recommend</code></td>
<td>POST <code>/recommend</code></td>
<td>-</td>
</tr>
<tr>
<td><strong>GET</strong> <code>/api/v1/forecast</code> <em>(sửa: gateway nhận GET + query params, không phải POST)</em></td>
<td>POST <code>/forecast</code></td>
<td>-</td>
</tr>
<tr>
<td>POST <code>/api/v1/career</code></td>
<td>POST <code>/career</code></td>
<td>-</td>
</tr>
<tr>
<td>POST <code>/api/v1/chat/summarize</code></td>
<td>POST <code>/summarize</code></td>
<td>-</td>
</tr>
<tr>
<td>GET <code>/api/v1/report</code></td>
<td>POST <code>/report</code></td>
<td>-</td>
</tr>
<tr>
<td>POST <code>/api/v1/agent</code></td>
<td>POST <code>/agent</code></td>
<td>-</td>
</tr>
<tr>
<td>POST <code>/api/v1/interview</code> <strong>(NEW)</strong></td>
<td>POST <code>/interview</code></td>
<td>-</td>
</tr>
<tr>
<td>POST <code>/api/v1/company-insight</code> <strong>(NEW)</strong></td>
<td>POST <code>/company-insight</code></td>
<td>-</td>
</tr>
<tr>
<td>GET <code>/api/v1/clustering/clusters</code></td>
<td>-</td>
<td>GET <code>/clusters</code></td>
</tr>
</tbody>
</table>
<p><strong>Auth phía gateway (SecurityConfig, không liên quan X-Internal-Auth ở §5.3):</strong> <code>/forecast</code>,
<code>/report</code>, <code>/chat/summarize</code>, <code>/company-insight</code> là public (không cần Bearer JWT); <code>/recommend</code>,
<code>/career</code>, <code>/interview</code>, <code>/agent</code> yêu cầu Bearer JWT. Nguyên tắc: route dùng
<code>AiProxyRequestHandler.forward()</code> (nội dung chung, không gắn user) thì public; route dùng
<code>forwardAsCurrentUser()</code> (gắn <code>user_id</code> từ JWT, cá nhân hoá) thì bắt buộc auth. Cả 8 route này giờ
cũng bị rate limit (Redis, theo user id cho route auth-required / theo IP cho route public — xem
<code>docs/DATABASE.md</code> §5) để chặn spam vào các lệnh gọi LLM tốn kém. Xem <code>docs/API_DOCs_v1.md</code> mục
Phân quyền và <code>docs/BACKEND_GUIDE.md</code> §4.16.</p>
<h3>5.3 Security</h3>
<ul>
<li>Spring Boot bảo vệ endpoint bằng JWT</li>
<li>Python chỉ nhận request từ Spring (internal network) — kiểm tra <code>X-Internal-Auth</code></li>
<li>Public paths trong Spring vẫn cần X-Internal-Auth khi gọi Python — Spring tự thêm header</li>
</ul>
<h3>5.4 Timeout Configuration</h3>
<table>
<thead>
<tr>
<th>Module</th>
<th>Timeout</th>
</tr>
</thead>
<tbody>
<tr>
<td>Chat</td>
<td>120 giây</td>
</tr>
<tr>
<td>Agent</td>
<td>120 giây</td>
</tr>
<tr>
<td>Recommend</td>
<td>60 giây</td>
</tr>
<tr>
<td>Forecast</td>
<td>60 giây</td>
</tr>
<tr>
<td>Career</td>
<td>60 giây</td>
</tr>
<tr>
<td>Summarize</td>
<td>60 giây</td>
</tr>
<tr>
<td>Report</td>
<td>60 giây</td>
</tr>
<tr>
<td>Interview (NEW)</td>
<td>60 giây (<code>AiProxyPort.DEFAULT_TIMEOUT</code>)</td>
</tr>
</tbody>
</table>
<hr>
<h2>6. Deployment</h2>
<h3>6.1 Yêu cầu RAM</h3>
<table>
<thead>
<tr>
<th>Service</th>
<th>RAM tối thiểu</th>
<th>Ghi chú</th>
</tr>
</thead>
<tbody>
<tr>
<td>ai-rag-core</td>
<td>4 GB</td>
<td>embedder ~500MB + reranker ~1GB + overhead</td>
</tr>
<tr>
<td>ml-clustering (serving)</td>
<td>512 MB</td>
<td>Chỉ load artifacts JSON/parquet</td>
</tr>
<tr>
<td>ml-clustering (pipeline)</td>
<td>8 GB</td>
<td>SentenceTransformers + UMAP + HDBSCAN</td>
</tr>
</tbody>
</table>
<h3>6.2 Docker Compose Commands</h3>
<pre><code class="language-bash"># Core stack
docker compose up --build

# Thêm crawler
docker compose --profile crawl up crawler

# Thêm Qdrant pipeline
docker compose --profile vector up qdrant qdrant-writer

# Tất cả profiles
docker compose --profile crawl --profile vector up
</code></pre>
<h3>6.3 Lần đầu chạy</h3>
<pre><code class="language-bash"># 1. Copy và điền .env
cp .env.docker.example .env
# Điền: OPENAI_API_KEY, JWT_SECRET, INTERNAL_API_TOKEN

# 2. Build và start
docker compose up --build -d

# 3. Kiểm tra health
curl http://localhost:8000/health    # ai-rag-core
curl http://localhost:8001/health    # ml-clustering
curl http://localhost:8080/actuator/health  # Spring Boot

# 4. Chạy embedding bài báo (lần đầu)
docker compose exec ai-rag-core python -m scripts.embed_articles

# 5. Chạy ML clustering pipeline (lần đầu)
curl -X POST http://localhost:8001/pipeline/trigger \
  -H &quot;X-Internal-Auth: $INTERNAL_API_TOKEN&quot;
</code></pre>
<h3>6.4 Service URLs</h3>
<table>
<thead>
<tr>
<th>Service</th>
<th>URL</th>
</tr>
</thead>
<tbody>
<tr>
<td>Web UI</td>
<td><a href="http://localhost:5173">http://localhost:5173</a></td>
</tr>
<tr>
<td>Spring Boot API</td>
<td><a href="http://localhost:8080">http://localhost:8080</a></td>
</tr>
<tr>
<td>ai-rag-core Swagger</td>
<td><a href="http://localhost:8000/docs">http://localhost:8000/docs</a></td>
</tr>
<tr>
<td>ai-rag-core Metrics</td>
<td><a href="http://localhost:8000/metrics">http://localhost:8000/metrics</a></td>
</tr>
<tr>
<td>ml-clustering Swagger</td>
<td><a href="http://localhost:8001/docs">http://localhost:8001/docs</a></td>
</tr>
<tr>
<td>Neo4j Browser</td>
<td><a href="http://localhost:7474">http://localhost:7474</a></td>
</tr>
<tr>
<td>MailHog</td>
<td><a href="http://localhost:8025">http://localhost:8025</a></td>
</tr>
<tr>
<td>MinIO Console</td>
<td><a href="http://localhost:9001">http://localhost:9001</a></td>
</tr>
</tbody>
</table>
<hr>
<h2>7. Monitoring &amp; Debugging</h2>
<h3>7.1 Prometheus Metrics</h3>
<p><strong>ai-rag-core</strong>: <code>GET /metrics</code></p>
<table>
<thead>
<tr>
<th>Metric</th>
<th>Type</th>
<th>Labels</th>
</tr>
</thead>
<tbody>
<tr>
<td><code>ai_rag_requests_total</code></td>
<td>Counter</td>
<td>endpoint, status, llm_provider</td>
</tr>
<tr>
<td><code>ai_rag_latency_seconds</code></td>
<td>Histogram</td>
<td>endpoint, stage</td>
</tr>
<tr>
<td><code>ai_rag_llm_tokens_total</code></td>
<td>Counter</td>
<td>provider, model, token_type</td>
</tr>
<tr>
<td><code>ai_rag_retrieval_results</code></td>
<td>Histogram</td>
<td>source</td>
</tr>
</tbody>
</table>
<p><strong>ml-clustering</strong>: Không có metrics Prometheus (dùng MLflow)</p>
<h3>7.2 MLflow Tracking</h3>
<p><strong>ai-rag-core</strong>:</p>
<pre><code class="language-bash">cd services/ai-rag-core
mlflow ui   # http://localhost:5000
</code></pre>
<p><strong>ml-clustering</strong>:</p>
<pre><code class="language-bash">cd services/ml-clustering
mlflow ui --backend-store-uri sqlite:///mlruns.db
</code></pre>
<h3>7.3 Logs</h3>
<pre><code class="language-bash"># ai-rag-core logs
docker logs techradar-ai-rag-core -f

# ml-clustering logs
docker logs techradar-ml-clustering -f

# Crawler logs
docker logs techradar-crawler -f
</code></pre>
<h3>7.4 Common Issues</h3>
<p><strong>Model download slow lần đầu</strong>: Dockerfile đã pre-download models. Nếu chạy local, lần đầu sẽ mất 2-3 phút.</p>
<p><strong>Pipeline retrain failed</strong>: Kiểm tra <code>/pipeline/status</code> endpoint để xem error message.</p>
<p><strong>RAG latency cao</strong>: Kiểm tra nếu EVAL_ENABLED=true (tắt để giảm latency), hoặc giảm SQL_ANALYTICS_MONTHS.</p>
<p><strong>Memory issues</strong>: Tăng RAM allocation cho Docker containers.</p>
<hr>
<div align="center">
<p><strong>Last Updated</strong>: 2026-07-24</p>
</div>
</section>