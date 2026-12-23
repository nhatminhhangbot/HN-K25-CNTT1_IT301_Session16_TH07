# Phân tích và thiết kế: lịch hẹn Vinmec

## 1. Input / Output

| Chức năng                   | Dữ liệu nhập (kiểu)                           | Kết quả in ra khi hợp lệ               | Thông báo trong các bẫy                                                                                                         |
| --------------------------- | --------------------------------------------- | -------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------- | -------------------------------------------------- |
| 1. Xem lịch hẹn             | Lựa chọn `1` (str)                            | Danh sách `<i>. <HH:MM>                | <VMxxxx>` theo thứ tự khám                                                                                                      | Nếu lịch trống: thông báo không có lịch hẹn |
| 2. Thêm lịch hẹn            | `code` (str), `time_text` (str)               | `Đã thêm, đứng thứ <k> trong lịch`     | `Lỗi: Mã hẹn phải có dạng VM và 4 chữ số`; `Lỗi: Mã hẹn đã có: <VMxxxx>`; `Lỗi: Giờ khám phải có dạng HH:MM từ 07:00 đến 17:00` |
| 3. Gọi bệnh nhân tiếp theo  | Lựa chọn `3` (str)                            | `Mời bệnh nhân <VMxxxx> (hẹn <HH:MM>)` | `Lỗi: Không còn lịch hẹn`                                                                                                       |
| 4. Chọn giải pháp           | `which` (`"1"` hoặc `"2"`, str)               | `Đang dùng giải pháp <1                | 2>` (giữ nguyên lịch và mã đã dùng)                                                                                             | `Lỗi: Giải pháp phải là 1 hoặc 2`           |
| 5. Đo so sánh hai giải pháp | Lựa chọn `5` (str); `sizes = (100, 200, 400)` | Bảng `n                                | giải pháp 1 (ms)                                                                                                                | giải pháp 2 (ms)`                           | Không dừng chương trình; xử lý gọn nếu lỗi runtime |
| 6. Thoát                    | Lựa chọn `6` (str)                            | `Tạm biệt!` và kết thúc vòng lặp       | Menu chính sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.`                                                           |

## 2. Luồng chương trình

1. Khởi tạo `schedule = make_schedule(ScheduleV2)` và `current_solution = "2"`.
2. Vào vòng lặp vô hạn:
   - Gọi `show_menu()` để in menu chính.
   - Đọc `choice = input("Chọn chức năng (1-6): ").strip()`.
   - Nếu `choice == "1"`: lấy `items = schedule.snapshot()`, in từng dòng `f"{idx}. {time_text} | {code}"`.
   - Nếu `choice == "2"`: đọc mã hẹn và giờ khám, gọi `pos = schedule.add(code, time_text)`, in `Đã thêm, đứng thứ <pos> trong lịch`; bắt `ValueError` và in `Lỗi: <msg>`.
   - Nếu `choice == "3"`: gọi `time_text, code = schedule.pop_next()`, in `Mời bệnh nhân <code> (hẹn <time_text>)`; bắt `ValueError` và in `Lỗi: <msg>`.
   - Nếu `choice == "4"`: đọc `which = input("Chọn giải pháp (1 hoặc 2): ").strip()`, gọi `schedule = switch(schedule, which)`, cập nhật `current_solution = which`, in `Đang dùng giải pháp <which>`; bắt `ValueError` và in `Lỗi: <msg>`.
   - Nếu `choice == "5"`: gọi `rows = benchmark()`, in tiêu đề và từng hàng `n | ms1 | ms2`.
   - Nếu `choice == "6"`: in `Tạm biệt!` và `break`.
   - Khác: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.`.

## 3. Hai giải pháp: ý tưởng, hình, mã giả

### Giải pháp 1 (`ScheduleV1`)

- **Ý tưởng:** Lưu danh sách các cặp `(giờ, mã)` và tập `used_codes` để chống trùng mã. Mỗi lần thêm `add()`, nối lịch hẹn mới vào cuối danh sách rồi gọi `sort()` để sắp xếp lại toàn bộ lịch theo `(giờ, mã)`.

- **Mã giả `add(code, time_text)`:**

```text
c = check_code(code)
t = check_time(time_text)
Nếu c nằm trong used_codes: báo ValueError("Mã hẹn đã có: " + c)
Thêm (t, c) vào cuối items
Sắp xếp lại toàn bộ items theo (giờ, mã)
Thêm c vào used_codes
Trả về (chỉ số của (t, c) trong items) + 1
```

### Giải pháp 2 (`ScheduleV2`)

- **Ý tưởng:** Giữ `items` luôn có thứ tự tăng dần theo `(giờ, mã)`. Khi thêm `add()`, dùng `bisect_left` để tìm đúng vị trí chèn rồi `insert()` trực tiếp, không dùng `sort()` hay `sorted()`.

- **Mã giả `add(code, time_text)`:**

```text
c = check_code(code)
t = check_time(time_text)
Nếu c nằm trong used_codes: báo ValueError("Mã hẹn đã có: " + c)
pos = bisect_left(items, (t, c))
Chèn (t, c) vào vị trí pos của items
Rhêm c vào used_codes
Trả về pos + 1
```

### Hình lịch sau khi thêm `VM1005` lúc `07:00` vào lịch mẫu

- Trước khi thêm (lịch mẫu):

```text
1. 07:45 | VM1002
2. 08:30 | VM1001
3. 08:30 | VM1004
4. 10:15 | VM1003
```

- Sau khi thêm `VM1005` lúc `07:00` (đứng thứ 1):

```text
1. 07:00 | VM1005
2. 07:45 | VM1002
3. 08:30 | VM1001
4. 08:30 | VM1004
5. 10:15 | VM1003
```

## 4. Số phép so sánh mỗi lần thêm

- **Giải pháp 1 (`ScheduleV1`):** Sắp xếp lại toàn bộ `n` phần tử sau mỗi lần thêm nên số phép so sánh ở lần thêm thứ `k` có bậc khoảng `O(k log k)`. Tổng cộng qua `n` lần thêm có bậc `O(n^2 log n)` (thực tế `list.sort()` dùng Timsort có thể tận dụng một phần dữ liệu đã xếp, nhưng vẫn chậm dần rõ rệt khi `n` lớn).
- **Giải pháp 2 (`ScheduleV2`):** Tìm vị trí chèn bằng tìm kiếm nhị phân (`bisect_left`) chỉ tốn khoảng `ceil(log2(k))` phép so sánh ở lần thêm thứ `k` (tổng cộng `O(n log n)` phép so sánh). Tuy nhiên, thao tác `list.insert()` vẫn dịch chuyển bộ nhớ `O(k)` phần tử, nhưng vẫn đáp ứng tốt mốc `5.000` lịch hẹn dưới 2 giây trong Python.

## 5. So sánh 5 tiêu chí và số đo

| Tiêu chí         | Giải pháp 1                                               | Giải pháp 2                                                         |
| ---------------- | --------------------------------------------------------- | ------------------------------------------------------------------- |
| Tốc độ           | Chậm khi `n` tăng do xếp lại cả lịch mỗi lần thêm         | Nhanh hơn nhiều nhờ tìm vị trí bằng `bisect_left` và chèn trực tiếp |
| Bộ nhớ           | Tương đương (`O(n)` cho danh sách lịch và tập mã đã dùng) | Tương đương (`O(n)` cho danh sách lịch và tập mã đã dùng)           |
| Độ dễ đọc        | Rất cao, trực quan                                        | Cao, dễ hiểu khi quen với `bisect`                                  |
| Dễ bảo trì       | Dễ nhưng kém tối ưu cho tải thực tế                       | Tốt, giữ nguyên giao diện và bất biến thứ tự                        |
| Phù hợp bối cảnh | Chỉ phù hợp dữ liệu nhỏ / bản mẫu ban đầu                 | Phù hợp hơn cho luồng lịch hẹn liên tục                             |

| n   | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
| --- | ---------------- | ---------------- |
| 100 | 0.6              | 0.3              |
| 200 | 2.2              | 0.5              |
| 400 | 12.0             | 1.7              |

Phiên bản Python, máy đo: Python 3.14, Windows 10

## 6. Lựa chọn

- Chọn **Giải pháp 2 (`ScheduleV2`)** làm giải pháp mặc định khi khởi động CLI vì giữ nguyên giao diện với `ScheduleV1`, đảm bảo đúng thứ tự sắp xếp theo `(giờ, mã)` và kiểm soát trùng mã, đồng thời đáp ứng yêu cầu hiệu năng trên tập dữ liệu lớn (thêm 5.000 lịch hẹn trong dưới 2 giây) mà không dùng `sort()` hay `sorted()`. Hàm `switch()` vẫn được giữ lại để chuyển đổi qua lại giữa hai giải pháp khi cần đối chiếu hoặc kiểm thử.
