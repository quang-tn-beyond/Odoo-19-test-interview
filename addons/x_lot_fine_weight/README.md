# Khối lượng tinh trên lô hàng

Module `x_lot_fine_weight` bổ sung khối lượng tịnh, hàm lượng và khối lượng tinh cho lô/serial. Khối lượng tinh được tính tự động từ khối lượng tịnh và hàm lượng.

## Cài đặt và chạy (Windows)

Yêu cầu Python tương thích Odoo 19 Community, PostgreSQL đang chạy và Git.

1. Clone project, mở PowerShell tại thư mục gốc Odoo.
2. Tạo môi trường Python và cài dependencies:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   ```

3. Trong PostgreSQL, dùng một role có quyền `CREATEDB`. Nếu chưa có role, tạo bằng pgAdmin:

   ```sql
   CREATE ROLE odoo WITH LOGIN CREATEDB PASSWORD 'your-local-password';
   ```

4. Sao chép `odoo.conf.example` thành `odoo.conf` ở thư mục gốc. Cập nhật `db_user`/`db_password` theo role PostgreSQL cục bộ. Không commit file `odoo.conf`.
5. Tạo database sạch, không demo:

   ```powershell
   & .\.venv\Scripts\python.exe scripts\bootstrap_clean_database.py --database x_lot_fine_weight_project_20261222
   ```

   Script cài Odoo Base, `stock`, module này và dependencies cần thiết. Script từ chối ghi đè database đã tồn tại. Odoo vẫn tạo các bản ghi hệ thống mặc định; không có dữ liệu demo hay giao dịch nghiệp vụ. Database được tạo trên máy chạy script, không nằm trong Git.
6. Khởi động Odoo từ thư mục gốc:

   ```powershell
   & .\.venv\Scripts\python.exe odoo-bin -c odoo.conf -d x_lot_fine_weight_project_20261222
   ```

   Mở `http://localhost:8069` trên trình duyệt. Dừng server bằng `Ctrl+C`.

## Kiểm thử tự động

Chạy trên database đã cài module:

```powershell
$db='x_lot_fine_weight_project_20261222'
$log=Join-Path $env:TEMP 'odoo-project-bootstrap-tests.log'
& .\.venv\Scripts\python.exe odoo-bin -c odoo.conf -d $db -u x_lot_fine_weight --test-enable --test-tags /x_lot_fine_weight --stop-after-init --logfile $log
```

Lệnh trên đã chạy thành công: **4 test, 0 failed, 0 errors**.
Fixture tạo sản phẩm theo cách Odoo 19: `is_storable=True`, `tracking='lot'`.

| Test | Nội dung | Kết quả mong đợi và thực tế |
|---|---|---|
| `test_fine_weight_formula_boundaries_and_recompute` | 100g × 75% = 75g; hàm lượng 0 cho kết quả 0; hàm lượng 100 cho kết quả bằng khối lượng tịnh; đổi hàm lượng thì tính lại. | Đạt |
| `test_invalid_purity_is_rejected_on_create_and_write` | Tạo/sửa với hàm lượng 100.01 hoặc -1. | Cả hai bị chặn bằng `ValidationError`; test đạt |
| `test_negative_net_weight_is_rejected_on_create_and_write` | Tạo/sửa với khối lượng tịnh -1. | Bị chặn bằng `ValidationError`; test đạt |
| `test_purity_access_requires_manager_group` | Người dùng kho sửa khối lượng tịnh và thử sửa hàm lượng; người thuộc nhóm quản lý sửa hàm lượng. | Khối lượng tịnh và thao tác của quản lý thành công; sửa hàm lượng của người dùng thường bị chặn; test đạt |

Để xác nhận test phát hiện lỗi công thức, trong COMMIT 6 đã tạm đổi phép chia trong compute từ `/100` thành `/10`. Test công thức thất bại như mong đợi (`750.0` thay vì `75.0`). Sau khi khôi phục `/100`, chạy lại toàn bộ: **4/4 test đạt**. Thay đổi mutation chỉ dùng để kiểm chứng và không được giữ trong mã nguồn.
