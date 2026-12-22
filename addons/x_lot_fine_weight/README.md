# Khối lượng tinh trên lô hàng

Module `x_lot_fine_weight` bổ sung khối lượng tịnh, hàm lượng và khối lượng tinh cho lô/serial. Khối lượng tinh được tính theo công thức `khối lượng tịnh × hàm lượng / 100`; hàm lượng được giới hạn từ 0 đến 100 và khối lượng tịnh không âm.

## Yêu cầu

- Odoo 19 Community và module `stock`.

## Cài đặt

Đưa thư mục module vào `addons_path` của Odoo, cập nhật danh sách ứng dụng, tìm **Khối lượng tinh trên lô hàng** (`x_lot_fine_weight`) và cài đặt. Module phụ thuộc `stock`.

## Kiểm thử

Lệnh dưới đây đã chạy thành công trên cơ sở dữ liệu kiểm thử local `x_lot_fine_weight_commit6_clean_20261222` (module đã được cài):

```powershell
$db='x_lot_fine_weight_commit6_clean_20261222'
$log=Join-Path $env:TEMP 'odoo-commit6-tests-final.log'
& .\.venv\Scripts\python.exe odoo-bin -c odoo.conf -d $db -u x_lot_fine_weight --test-enable --test-tags /x_lot_fine_weight --stop-after-init --logfile $log
```

Kết quả xác nhận: 4 kiểm thử, không lỗi hoặc thất bại.

## Giả định và quyền

- Người dùng kho có thể nhập/sửa khối lượng tịnh. Chỉ thành viên nhóm **Quản lý hàm lượng** có thể nhập/sửa hàm lượng; nhóm này kế thừa quyền người dùng kho.
- Administrator và tài khoản root được thêm vào nhóm quản lý khi cài module. Kiểm tra quyền nhập hàm lượng ở server được bỏ qua trong ngữ cảnh `sudo`; các ràng buộc dữ liệu vẫn được áp dụng qua ORM.
- Khối lượng tinh chỉ đọc, dùng độ chính xác 4 chữ số thập phân. Hàm compute không làm tròn tường minh; field dùng precision khai báo của Odoo. Khối lượng tịnh và hàm lượng chưa nhập có giá trị mặc định 0.
