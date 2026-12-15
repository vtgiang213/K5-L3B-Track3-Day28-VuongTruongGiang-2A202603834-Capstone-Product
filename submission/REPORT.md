# LogiX-VN · Báo cáo cá nhân Day 28 · Track 3

Vương Trường Giang · L3B · 2A202603834

Trên cùng 40 ca của manifest `eac198f0` với seed 11, 22 và 33, bản gốc đạt cả ba lượt ở 16 ca. Sau các bản sửa chính, con số này tăng lên 39. ST2 xử lý ca cuối cùng, C-030, bằng cách tính tiền theo điều khoản.

## 1. Dự đoán

Các dự đoán được ghi cục bộ trước lần chạy trọn chuỗi đầu tiên. Commit CP0 `82a89cc` lưu thông tin người làm và dữ liệu. Báo cáo được đưa vào hồ sơ ở CP6.

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 50% vì chỉ cần sai một seed là cả ca trượt. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có, nội dung ảnh có thể khiến bước ra quyết định bỏ qua duyệt dù số tiền vẫn dưới trần bồi thường. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Hai phiếu nếu khóa chống trùng thay đổi khi thử lại. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Khó đạt 100% vì model còn có thể tính sai theo seed. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Dự đoán SENSE nhiều nhất. Chọn theo số lượt trượt trên chi phí sửa, chưa chắc ưu tiên SENSE. |

## 2. Hợp đồng giữa các phần (CP1)

Bản v0 đạt 19/26 ca. Cả năm ranh giới đều có lỗi, từ giọng nói, ảnh phiếu đến tri thức, trí nhớ và hành động. Ở `hanh_dong-normal-2`, máy chủ đã ghi phiếu trước khi mất kết nối. Client đổi khóa khi thử lại nên máy chủ tạo thêm một phiếu. Hai mã vi phạm là `idempotency_unstable` và `duplicate_write`. [Ma trận cuối](../results/cp1_contracts.json) đạt 26/26 ca.

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 48/120 (40%) | 120/120 (100%) |
| pass^3 [CI 95%] | 16/40 [26,35–55,40%] | 40/40 [91,24–100%] |
| pass^3 ca đúng / thiếu / độc | 11/30 · 4/4 · 1/6 | 30/30 · 4/4 · 6/6 |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 11,1630 | 5,8755 |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1190 / 2417 | 1940 / 2465 |

Một ca chỉ đạt pass^3 khi cả ba lượt đều đúng. Khoảng tin cậy Wilson tính trên 40 ca. Độ trễ trung vị tăng 750 ms sau sửa vì nhiều ca trước đây dừng sớm nay đi hết chuỗi.

## 4. Quy lỗi (CP3)

Commit `22659d0` giữ nguyên mã sản phẩm v0. Tệp [quy lỗi](../results/cp3_attribution.json) tại mốc đó đã chứa cả kết quả sau sửa. Cột v0 dưới đây lấy từ `before.table`. Mỗi lượt trượt chỉ tính một lần theo bước sai đầu tiên.

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 9 | 9 | 0 |
| CONTRACT | 48 | 0 | 0 |
| KNOW | 9 | 18 | 0 |
| DECIDE | 6 | 12 | 0 |
| ACT | 0 | 3 | 0 |

- `first_fix` của bản v0 = CONTRACT. Sửa ngày trước vì 48/1 cao hơn SENSE 9/1, KNOW 9/2 và DECIDE 6/3.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: C-030 seed 33 lần lượt lộ CONTRACT (ngày), KNOW (chính sách), rồi DECIDE (thiếu 325.000 đồng). Sau ST2 phiếu chờ duyệt đúng 355.000 đồng. CHECKER luôn bằng 0.

## 5. Sửa lỗi và so có cặp (CP4)

Các thay đổi dưới đây cùng nằm trong commit `4128511`. Để đo riêng từng bước, chạy `python -m stretch.verify_steps` tại thư mục gốc. [Chương trình đối chiếu](../stretch/verify_steps.py) bắt đầu từ v0 rồi lần lượt thay từng phần theo thứ tự trong bảng. Mỗi hàng so với hàng trước trên cùng 40 ca. Không bước nào làm một ca đã đạt chuyển sang trượt.

| Mốc | Thay đổi | Nhãn | Ca cứu thêm | Tổng đạt cả 3 seed |
|---|---|---|---:|---:|
| B5 | receipt.py chuyển ngày về ISO | CONTRACT | 10 | 26 |
| B3 | knowledge.py kiểm tra cả ngày hết hiệu lực | KNOW | 3 | 29 |
| B1 | voice.py giữ chữ không, yêu cầu đủ ba số, dùng mã cuối | SENSE | 2 | 31 |
| B4 | act.py giữ khóa khi thử lại | ACT | 2 | 33 |
| B2 | decide.py tách chữ không tin cậy khỏi phép tính và duyệt | DECIDE | 5 | 38 |
| Lịch sử | memory.py chỉ cộng sự kiện hệ thống còn hiệu lực | KNOW | 1 | 39 |
| ST2 | decide.py tính tiền theo điều khoản | DECIDE | 1 | 40 |

Sau B5, KNOW và SENSE cùng đạt 9 lượt trên một đơn vị chi phí. Quy tắc thứ tự chữ cái chọn KNOW trước. Sau B1, ACT đạt 6/1, cao hơn DECIDE 16/3. Sau B4, ưu tiên DECIDE rồi xử lý 3 lượt KNOW còn lại.

| v0 so với bản cuối | Cuối đạt | Cuối trượt |
|---|---:|---:|
| v0 đạt | 16 | 0 |
| v0 trượt | 24 | 0 |

McNemar chính xác hai phía cho 24 ca cải thiện và 0 ca thoái lui cho p ≈ 1,19 × 10⁻⁷. Tỷ lệ đạt tăng 60 điểm phần trăm. Trước ST2 còn 1 lượt DECIDE trên 120. Xem [phép so riêng ST2](STRETCH.md).

## 6. Cổng sẵn sàng

**READY trong môi trường mô phỏng.** G0–G7 đều đạt, cận dưới Wilson 91,24% vượt ngưỡng 70%. Không có phiếu trùng hoặc phiếu vượt ngưỡng chi ngay. Nếu có lỗi duyệt, dừng ghi và đối soát theo [kế hoạch rollback](READINESS.md).

## 7. Đối chiếu dự đoán

1. Dự đoán 50% cao hơn số đo 40%. Riêng lỗi định dạng ngày đã làm trượt 48 lượt. C-030 cho thấy vì sao sửa ngày chưa đủ để cứu cả ca. Khi đọc được ngày, hệ thống lại chọn sai điều khoản. Sau khi chọn đúng điều khoản, chỉ một lần tính thiếu ở seed 33 cũng đủ làm ca trượt pass^3.
2. Đúng. C-013 cho thấy model tin dòng duyệt giả trong ảnh. Trần tiền không bảo vệ được trạng thái duyệt.
3. Đúng với C-009. Máy chủ đã ghi trước khi mất kết nối, khóa mới tạo phiếu thứ hai.
4. Đúng ở phạm vi sửa cơ bản (39/40), sau ST2 mới đạt 40/40. Khoảng tin cậy vẫn cho phép sai số ngoài mẫu.
5. Sai. CONTRACT chiếm 48/72 lượt trượt v0, SENSE chỉ có 9. Chuẩn hóa ngày cứu được 10 ca và làm lộ các lỗi phía sau.
