# Phân tích và thiết kế GrabFood Combo Advisor CLI

## 1. Dữ liệu, input/output và luồng chương trình

Mỗi món có dạng `[mã, tên, giá]`. Một combo là một tập con không rỗng của thực đơn; mỗi món được chọn tối đa một lần và tổng giá không vượt ngân sách.

| Chức năng | Input | Output bình thường | Bẫy và xử lý |
|---|---|---|---|
| Xem thực đơn | Không có | In từng mã, tên và giá | Thực đơn được duyệt tuần tự, không sửa dữ liệu |
| Gợi ý combo | Ngân sách | Combo có tổng lớn nhất; cùng tổng ưu tiên ít món, rồi món đứng trước | Không có món vừa ngân sách: in đúng thông báo; ngân sách sai: báo lỗi |
| Đếm combo | Chọn giải pháp, ngân sách | In số combo không rỗng | Giải pháp phụ sai; ngân sách ngoài 10.000–2.000.000 hoặc không nguyên |
| Đo | Không có input | Bảng đo cho 16, 18, 20 món | Hai hàm đếm cho cùng kết quả |
| Thoát | Không có | In lời chào kết thúc | Kết thúc vòng lặp menu |

Luồng chính: tạo thực đơn mẫu, in menu; lựa chọn 1 in món; lựa chọn 2 đọc và kiểm tra ngân sách rồi gọi `best_combo`; lựa chọn 3 chọn một bộ đếm rồi gọi với dãy giá; lựa chọn 4 gọi `benchmark`; lựa chọn 5 dừng. Lỗi dữ liệu chỉ được in ra, chương trình quay lại menu.

## 2. Hai giải pháp đếm combo

### Giải pháp 1: duyệt toàn bộ cây chọn/không chọn

Với mỗi món có hai nhánh: bỏ món hoặc lấy món. Với ba món, cây có các lá tương ứng:

```text
count(0, 0)
├── bỏ món 1
│   ├── bỏ món 2
│   │   ├── bỏ món 3 -> tập rỗng
│   │   └── lấy món 3
│   └── lấy món 2
│       ├── bỏ món 3
│       └── lấy món 3
└── lấy món 1
    ├── bỏ món 2
    │   ├── bỏ món 3
    │   └── lấy món 3
    └── lấy món 2
        ├── bỏ món 3
        └── lấy món 3
```

Có `2^n` tập được xét với n món; sau đó trừ tập rỗng. Cài đặt vẫn đi xuống cả nhánh có tổng vượt ngân sách, nên đúng nhưng chậm khi n lớn.

Mã giả:

```text
đếm(i, tổng):
    nếu hết món: trả 1 nếu 0 < tổng <= ngân sách, ngược lại 0
    trả đếm(i+1, tổng) + đếm(i+1, tổng + giá[i])
```

### Giải pháp 2: đệ quy có nhớ

Trạng thái chỉ phụ thuộc vào `(i, ngân sách còn lại)`. Nếu trạng thái đã được tính, trả kết quả trong `memo`, không tính lại toàn bộ cây con. Nếu giá món lớn hơn ngân sách còn lại, nhánh lấy món được bỏ qua vì tất cả giá đều dương và thêm món chỉ làm tổng lớn hơn.

```text
đếm(i, còn_lại):
    nếu trạng thái đã có trong memo: trả memo[(i, còn_lại)]
    nếu hết món: trả 1       # tính cả tập rỗng ở trạng thái này
    kết quả = đếm(i+1, còn_lại)
    nếu giá[i] <= còn_lại:
        kết quả += đếm(i+1, còn_lại - giá[i])
    lưu và trả kết quả
trả đếm(0, ngân_sách) - 1
```

Giải pháp 2 không bỏ sót combo: mọi combo hợp lệ tương ứng với một chuỗi quyết định lấy/bỏ; các nhánh bị bỏ chỉ là nhánh chắc chắn vượt ngân sách. Các trạng thái giống nhau có cùng kết quả nên việc dùng lại kết quả là an toàn. List giá gốc không bị sắp xếp hay sửa.

## 3. `best_combo`

Hàm duyệt đệ quy theo chỉ số, giữ danh sách món đang chọn. Khi tới cuối, ứng viên có tổng dương được so sánh theo ba khóa: tổng lớn hơn, số món ít hơn, rồi thứ tự duyệt theo thực đơn. Nhánh lấy món được thăm trước nên khi hai ứng viên còn hòa, ứng viên có món đứng trước được giữ lại.

## 4. Đo và so sánh

Đo bằng `timeit`, ngân sách 150.000đ, mỗi kích thước chạy một lần trên máy hiện tại:

| Số món | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---:|---:|---:|
| 16 | 10.775 | 0.352 |
| 18 | 44.397 | 0.457 |
| 20 | 185.912 | 0.548 |

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Ý tưởng | Duyệt toàn bộ tập con | Đệ quy theo trạng thái có nhớ |
| Tốc độ | `O(2^n)` | Tối đa phụ thuộc số trạng thái `(n, ngân sách còn lại)` |
| Bộ nhớ | `O(n)` ngăn xếp | `O(n)` ngăn xếp và bộ nhớ memo |
| Dễ kiểm chứng | Rất trực tiếp | Cần hiểu trạng thái và memo |
| Thực đơn lớn | Không phù hợp | Chạy thực đơn 40 món trong giới hạn yêu cầu |

Chọn giải pháp 2 cho dữ liệu thật vì tránh tính lặp lại và bỏ nhánh chắc chắn vượt ngân sách; giữ giải pháp 1 để minh họa cách duyệt đầy đủ và đối chiếu kết quả trên thực đơn nhỏ. Kết quả thời gian phụ thuộc máy, nhưng xu hướng tăng theo cấp số nhân của giải pháp 1 và tăng chậm của giải pháp 2 là ổn định.
