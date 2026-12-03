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
