# Phân tích và thiết kế: bảng xếp hạng Liên Quân

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem top k | `k`: `str` chuyển sang `int` > 0 | Danh sách tối đa `k` dòng: `<hạng>. <tên> - <điểm> điểm` (bằng điểm giữ ai đăng ký trước; `k > n` in hết `n` người; danh sách rỗng không in người nào) | Nhập `k <= 0` hoặc không phải số nguyên: `Lỗi: Số người phải là số nguyên dương` |
| 2. Cập nhật điểm sau trận | `name`: `str`, `delta_text`: `str` (số nguyên từ `-100` đến `100`) | `<tên> có <điểm mới> điểm, hạng <h>/<n>.` (tên không phân biệt hoa thường, bỏ khoảng trắng hai đầu; điểm mới tối thiểu `0`) | Tên không tồn tại: `Lỗi: Không có người chơi <tên>`; điểm sai định dạng hoặc ngoài `[-100, 100]`: `Lỗi: Điểm trận phải là số nguyên từ -100 đến 100` |
| 3. Tra cứu hạng | `name`: `str` | `Hạng của <tên>: <h>/<n> (<điểm> điểm).` (không phân biệt hoa thường, bỏ khoảng trắng hai đầu) | Tên không tồn tại: `Không có người chơi <tên>.` |
| 4. Đo so sánh | Không cần nhập thêm | Bảng so sánh thời gian (ms) và hệ số tăng giữa `rank_slow` và `rank_fast` cho `n = 500, 1000, 2000` | Không có |
| 5. Thoát / Nhập menu sai | `choice`: `str` | Chọn `5`: in `Đã khóa bảng xếp hạng. GG!` và dừng chương trình | Chọn ngoài `1..5`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

**Luồng chương trình chính (`main.py`):**

1. Khởi tạo `players = make_players()` (danh sách bản sao 6 người chơi ban đầu).
2. Lặp vô hạn:
   - In menu 5 chức năng (`show_menu()`).
   - Đọc `choice = input("Chọn chức năng (1-5): ").strip()`.
   - Nếu `choice == "1"` -> gọi `top_menu(players)` kiểm tra `k` nguyên dương và in `top_fast(players, k)`.
   - Nếu `choice == "2"` -> gọi `match_menu(players)` đọc tên và điểm trận, gọi `apply_match`, bắt `ValueError` để in `Lỗi: ...`, ngược lại in điểm và hạng mới từ `rank_fast`.
   - Nếu `choice == "3"` -> gọi `lookup_menu(players)` tìm người chơi bằng `find_player` và in hạng từ `rank_fast`.
   - Nếu `choice == "4"` -> gọi `benchmark_menu()` chạy `benchmark((500, 1000, 2000))` và in bảng đo kèm hệ số tăng.
   - Nếu `choice == "5"` -> in `Đã khóa bảng xếp hạng. GG!` rồi `break`.
   - Trường hợp khác -> in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`.

## 2. Phân tích bản cũ

| Hàm | Việc làm | Số bước theo n | Big-O |
|---|---|---|---|
| `top_slow` | Tạo bản sao `pool`; lặp tối đa `k` lần (tối đa `n`), mỗi lần quét toàn bộ `pool` còn lại tìm phần tử điểm cao nhất rồi `pop(best)` | `n + (n - 1) + ... + (n - k + 1)` (khi `k = n` là `n(n + 1)/2`) | `O(n * k)` (xấu nhất `O(n^2)`) |
| `rank_slow` | Gọi `top_slow(players, len(players))` để dựng toàn bộ bảng xếp hạng rồi duyệt tuyến tính tìm `name` | `n(n + 1)/2 + n` | `O(n^2)` |

**Vì sao tra hạng một người lại tốn như dựng cả bảng?** Vì `rank_slow` gọi `top_slow(players, len(players))` để sắp xếp chọn lại toàn bộ `n` người chơi (`O(n^2)` bước) rồi mới tìm vị trí của một người, dù thực chất chỉ cần biết có bao nhiêu người đứng trước người đó.

## 3. Thiết kế bản mới; bằng điểm

- **`top_fast(players, k)`**: Nếu `k <= 0` hoặc `players` rỗng thì trả về `[]`. Ngược lại dùng `sorted(players, key=lambda player: player[1], reverse=True)` để tạo danh sách mới (không sửa `players`), rồi cắt `[:k]`.
  - **Xử lý bằng điểm**: Python sử dụng Timsort có **tính ổn định (stable)**. Khi nhiều người có cùng điểm (khóa bằng nhau), `sorted` giữ nguyên thứ tự xuất hiện ban đầu trong `players`, nên ai đăng ký trước vẫn đứng trước kể cả khi truyền `reverse=True`.
- **`rank_fast(players, name)`**: Không gọi bản cũ và không sắp xếp.
  - Bước 1: Duyệt tìm người chơi khớp `name.strip().lower()`, lưu lại vị trí `target_index` và điểm `target_score` (trả về `None` nếu không thấy).
  - Bước 2: Duyệt một lượt danh sách, đếm `ahead_count` là số người có `score > target_score` hoặc `(score == target_score and index < target_index)`.
  - Trả về `ahead_count + 1`.
  - **Xử lý bằng điểm**: Nhờ điều kiện `index < target_index` khi `score == target_score`, những người cùng điểm nhưng đăng ký trước được tính đứng trước, khớp hoàn toàn với `rank_slow`.

## 4. Big-O và số đo

- Big-O bản cũ: `top_slow` là `O(n * k)` (`O(n^2)` khi `k = n`), `rank_slow` là `O(n^2)`.
- Big-O bản mới: `top_fast` là `O(n log n)`, `rank_fast` là `O(n)`.

Phiên bản Python, máy đo: Python 3.14.5, Intel64 (chạy từ chức năng 4 trong `main.py`).

| n | Bản cũ (ms) | Bản mới (ms) |
|---|---|---|
| 500 | 4.0 | 0.05 |
| 1.000 | 16.7 (x4.2) | 0.10 (x2.0) |
| 2.000 | 66.4 (x4.0) | 0.20 (x1.9) |

Nhận xét: Khi `n` tăng gấp đôi, thời gian bản cũ tăng khoảng `4` lần (đặc trưng `O(n^2)`), còn bản mới tăng khoảng `2` lần (đặc trưng `O(n)`). Với 200.000 người chơi, `top_fast` và `rank_fast` chạy xong trong dưới 2 giây theo đúng yêu cầu.

## Nghiên cứu mở rộng

Số đo từ `nghien_cuu.py` (Python 3.14.5, Intel64):

| Dữ liệu 200.000 số | Thời gian sorted (ms) |
|---|---|
| Ngẫu nhiên | 28.88 |
| Đã xếp | 2.71 |
| Xếp ngược | 2.24 |
| Đã xếp, đảo 1% | 3.88 |

**Tính ổn định và Timsort:**

- **Tính ổn định (Stability)**: Thuật toán sắp xếp ổn định đảm bảo hai phần tử có khóa bằng nhau luôn giữ nguyên thứ tự tương đối như trong danh sách ban đầu. `top_fast` cần tính chất này để khi nhiều người bằng điểm, người đăng ký trước (đứng trước trong `players`) vẫn xếp trước mà không cần viết thêm khóa phụ theo chỉ số.
- **Ví dụ minh họa tính ổn định**: Với `[["ShadowFox", 2350], ["KiraVN", 2350], ["AnPro", 2350], ["Zed99", 1980]]`, khi gọi `sorted(..., key=lambda p: p[1], reverse=True)`, ba người cùng `2350` điểm vẫn giữ đúng thứ tự `['ShadowFox', 'KiraVN', 'AnPro']`.
- **Vì sao Timsort rất nhanh trên dữ liệu gần như đã xếp**: Timsort (thuật toán mặc định của `sorted` và `list.sort` trong Python, kết hợp Merge Sort và Insertion Sort) bước đầu quét dữ liệu để tìm các đoạn con liên tiếp đã tăng sẵn hoặc giảm sẵn (gọi là *natural runs*; đoạn giảm được đảo ngược lại thành tăng). Với mảng đã xếp, xếp ngược hoặc chỉ đảo 1% vị trí, số lượng *run* rất ít và độ dài *run* rất lớn nên gần như không phải chia nhỏ hay trộn nhiều lần (thực tế chỉ tốn `2.24–3.88 ms` so với `28.88 ms` ở dữ liệu ngẫu nhiên). Các đoạn ngắn hơn ngưỡng `minrun` được làm đầy bằng Binary Insertion Sort, rồi các *run* được trộn cân bằng theo quy tắc trên stack với kỹ thuật *galloping* khi một đoạn thắng liên tiếp.

**Nguồn đã đọc:**

1. Python Software Foundation — *Sorting Techniques (Sorting HOWTO)*: https://docs.python.org/3/howto/sorting.html
2. Tim Peters — *Timsort description (`Objects/listsort.txt` trong CPython)*: https://github.com/python/cpython/blob/main/Objects/listsort.txt
