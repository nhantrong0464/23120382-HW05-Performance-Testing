# Hardware & môi trường test

> Đọc tự động bằng PowerShell (`Get-CimInstance Win32_Processor / Win32_OperatingSystem / Win32_DiskDrive`, `Get-PhysicalDisk`) ngày 2026-11-27.
> **dxdiag:** [`DxDiag.txt`](DxDiag.txt) (xuất 2026-11-27 19:20:36): Machine name `DESKTOP-H61AH5R`, Ryzen 7 7840H (16 CPUs), 16384 MB RAM (15554 MB khả dụng), Windows 11 Pro build 22631, model 82Y9, **khớp với bảng dưới**.
> **Còn thiếu (sinh viên):** ảnh chụp cửa sổ dxdiag; đối chiếu hostname với các bài HW trước.

| Hạng mục | Giá trị |
|---|---|
| Hostname | `DESKTOP-H61AH5R` (⚠ phải trùng hostname ở HW trước) |
| Model máy | 82Y9 (Lenovo) |
| OS | Windows 11 Pro 10.0.22631 |
| CPU | AMD Ryzen 7 7840H w/ Radeon 780M Graphics, **8 nhân / 16 luồng**, 3,8 GHz (base) |
| RAM | **15,2 GB** khả dụng cho hệ điều hành. Lúc đo **chỉ còn 0,6 GB trống** |
| Ổ đĩa | UMIS RPEYJ1T24MKN2QWY, **NVMe SSD**, 954 GB (chứa `database.sqlite`) |
| Node.js | v22.23.2 |
| Java | OpenJDK 17.0.18 |
| JMeter | *chưa cài / chưa có trong PATH* |
| SUT | Backend EShop `node server.js` (PID 10172 lúc đo, ~75 MB), SQLite file `backend/database.sqlite` |
| Bố trí | JMeter và SUT **chạy chung một máy** (localhost) |

## Tiến trình chiếm RAM lúc đo (cần đóng trước khi chạy test)

| Tiến trình | RAM |
|---|---|
| VS Code (25 tiến trình) | ~2,3 GB |
| Chrome | ~1,8 GB |
| node (15 tiến trình, gồm cả các project khác) | ~1,5 GB |
| WSL (`vmmemWSL`) | ~1,45 GB |
| Zalo / Slack / Discord | ~0,9 GB |
