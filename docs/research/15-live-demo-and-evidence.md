# 15 — Demo localhost và bằng chứng trực quan

## 15.1 Phạm vi ghi nhận

Các ảnh trong mục này được chụp ngày **03-12-2026** từ web app đang chạy tại `localhost:5173`, sau khi đăng nhập bằng tài khoản phát triển do chủ dự án cung cấp. Ảnh chứng minh giao diện và dữ liệu được hiển thị ở lần quan sát; chúng không thay cho benchmark hoặc xác minh mọi bản ghi phía dưới.

Các truy vấn chat được gửi qua giao diện ứng dụng. Vì chat tạo lịch sử hội thoại, thao tác này có ghi một số bản ghi hội thoại vào PostgreSQL. Không có mật khẩu, token, API key, email cá nhân hoặc thông tin hồ sơ người dùng nào được đưa vào ảnh hay báo cáo.

## 15.2 Bằng chứng giao diện

### Dashboard công nghệ

![Dashboard TechRadar VN chụp từ localhost](assets/runtime-dashboard.png)

**Hình 15.1.** Dashboard công nghệ. Giao diện tại thời điểm chụp hiển thị các thẻ công nghệ theo số lượng job và biểu đồ chuỗi thời gian. Các giá trị này là số liệu hiển thị của ứng dụng ở lần chụp, không được diễn giải thành tốc độ tăng trưởng nếu không kiểm tra định nghĩa chỉ số, khoảng thời gian, nguồn và truy vấn phía server.

### Knowledge Graph Explorer

![Graph Explorer TechRadar VN chụp từ localhost](assets/runtime-graph-explorer.png)

**Hình 15.2.** Graph Explorer hiển thị 151 node trong trạng thái lọc mặc định. Hình chụp chứng minh component có thể truy vấn và dựng đồ thị ở giao diện; cách bố trí dạng radial không biểu diễn vị trí địa lý, độ lớn ảnh hưởng nhân quả hoặc chất lượng liên kết.

### Trang phân cụm công nghệ

![Trang phân cụm công nghệ localhost](assets/runtime-clustering.png)

**Hình 15.3.** Sau khi sửa nhãn snapshot đang phục vụ, giao diện hiển thị chín thẻ được LLM đánh giá `is_coherent=true`. Ba cụm được gắn Mixed/Noise và chỉ hiện khi bật bộ lọc “Hiện cả cụm chưa mạch lạc”. Đây là đầu ra gán nhãn tự động, chưa được chuyên gia miền kiểm chứng.

Ảnh trước khi sửa được lưu riêng tại `assets/runtime-clustering-before-fix.png`; khi đó giao diện báo “Không tìm thấy cụm nào phù hợp.”

### Nguyên nhân và sửa lỗi gán nhãn cụm

Artifact snapshot `2026-12-03-1135` có 12 membership clusters nhưng toàn bộ `cluster_labels.json` là `UNLABELED`, `confidence=0`, `is_coherent=false`. Trường `description` của từng cụm chứa lỗi Groq HTTP 404: model `llama-3.3-70b-versatile` không tồn tại hoặc không được cấp quyền. UI gọi `/clustering/clusters?is_coherent=true` theo mặc định; vì vậy giao diện rỗng là hệ quả đúng của metadata lỗi.

Sửa cấu hình model mặc định và `params.yaml` sang `openai/gpt-oss-120b`; xác nhận model đang active qua Groq Models API và một request JSON có `response_format=json_object`. Sau đó chạy riêng bước relabel trên 12 cụm của snapshot đang phục vụ, dùng danh sách thành viên mẫu đã lưu trong artifact; không chạy lại snapshot extraction/feature generation/clustering. Artifact `labels/2026-12-03-1135/cluster_labels.json` được cập nhật trong MinIO và cache phục vụ, rồi clustering service được nạp lại.

Kết quả xác minh sau sửa: 9/12 cluster được LLM đánh giá mạch lạc, 3/12 được giữ Mixed/Noise, không còn `UNLABELED`. Spring API trả 9 kết quả với `is_coherent=true`, 3 với `false`, và 12 khi không lọc; UI hiển thị chín thẻ. Không có sửa đổi membership/cluster assignments trong lần relabel.

Một lần full retrain thử tiếp sau cập nhật model dừng khi Docker Desktop Linux backend mất kết nối mạng nội bộ (`192.168.65.7:2376: no route to host`) lúc pipeline còn ở feature stage. Backend được khởi động lại; snapshot `latest` vẫn là `2026-12-03-1135`. Lần khắc phục cuối dùng relabel-only để tránh lặp lại các bước nặng và giới hạn phạm vi ghi dữ liệu. Artifact thử nghiệm snapshot `2026-12-03-1220` chưa được publish.

### Chat với câu hỏi so sánh React và Vue

![Phiên chat Hybrid Graph RAG với câu hỏi React và Vue](assets/runtime-chat-hybrid-rag.png)

**Hình 15.4.** Phiên chat thực tế qua giao diện. Người dùng hỏi so sánh React và Vue dựa trên nguồn bài viết và quan hệ công nghệ. Hệ thống trả ba nguồn, nêu React xuất hiện trong ba bài và Vue trong một bài, đồng thời cảnh báo không có dữ liệu so sánh hiệu năng, cộng đồng hoặc lương.

Đáp án cũng suy diễn rằng liên kết Vue–Spring Boot là một lựa chọn tốt cho người có kỹ năng Java. Câu này không được hỗ trợ trực tiếp bởi bằng chứng truy xuất trong ảnh. Vì vậy, ví dụ được dùng để minh họa cả khả năng nêu nguồn/giới hạn lẫn rủi ro suy luận vượt quá evidence; không được xem nguyên văn câu trả lời là kết luận nghiên cứu.

## 15.3 Hai truy vấn runtime và cách diễn giải

| Truy vấn | Strategy metadata | Evidence nhận được | Diễn giải thận trọng |
|---|---|---|---|
| So sánh React và Vue theo bài viết và quan hệ công nghệ | `use_graph=true`, expansion depth 2, SQL analytics bật | HTTP 200; 3 bài viết được trả về; câu trả lời hiển thị 3 nguồn | Có thể trình diễn phối hợp truy xuất và tạo câu trả lời. Một số quan hệ graph không liên quan chặt và một khuyến nghị nghề nghiệp vượt quá dữ liệu; cần đánh giá claim-level. |
| Nhu cầu tuyển dụng Python thay đổi thế nào trong sáu tháng gần đây? | `use_graph=true`, expansion depth 1, SQL analytics bật | HTTP 200; `analytics_count=0`; 3 bài viết nguồn nhưng không có chuỗi số liệu tuyển dụng theo tháng | Mô hình đã nói rõ không thể xác định xu hướng tăng/giảm do thiếu số liệu so sánh. Đây là ví dụ hữu ích về abstention tương đối phù hợp, nhưng chưa có tiêu chuẩn chấm độc lập để tuyên bố độ tin cậy tổng quát. |

Một nguồn trong truy vấn Python có ngày **2026-06-29**, nhưng chỉ một bài viết không tạo thành chuỗi tuyển dụng sáu tháng. Các nguồn bổ sung có ngày 2025, nên không hỗ trợ suy luận về khoảng thời gian được hỏi. Bài học thực nghiệm là recency và loại dữ liệu phải được kiểm tra riêng; bài viết xu hướng công nghệ không đồng nghĩa với số liệu job posting.

## 15.4 Phân biệt các loại bằng chứng

1. **Ảnh giao diện:** chứng minh trạng thái giao diện được render và nội dung hiển thị tại thời điểm chụp.
2. **HTTP response:** chứng minh một request cụ thể nhận response thành công và metadata tương ứng.
3. **Strategy metadata:** chứng minh code đã chọn hoặc khai báo nhánh retrieval cho request đó; không tự chứng minh mỗi nhánh đã trả evidence có ích.
4. **Artifact benchmark:** ghi lại kết quả một bộ đánh giá có điều kiện và phiên bản nhất định; không thay thế đánh giá lặp lại trên tập test độc lập.
5. **Source/config:** mô tả hành vi được lập trình; không khẳng định hành vi đó luôn xảy ra trong mọi runtime.

## 15.5 Danh mục ảnh dùng cho báo cáo và slide

- `assets/runtime-dashboard.png` — dashboard tổng quan.
- `assets/runtime-graph-explorer.png` — đồ thị tri thức tương tác.
- `assets/runtime-clustering-before-fix.png` — bằng chứng trạng thái UI trước sửa.
- `assets/runtime-clustering.png` — trang phân cụm sau khi nạp nhãn mới.
- `assets/runtime-chat-hybrid-rag.png` — chat evidence qua UI.
- `assets/ablation-metrics.svg` — biểu đồ metric local proxy từ artifact ngày 24-07-2026.
- `assets/clustering-runtime.svg` — phân bố 167 nhãn snapshot ngày 03-12-2026.

Biểu đồ SVG là hình dựng từ số liệu trong artifact/runtime được mô tả, không phải ảnh chụp màn hình sản phẩm. Các chú thích nguồn và thời điểm phải được giữ lại khi dùng trong slide.
