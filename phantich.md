# Phân tích và thiết kế: kế hoạch tiết kiệm góp tăng dần

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `savings_schedule` | `balance` (`int`), `goal` (`int`), `monthly` (`int`), `step` (`int`) | `list[tuple[int, int]]` gồm `(tháng, số dư cuối tháng)` tới tháng đạt `goal` | Bẫy 1 (đã đủ): `[]`; Bẫy 2 (tháng âm): list 11 phần tử; Bẫy 3, 4 quá 600 tháng & Bẫy 5 (sai dữ liệu): `None` |
| `months_needed` | `balance` (`int`), `goal` (`int`), `monthly` (`int`), `step` (`int`) | `int` (số tháng cần góp) | Bẫy 1: `0`; Bẫy 2: `11`; Bẫy 3, 4 quá 600 tháng & Bẫy 5: `None` |
| `plan_message` | `balance` (`int`), `goal` (`int`), `monthly` (`int`), `step` (`int`) | `str`: `"Cần N tháng, tháng cuối góp Xđ, số dư Yđ."` | Bẫy 1: `"Đã đủ mục tiêu."`; Bẫy 2: `"Cần 11 tháng, tháng cuối góp 800.000đ, số dư 3.600.000đ."`; Bẫy 3, 4 quá 600 tháng: `"Không đạt mục tiêu trong 600 tháng, hãy tăng mức góp."`; Bẫy 5: `"Dữ liệu không hợp lệ."` |

## 2. Ba câu hỏi kiểm tra; độ sâu call stack; hàm viết bằng vòng lặp

| Hàm | Cơ sở | Phần ghép | Tiến về cơ sở | Độ sâu lớn nhất |
|---|---|---|---|---|
| `_schedule_rec` (đệ quy hỗ trợ `savings_schedule`) | `month > LIMIT_MONTHS` trả `None`; hoặc `next_balance >= goal` trả `[(month, next_balance)]` | `[(month, next_balance)] + rest` (nếu `rest` không phải `None`) | `month` tăng `1` mỗi lần gọi (tiến tới vượt `600`), đồng thời `current_balance` tăng (hoặc giữ nguyên) khi `contrib > 0` | `600` (tương ứng chạy đủ 600 tháng chưa đạt `goal`) |

- Tránh lỗi quên `return`: mọi nhánh đều có `return` rõ ràng, kể cả khi gọi đệ quy `rest = _schedule_rec(...)` và trả `None` nếu `rest is None`.
- Hàm viết bằng vòng lặp / điều kiện: em chọn xử lý điều kiện kiểm tra bẫy và ghép thông báo/độ dài bằng nhánh điều kiện/vòng kiểm tra đơn giản ở `months_needed` và `plan_message` (tái sử dụng `savings_schedule`), không viết đệ quy lại vì không cần duyệt thêm tầng gọi nào khi đã có sẵn danh sách lịch.

## 3. Đệ quy hay vòng lặp cho savings_schedule; giới hạn 600 tháng

- Em chọn viết `_schedule_rec` bằng đệ quy cho `savings_schedule` để bám sát bài đệ quy theo tháng, và gọi lại `savings_schedule` ở hai hàm còn lại.
- Giới hạn `600` tháng (`<= 1000` mặc định của Python) làm độ sâu tối đa nằm trong ngưỡng an toàn của call stack mặc định, nên đệ quy vẫn chạy được bình thường mà chưa bị `RecursionError`. Tuy nhiên nếu giới hạn lớn hơn thì vòng lặp sẽ tiết kiệm frame stack hơn.

## 4. Chạy tay bẫy 2

Dữ liệu: `balance = 0`, `goal = 3.000.000`, `monthly = -200.000`, `step = 100.000`. Công thức tháng `k`: `-200.000 + (k - 1) * 100.000`.

| Tháng | Mức góp | Có góp? | Số dư |
|---|---|---|---|
| 1 | `-200.000đ` | Không (`<= 0`) | `0đ` |
| 2 | `-100.000đ` | Không (`<= 0`) | `0đ` |
| 3 | `0đ` | Không (`<= 0`) | `0đ` |
| 4 | `100.000đ` | Có (`> 0`) | `100.000đ` |

## 5. Độ phức tạp

Gọi `m` là số tháng chạy thực tế (`1 <= m <= 600`):

| Hàm | Thời gian | Bộ nhớ |
|---|---|---|
| `savings_schedule` | `O(m)` | `O(m)` (list kết quả + call stack đệ quy tối đa `m` khung) |
| `months_needed` | `O(m)` | `O(m)` (do gọi lại `savings_schedule`) |
| `plan_message` | `O(m)` | `O(m)` (do gọi lại `savings_schedule` và tạo chuỗi kết quả) |

## Nghiên cứu mở rộng

`sys.getrecursionlimit()` trả về giới hạn độ sâu đệ quy hiện tại, còn `sys.setrecursionlimit(n)` đặt lại giới hạn này. Cơ chế giúp chặn đệ quy vô hạn hoặc quá sâu làm tràn stack. Nếu nâng giới hạn quá cao, call stack ở tầng C có thể cạn trước khi chạm ngưỡng của Python, gây crash tiến trình trực tiếp (như segmentation fault) thay vì báo `RecursionError` để bắt lỗi.

| Giới hạn | Độ sâu chạy được |
|---|---|
| mặc định | ~`997`–`998` (tùy khung gọi hiện tại, giới hạn mặc định `1000`) |
| 5.000 | ~`4997`–`4998` (tùy khung gọi hiện tại, giới hạn đặt `5000`) |

