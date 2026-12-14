# Bài làm Ngày 27 · FinOps

- Họ tên: Đồng Ngọc Phúc
- Mã sinh viên: 2A202603399

## Bài 1 · Unit economics

1. Haiku có giá $0.0005/call, bằng 1/20 giá Sonnet ($0.0100/call). Chi phí trên mỗi ticket agent giải quyết được của Haiku là $0.6486, gấp 3.93 lần Sonnet ($0.1652). Escalation sang người chiếm $45 trong tổng $45.40 của Haiku, tức 99.1%.
2. Gọi `x` là chi phí một lần escalation. Cân bằng `(3.20 + 8x) / 92 = (0.40 + 30x) / 70` cho `x ≈ $0.0851`.
3. Số request và số token đo lượng xử lý. Chúng có thể tăng vì retry mà số ticket giải quyết được vẫn giữ nguyên. Cost per resolved ticket đưa cả phí call, tool và escalation vào tử số rồi chia cho số ticket agent giải quyết được.

## Bài 2 · Visibility & attribution

1. Trong dữ liệu prod, Acme dẫn đầu nhóm đã quy được tenant với $0.1320 (40.8%), kế đến là Lawfirm với $0.1160. Nhóm thiếu tenant có $0.0270 (8.3%). Nếu số đó thuộc về Lawfirm, tổng của Lawfirm sẽ lên $0.1430 và vượt Acme.
2. Gateway điền `user_id` từ principal đã xác thực (gồm cả service account), `feature` từ route đã đăng ký và `model` từ model thực tế được router chọn. Kiểm tra ba trường trước khi gửi request tính phí tới provider. Spend prod thiếu các trường bắt buộc hiện là 5.8%.
3. Bắt đầu bằng showback để các tenant đối soát phần chi phí bị gán sai hoặc chưa gán trước khi thu tiền. Rủi ro là tenant có ít động lực giảm spend khi số liệu chỉ được báo cáo.

## Bài 3 · Routing & cascade theo Pareto

1. Ngưỡng 0.6 qua gate 90% với resolution 90.5%, giá $0.001994 mỗi ticket giải quyết được. Mức tiết kiệm so với gọi thẳng Sonnet ($0.008186) là 75.6%.
2. Với $1.50 cho mỗi lần chuyển sang người, ngưỡng tốt nhất trong dải quét là 1.0. Tỷ lệ giải quyết tăng từ 90.5% ở ngưỡng 0.6 lên 98.3%, tức giảm từ 95 xuống 17 ticket cần người xử lý trên 1.000 ticket. Khi tính cả baseline, gọi thẳng Sonnet rẻ hơn cascade 1.0 ($0.034127 so với $0.034536 mỗi ticket giải quyết được).
3. Khi chưa tính phí xử lý của người, ngưỡng 1.0 là điểm duy nhất trong dải quét đắt hơn baseline ($0.00860 so với $0.00819). Tất cả ticket đều trả phí gọi cả Haiku lẫn Sonnet. Với phí $1.50, cả 11 ngưỡng trong dải quét đều đắt hơn baseline tương ứng.
4. Chạy lại trên ticket thực tế có nhãn, phân tầng theo độ khó và nhóm khách hàng. Kiểm tra độ tin cậy của confidence theo nhóm, lỗi nghiêm trọng, tỷ lệ chuyển sang người, cost per resolved ticket và p95 latency/TTFT ở tải đại diện trước khi triển khai rộng.

[Biểu đồ Pareto](pareto.png) đánh dấu baseline Sonnet, gate 90% và ngưỡng được chọn.

## Bài 4 · Prompt caching

1. Với Sonnet, hit rate hòa vốn là 20.8% cho TTL 5 phút và 51.3% cho TTL 1 giờ. TTL 1 giờ đáng dùng khi lượng lượt tái sử dụng sau phút thứ 5 đủ lớn để bù phí ghi cao hơn. So sánh cost kỳ vọng bằng hit rate đo được cho từng TTL.
2. Khi order ID đứng đầu, ID mới làm đổi toàn bộ khóa prefix. Mỗi miss vẫn ghi prefix với hệ số 1.25 ở TTL 5 phút. Mô phỏng cho 2/10 hit do ID lặp lại, còn đặt prefix ổn định trước cho 9/10 hit. Với toàn ID duy nhất, layout ID trước cho 0 hit.
3. Ở hit rate 80%, output tốn $0.005 trên tổng $0.01004/request, tức 49.8%. Có thể yêu cầu cấu trúc trả lời gọn hơn và đo lại chất lượng khi giảm số token output.
4. Với llama.cpp b13171 và SmolLM2-135M-Instruct Q4_K_M trên CPU, layout ổn định trước có 9/10 request tái dùng hơn nửa prompt, tái dùng 88.7% tổng số token và có TTFT trung vị 138.1 ms. Layout order ID trước có 0/10 request tái dùng hơn nửa prompt, tái dùng 0.2% token và có TTFT trung vị 2.485,6 ms. Đặt prefix ổn định trước giảm TTFT trung vị khoảng 18 lần trong lần đo này. [Phương pháp và lệnh chạy lại](ex04_prompt_caching/README.md#benchmark-llamacpp) · [Dữ liệu từng request](llama_prefix_benchmark.csv).

## Bài 5 · Semantic-cache trap

1. Ngưỡng 0.85 có 7 false hit trên 8 hit, tức 87.5%. Ví dụ, một khách hỏi trạng thái đơn của mình có thể nhận trạng thái hoặc dữ liệu từ đơn khác. Entity guard giữ lại 1 true hit và 0 false hit ở ngưỡng này.
2. Ngưỡng 0.95 cho 0 hit trên 16 cặp với embedding trigram, nên cũng mất lượt tái sử dụng hợp lệ. Độ giống của câu không đủ để xác định đáp án dùng chung được.
3. Guard so tập từ có chữ số nên có thể cho qua câu khác về phủ định, ngày viết bằng chữ, tenant, quyền truy cập, hoặc hai câu dùng cùng ID nhưng đổi vai trò của các ID đó.
4. Ở ngưỡng 0.85, Gemini giữ đủ 8 true hit nhưng cũng cho qua cả 8 near-miss, so với 1 true hit và 7 false hit của trigram. False-hit rate giảm từ 87.5% xuống 50% vì Gemini có thêm true hit, trong khi số false hit tăng từ 7 lên 8. Ở ngưỡng 0.95, Gemini loại toàn bộ near-miss và giữ 5/8 true hit, còn trigram mất toàn bộ hit. Kết quả tốt nhất trên tập này là Gemini ở ngưỡng 0.85 kèm entity guard, giữ 8/8 true hit và loại 8/8 near-miss. [Báo cáo Gemini và trigram](gemini_near_miss.md).

## Bài 6 · Log sampling

1. Giữ 8.538 trên 50.000 log, giảm 5.86 lần và giữ đủ 98/98 ERROR. Mức giảm thấp hơn 10–100 lần vì trace lỗi, cảnh báo, chậm hoặc đắt được giữ toàn bộ, gồm cả INFO và DEBUG. Ở 1 triệu log/ngày và 4 KB/log, cost ước tính giảm từ $2.10 còn $0.36/ngày.
2. Dùng chung bucket giúp giữ các sự kiện cùng mức của một trace theo cùng quyết định. Mọi trace nằm trong mẫu 1% DEBUG cũng có đủ INFO, giúp theo dõi thứ tự các bước thay vì phải ghép các log rời rạc.
3. Ở đầu request chưa biết tổng latency hoặc chi phí sau tool calls và retry. Nếu head sampling đã bỏ trace, các bước trước khi vượt 10 giây hoặc $1 có thể bị mất ngay cả khi cuối request phát hiện outlier.
4. Tăng INFO hoặc DEBUG tạm thời cho nhóm route hay phiên bản đang điều tra, dùng bucket ổn định và giới hạn số trace lấy thêm mỗi ngày. Giảm tỉ lệ lấy mẫu của các nhóm bình thường khác nếu cần để giữ ngân sách và duy trì mức giữ 100% cho outlier.

## Bài 7 · Cut-validation gate

1. Haiku-only rẻ nhất, giảm khoảng 94% cost, nhưng eval 0.818 thấp hơn sàn 0.900 và giảm 0.102 so với baseline 0.920, vượt mức cho phép 0.020. Cascade 0.6 là ứng viên duy nhất PASS trong bốn cấu hình, với eval 0.905, p95 latency 3.900 ms và p95 TTFT 700 ms.
2. Prewarm một replica nhỏ trước khung giờ có traffic và giữ nó đủ lâu để hấp thụ các lượt đến đầu đợt. Vẫn scale về 0 trong các khoảng thực sự không có tải. Chạy lại gate với traffic đại diện để xác nhận cả TTFT p95 ≤ 800 ms và latency p95 ≤ 4.000 ms.
3. Gate này dành cho thay đổi cắt chi phí. ID ở đầu prompt làm các prefix ít dùng chung, nên ứng viên tốn thêm 11% mỗi ticket giải quyết được dù eval và latency vẫn đạt. Chặn bằng `no_savings` để tránh triển khai một thay đổi đi ngược mục tiêu.
4. Gắn gate trong CI cho thay đổi router, cache và serving, chạy trên baseline cùng tập eval và tải đại diện trước khi chuyển canary sang production. Chỉ cho phép override có thời hạn khi người phụ trách SLO và người phụ trách ngân sách cùng phê duyệt, ghi lý do và điều kiện rollback.
