# 16 — Phân tích nguyên nhân gốc và sửa lỗi gán nhãn clustering

## Triệu chứng

Runtime health của clustering báo snapshot `2026-12-03-1135`, 167 technology có nhãn, 117 công nghệ nằm trong 12 clusters và 50 noise. Tuy vậy, `/clusters?is_coherent=true` trả mảng rỗng; UI mặc định gọi đúng bộ lọc này và hiển thị “Không tìm thấy cụm nào phù hợp”.

## Truy nguyên qua các lớp

1. **UI:** `ClusterDashboard` gọi `getClusters(true)` khi “Hiện cả cụm chưa mạch lạc” đang tắt.
2. **Spring API:** truyền nguyên query parameter `is_coherent=true` tới Python clustering service. Kết quả rỗng không do mapping list hoặc React rendering.
3. **Python API:** lọc nhãn dựa trên `info["is_coherent"]`; `GET /clusters?is_coherent=false` trả 12 records, trong khi `true` trả 0.
4. **Artifact MinIO:** cả 12 records có `label=UNLABELED`, `confidence=0`, `is_coherent=false`; `description` lưu provider error cụ thể.
5. **Provider:** lỗi là HTTP 404 `model_not_found` cho `llama-3.3-70b-versatile`. Đây là cấu hình model đã không còn sử dụng được với key/provider tại runtime; không phải lỗi thuật toán clustering, bộ lọc UI hay dữ liệu quan hệ.

## Sửa lỗi

- Cập nhật `labeling.groq_model` trong `services/ml-clustering/params.yaml` và default Pydantic tại `conf/config.py` thành `openai/gpt-oss-120b`.
- Xác nhận Groq Models API đánh dấu model active và một completion với `response_format=json_object` trả JSON hợp lệ.
- Siết validator để bắt buộc `is_coherent` là JSON boolean và yêu cầu `coherence_reason`; trước đây trường coherence thiếu có thể bị mặc định thành `true`, còn chuỗi `"false"` cũng bị Python ép thành `true`.
- Thêm `scripts/relabel_served_snapshot.py` để chạy lại labeling cho artifact membership đang phục vụ. Script từ chối chạy nếu tag thay đổi, không có members hoặc model output thiếu kiểu/nhãn bắt buộc; chỉ publish khi đủ toàn bộ 12 nhãn.
- Publish JSON labels mới lên MinIO và ghi cùng nội dung vào persistent cache của AppStore. Sau đó recreate clustering để nạp artifact; kiểm tra Spring API và UI.

Đây là relabel-only trên snapshot membership hiện có. Không thay đổi `best_labels.parquet`, cluster membership, noise assignment hoặc Neo4j `BELONGS_TO`.

## Kết quả sau sửa

| Kiểm tra | Kết quả |
|---|---:|
| Snapshot đang phục vụ | `2026-12-03-1135` |
| Công nghệ trong snapshot | 167 |
| Thuộc cụm / noise | 117 / 50 |
| Tổng cụm có nhãn | 12 |
| `is_coherent=true` từ labeling LLM | 9 |
| Mixed/Noise (`is_coherent=false`) | 3 |
| `UNLABELED` | 0 |
| Spring API `is_coherent=true` | 9 records |
| Spring API `is_coherent=false` | 3 records |
| Spring API không lọc | 12 records |
| UI mặc định | Hiển thị 9 thẻ |

`is_coherent` ở đây là phân loại do LLM tạo dựa trên các tên công nghệ mẫu của cluster. Không có chuyên gia miền chấm độc lập; không được diễn giải 9 là số cụm đã chứng minh coherence khoa học. Các cluster còn lại hiện được gắn nhãn Mixed/Noise và được giữ lại trong bộ lọc “Hiện cả cụm chưa mạch lạc”.

## Pipeline retrain bị gián đoạn

Sau khi cập nhật model, một full retrain thử được trigger với tag tạm `2026-12-03-1220`. Pipeline bắt đầu stage extraction rồi feature generation, nhưng Docker Desktop backend mất kết nối tới Linux engine (`192.168.65.7:2376: no route to host`); health/API và Docker API cùng timeout. WSL distribution được khởi động lại và các container lên lại, nhưng background retrain đã bị kết thúc trước labeling/publish. Snapshot latest vẫn là `2026-12-03-1135`; tag thử chưa được publish.

Để giảm phạm vi tính toán sau khi xác định root cause, phương án cuối chạy riêng labeling trên snapshot đang phục vụ. Không kết luận từ full retrain thử rằng stage labeling hoặc model đã hoàn tất; bằng chứng fix là artifact relabel, API response và screenshot UI sau khi nạp lại.

## Phòng ngừa tái diễn

- Giữ `groq_model` tường minh trong DVC params để artifact run ghi lại provider/model.
- Trước retrain, kiểm tra model availability và JSON output với schema đủ trường.
- Phân biệt lỗi labeling với chất lượng membership: API health cần báo cả `n_labeled`, `n_unlabeled`, `n_coherent` và `label_model`.
- Cho phép serving giữ snapshot hiện tại khi relabel thất bại; không publish nhãn `UNLABELED` như thể pipeline nhãn thành công.
- Cân nhắc retry có điều kiện: retry lỗi transient/429/5xx; fail nhanh lỗi cấu hình 4xx cố định như 404.
