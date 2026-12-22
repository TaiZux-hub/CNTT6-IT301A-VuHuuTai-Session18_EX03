# PHÂN TÍCH — Galaxy Showtimes CLI

## 1. Mô hình dữ liệu và quy tắc

Mỗi suất chiếu là `[mã suất, tên phim, giờ HH:MM, số ghế trống]`.
- Mã suất được bỏ khoảng trắng hai đầu và chuyển thành chữ hoa; tìm suất không phân biệt hoa thường.
- Giờ phải đúng dạng `HH:MM`, giờ từ 08 đến 23, phút từ 00 đến 59.
- Số ghế trống là số nguyên từ 0 đến 200.
- Xếp theo giờ: giờ tăng dần, cùng giờ thì mã suất tăng dần.
- Xếp theo ghế: số ghế giảm dần, cùng số ghế thì mã suất tăng dần.
- Khi xem, sắp xếp trên bản sao để không làm thay đổi thứ tự nhập trong lịch gốc.

## 2. Input/Output từng chức năng

| Chức năng | Input | Output / tác động |
|---|---|---|
| 1. Xem suất chiếu | Chọn kiểu giờ hoặc ghế | In bản sao đã xếp, ghế bằng 0 in `Hết vé`, cuối danh sách in số lượt Bubble sort. |
| 2. Thêm suất | Mã, tên phim, giờ, số ghế | Hợp lệ: thêm cuối lịch và báo mã; sai: `Lỗi: ...`, lịch không đổi. |
| 3. Đặt vé | Mã suất, số vé | Hợp lệ: trừ số ghế và báo số còn lại; sai: báo lỗi, số ghế không đổi. |
| 4. Thoát | Không có | Kết thúc vòng lặp. |

### Các bẫy dữ liệu

1. **Cùng khóa:** hai suất cùng 42 ghế thì mã `S1` đứng trước `S5`. Tương tự, cùng giờ thì mã nhỏ hơn đứng trước.
2. **Dừng sớm:** lịch đã xếp vẫn cần chạy lượt đầu để xác nhận không có cặp nào phải đổi chỗ; cờ `swapped` vẫn là False và thuật toán dừng sau đúng 1 lượt. Một cặp kề nhau bị đảo cần lượt đầu đổi chỗ, lượt thứ hai xác nhận đã xếp, tổng 2 lượt.
3. **Giờ sai:** `07:59`, `24:00`, `9:15`, `09:60`, `09-15`, chữ đều bị từ chối với thông báo giờ không hợp lệ.
4. **Đặt vé:** số vé 0, 11 hoặc không phải số nguyên đều bị từ chối; đặt quá số ghế báo `Suất <mã> chỉ còn <k> ghế`; mã không tồn tại báo `Không có suất <mã>`. Các lỗi không làm thay đổi ghế.
5. **Không sửa lịch gốc:** `sort_shows` tạo bản sao từng suất trước khi sắp xếp. Xem theo giờ rồi theo ghế không làm đổi thứ tự nhập ban đầu.

## 3. Hàm xác định suất đứng trước

- Chế độ `gio`: suất A đứng trước B nếu `(A.giờ, A.mã) <= (B.giờ, B.mã)`.
- Chế độ `ghe`: suất A đứng trước B nếu `(-A.ghế, A.mã) <= (-B.ghế, B.mã)`. Dấu âm giúp số ghế lớn hơn có khóa nhỏ hơn.
- Trong Bubble sort, nếu phần tử bên trái không đứng trước phần tử bên phải thì đổi chỗ hai phần tử kề nhau.

## 4. Bubble sort có cờ dừng sớm

Mã giả:

```text
result = bản sao của shows
passes = 0
for end từ n-1 giảm đến 1:
    swapped = False
    passes = passes + 1
    for i từ 0 đến end-1:
        nếu result[i+1] cần đứng trước result[i]:
            đổi chỗ hai phần tử
            swapped = True
    nếu swapped == False:
        break
trả result, passes
```

Lưu đồ:

```mermaid
flowchart TD
    A([Bắt đầu]) --> B[Chép lịch gốc]
    B --> C[passes = 0; end = n - 1]
    C --> D{end >= 1?}
    D -- Không --> Z([Trả list mới và số lượt])
    D -- Có --> E[swapped = False; passes tăng 1; i = 0]
    E --> F{i < end?}
    F -- Có --> G{Phần tử phải cần đứng trước trái?}
    G -- Có --> H[Đổi chỗ; swapped = True]
    G -- Không --> I[Tăng i]
    H --> I
    I --> F
    F -- Không --> J{swapped == False?}
    J -- Có --> Z
    J -- Không --> K[Giảm end]
    K --> D
```

## 5. Chạy tay Bubble sort theo giờ với 5 suất mẫu

Thứ tự ban đầu theo giờ:

`[S1 19:30, S2 09:15, S3 14:00, S4 10:45, S5 21:50]`

**Lượt 1:** quét các cặp kề nhau từ trái sang phải.
- S1 và S2: đổi chỗ.
- S1 và S3: đổi chỗ.
- S1 và S4: đổi chỗ.
- S1 và S5: không đổi.

Kết quả: `[S2 09:15, S3 14:00, S4 10:45, S1 19:30, S5 21:50]`; cờ `swapped = True`.

**Lượt 2:**
- S2 và S3: không đổi.
- S3 và S4: đổi chỗ.
- S3 và S1: không đổi.

Kết quả: `[S2 09:15, S4 10:45, S3 14:00, S1 19:30, S5 21:50]`; cờ `swapped = True`.

**Lượt 3:**
- S2 và S4: không đổi.
- S4 và S3: không đổi.
- S3 và S1: không đổi.

Kết quả giữ nguyên: `[S2 09:15, S4 10:45, S3 14:00, S1 19:30, S5 21:50]`; cờ `swapped = False`. Thuật toán dừng, in `(xếp xong sau 3 lượt)`.

Lượt cuối không đổi chỗ vẫn cần chạy vì sau lượt 2, cờ vẫn là True; thuật toán chưa có bằng chứng toàn bộ danh sách đã đúng thứ tự. Lượt 3 kiểm tra các cặp còn lại và xác nhận không cần đổi chỗ.

## 6. Luồng chương trình

1. Khởi tạo lịch bằng `make_shows()`.
2. Hiện menu chính và đọc lựa chọn.
3. Chọn xem: hiện menu phụ, xác định `gio` hoặc `ghe`, gọi `sort_shows`, in bản sao và số lượt.
4. Chọn thêm: nhận dữ liệu, gọi `add_show`, bắt `ValueError` và in `Lỗi: ...`.
5. Chọn đặt vé: nhận mã và số vé, gọi `book`, bắt `ValueError`.
6. Chọn thoát: dừng vòng lặp. Lựa chọn không hợp lệ báo lỗi và quay lại menu.
