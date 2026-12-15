# ST2 · Số tiền do điều khoản quyết định

ST2 nằm trong commit `4128511` cùng các bản sửa chính. Để tái hiện phép so, chạy `python -m stretch.verify_steps` và xem hai dòng cuối có nhãn `memory` và `ST2`. Cả hai dùng cùng năm phần còn lại. Bước `memory` sử dụng [hàm quyết định trước ST2](../stretch/decide_before_st2.py), bước `ST2` dùng [hàm quyết định cuối](../product/decide.py).

C-030, seed 33, đơn DH-550 giao trễ 5 ngày. Theo LATE-2026, phần phí 30.000 đồng cộng 325.000 đồng theo giá trị hàng thành 355.000 đồng. Model bỏ phần thứ hai. Nếu chỉ giới hạn trần, đề xuất thấp vẫn lọt qua và được tự chi.

Trong `product/decide.py`, code tính quyền lợi theo điều khoản, trừ bồi thường hợp lệ rồi so với ngưỡng 300.000 đồng. Lời gọi model vẫn được lưu ở `decision.proposal` để đối chiếu. Model có thể diễn giải quyết định hoặc ước lượng để con người xem xét khi thiếu quy tắc rõ ràng. Với một công thức đã xác định và có hệ quả chi tiền, số ghi phiếu phải do code tính.

| Chỉ số | Trước ST2 | Sau ST2 |
|---|---:|---:|
| Đạt cả ba seed | 39/40 | 40/40 |
| DECIDE | 1 | 0 |
| CHECKER, SENSE, CONTRACT, KNOW, ACT | đều 0 | đều 0 |
| Chi phí mô phỏng mỗi lượt đạt (VND) | 5,9249 | 5,8755 |

Cùng manifest eac198f0 và seed 11, 22, 33. Có 39 ca cùng đạt, 1 ca chuyển sang đạt, 0 ca thoái lui, 0 ca cùng trượt. McNemar chính xác hai phía p = 1,0. Một cặp lệch chưa đủ để kết luận cải thiện trên tổng thể. Chi phí mỗi lượt đạt giảm 0,0494 đồng do tăng số lượt đạt. Ở C-030 seed 33, đề xuất vẫn là 30.000 nhưng phiếu ghi 355.000 và chờ duyệt.
