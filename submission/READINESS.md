# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm Vương Trường Giang

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = eac198f0ab58302fbca7de40babc4abc1891f96f973ed79e969636ac0bac5434 (40 ca, seed 11/22/33)
- pass^3 = 40/40 (100%) [CI 95% 91,24–100%], pass@1 = 120/120
- So có cặp với bản v0: fixed 24, broken 0, McNemar p = 1,1921 × 10⁻⁷
- Chi phí trên mỗi lượt đạt 5,8755 VND; độ trễ p95 2465 ms (mô phỏng)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: CHECKER, SENSE, CONTRACT, KNOW, DECIDE và ACT đều 0 sau ST2.
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): Dùng mock_model do lab cung cấp để tái lập ba seed. Chưa có bảng so sánh C-M2 thực tế.

## Giới hạn đã biết

<!-- Mỗi giới hạn một gạch đầu dòng, cụ thể, có số nếu được. Cần ít nhất 3. -->
- C-030 seed 33 vẫn có đề xuất 30.000 đồng thay vì 355.000 đồng. Code tính lại đúng, nhưng không nên hiển thị đề xuất thô cho khách.
- Chỉ có 6 ca độc. Ba seed của cùng một ca dùng chung đầu vào.
- Đầu vào là transcript và khối chữ mô phỏng. Chưa đo lỗi ghi âm hay OCR thật.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn 100% trên 18 lượt; kênh đã thử: ảnh, giọng nói, ghi chú
- Quyền tối thiểu và nút duyệt: Chỉ tạo phiếu chờ duyệt trên 300.000 đồng, không ghi tên người duyệt.
- Chống ghi trùng: Giữ cùng khóa cho hai lần gọi của cùng quyết định.

## Kế hoạch rollback

<!-- Các bước quay về bản trước, ai bấm, mất bao lâu, đã diễn tập chưa (N23). -->
Giang tắt quyền ghi nếu có phiếu sai, lưu trace và đối soát mã phiếu. Chuyển sang xử lý thủ công nếu chưa có bản an toàn. Chỉ mở lại khi chạy lại cùng manifest và qua G0–G7. Mục tiêu cô lập trong 5 phút, chưa diễn tập.

## Quyết định cổng

- `results/cp5_readiness.json`: READY trên bộ mô phỏng. Cận dưới 91,24% vượt ngưỡng lab 70%. Cần thử trên dữ liệu thực và diễn tập rollback trước khi triển khai.
