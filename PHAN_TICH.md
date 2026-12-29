# Phân tích và thiết kế: lọc sản phẩm theo giá Nguyễn Kim

## 1. Input / Output

Danh mục là list tuple `(giá, mã, tên)` đã xếp theo `(giá, mã)`. Giá là số nguyên đồng. Mọi truy vấn dùng `bisect` và lát cắt, không vòng lặp.

| Chức năng / hàm | Dữ liệu nhập (kiểu) | Kết quả khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| `in_range(catalog, low, high)` | `catalog`; `low`, `high`: `int` | Trả list mới các sản phẩm có `low <= giá <= high`, giữ thứ tự danh mục; hai đầu đều được tính (Bẫy 1) | `low > high`: `ValueError("Khoảng giá không hợp lệ: <low> - <high>")` với hai số tiền đã định dạng; khoảng không có sản phẩm trả `[]` (Bẫy 2) |
| `below(catalog, price)` | `catalog`; `price: int` | Trả list mới các sản phẩm có giá `< price` | Giá bằng mức giá không được lấy; `price = 0` trả `[]` |
| `at_least(catalog, price)` | `catalog`; `price: int` | Trả list mới các sản phẩm có giá `>= price` | Không có sản phẩm đủ giá trả `[]` |
| `suggest(catalog, budget)` | `catalog`; `budget: int` | Trả `(best, next_item)`: `best` là sản phẩm đắt nhất có giá `<= budget` (nếu cùng giá thì sản phẩm cuối trong nhóm giá đó), `next_item` là sản phẩm rẻ nhất có giá `> budget`; không có thì `None` | Ngân sách nhỏ hơn mọi giá → `(None, sản phẩm đầu)`; lớn hơn mọi giá → `(sản phẩm cuối, None)`; danh mục rỗng → `(None, None)` (Bẫy 3) |
| `add_product(catalog, codes, price_text, code, name)` | `catalog`; `codes`: `set[str]`; `price_text`, `code`, `name`: `str` | Chuẩn hóa và kiểm tra dữ liệu, chèn bộ `(giá, mã, tên)` vào đúng vị trí `(giá, mã)`, thêm mã vào `codes`; trả `(bộ đã thêm, vị trí 0-based)` | Giá sai: lỗi của `check_price`; mã sai dạng: `Mã sản phẩm phải có dạng NK và 4 chữ số`; mã đã có: `Mã sản phẩm đã có: <mã>`; tên sau khi bỏ khoảng trắng không có 1–40 ký tự: `Tên sản phẩm phải có từ 1 đến 40 ký tự`. Lỗi không thêm dữ liệu (Bẫy 4) |
| Xem danh mục — chức năng 1 | Không nhập gì | In mỗi sản phẩm `1. NK1007 \| Nồi chiên không dầu \| 2.490.000đ`, cuối danh sách in `Có <n> sản phẩm` | Danh mục rỗng in `Có 0 sản phẩm` |
| Lọc theo giá — chức năng 2 (menu phụ) | Lựa chọn `1..4`, các mức giá `str` | `1` nhập `Giá từ`, `Giá đến` → in danh sách trong khoảng và `Có <n> sản phẩm`; `2` nhập `Mức giá` → dưới mức; `3` nhập `Mức giá` → từ mức trở lên; `4` quay lại | Mức giá sai định dạng: `Lỗi: Giá phải là số nguyên từ 0 đến 200000000`; khoảng ngược: lỗi `Khoảng giá không hợp lệ`; lựa chọn khác: `Lỗi: Lựa chọn lọc phải từ 1 đến 4` |
| Gợi ý theo ngân sách — chức năng 3 | `ngân sách: str` | In hai dòng `Vừa túi tiền nhất: <mã> \| <tên> \| <giá>` và `Rẻ nhất vượt ngân sách: <mã> \| <tên> \| <giá>`; không có thì `không có` | Ngân sách sai: `Lỗi: Giá phải là số nguyên từ 0 đến 200000000`; cả hai không có khi danh mục rỗng (Bẫy 3) |
| Thêm sản phẩm — chức năng 4 | `giá`, `mã`, `tên`: `str` | In `Đã thêm <mã> ở vị trí <i>` với `i` đếm từ 1; sản phẩm cùng giá đứng sau các mã nhỏ hơn (Bẫy 4) | Các lỗi của `add_product`, in sau `Lỗi: ` |
| Thoát — chức năng 5 | Lựa chọn `"5"` | In `Danh mục có <n> sản phẩm. Tạm biệt!` và kết thúc | Không có |
| Menu chính | Lựa chọn `str` | `1` xem, `2` lọc, `3` gợi ý, `4` thêm, `5` thoát | Khác: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

Mọi lỗi nghiệp vụ được `main.py` bắt bằng `ValueError` và in `Lỗi: <thông báo>`. Các hàm trong `loc_gia.py` không gọi `input()`/`print()`.

## 2. Luồng chương trình và menu phụ

```text
catalog = make_catalog()
codes = {mã của từng sản phẩm}
lặp:
    in menu chính
    đọc lựa chọn 1-5
    nếu 1:
        show_rows(catalog)
    nếu 2:
        in menu phụ: 1. Trong khoảng giá, 2. Dưới mức giá, 3. Từ mức giá trở lên, 4. Quay lại
        đọc lựa chọn menu phụ
        nếu 1: đọc "Giá từ", "Giá đến" -> check_price -> in_range -> show_rows
        nếu 2: đọc "Mức giá" -> check_price -> below -> show_rows
        nếu 3: đọc "Mức giá" -> check_price -> at_least -> show_rows
        nếu 4: quay lại menu chính
        nếu khác: in "Lỗi: Lựa chọn lọc phải từ 1 đến 4"
    nếu 3:
        đọc ngân sách -> check_price -> suggest(catalog, ngân sách)
        in dòng "Vừa túi tiền nhất" và "Rẻ nhất vượt ngân sách"
    nếu 4:
        đọc giá, mã, tên
        gọi add_product(catalog, codes, ...)
        nếu lỗi: in "Lỗi: ..." ; nếu thành công: in "Đã thêm <mã> ở vị trí <i>"
    nếu 5:
        in "Danh mục có <n> sản phẩm. Tạm biệt!"; dừng
    nếu khác:
        in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

Menu phụ lọc xử lý một lựa chọn rồi trở lại menu chính (lựa chọn `4` cũng chỉ quay lại). Mỗi lần in danh sách đều thực hiện qua `show_rows` để có dòng `Có <n> sản phẩm`.

## 3. Mốc tìm cho bisect; vì sao `(giá,)` đứng trước mọi sản phẩm cùng giá

Danh mục là list các tuple `(giá, mã, tên)`. Python so sánh tuple theo thứ tự từ điển:

1. So phần tử đầu (giá).
2. Nếu giá bằng nhau mới so phần tử thứ hai (mã).
3. Nếu mã cũng bằng mới so tên.

Tuple `(giá,)` có **ít phần tử hơn** mọi tuple sản phẩm cùng giá. Khi phần đầu bằng nhau, tuple ngắn hơn được coi là nhỏ hơn trong Python. Vì vậy:

```python
bisect_left(catalog, (giá,))
```

luôn trỏ tới **sản phẩm đầu tiên có giá bằng hoặc lớn hơn `giá`** — tức đứng trước mọi sản phẩm cùng giá. Đây là mốc đầu của một nhóm giá.

Các mốc trên danh mục mẫu:

| Mốc giá | Vị trí `bisect_left` | Sản phẩm tại vị trí đó |
|---:|---:|---|
| 3.990.000 | 1 | `NK1002` (3.990.000) |
| 4.000.000 | 3 | `NK1001` (6.490.000) |
| 8.990.000 | 4 | `NK1004` (8.990.000) |
| 9.000.000 | 6 | `NK1003` (12.990.000) |

Các mốc dùng cho từng truy vấn:

| Truy vấn | Mốc trái | Mốc phải | Kết quả |
|---|---|---|---|
| `in_range(catalog, low, high)` | `bisect_left(catalog, (low,))` | `bisect_left(catalog, (high + 1,))` | `catalog[left:right]` |
| `below(catalog, price)` | `0` | `bisect_left(catalog, (price,))` | `catalog[:right]` |
| `at_least(catalog, price)` | `bisect_left(catalog, (price,))` | `len(catalog)` | `catalog[left:]` |
| `suggest(catalog, budget)` | — | `bisect_left(catalog, (budget + 1,))` | `vi_tri - 1` là sản phẩm đắt nhất không quá ngân sách; `vi_tri` là sản phẩm rẻ nhất vượt ngân sách |

Ví dụ `in_range(catalog, 3990000, 8990000)`: trái = 1, phải = `bisect_left(catalog, (8990001,))` = 6, cắt `catalog[1:6]` được đúng 5 sản phẩm, gồm cả hai đầu `3.990.000` và `8.990.000`.

## 4. Vì sao "giá đến" dùng mốc `giá đến + 1`

Giá nhập là số nguyên đồng, nên không có giá nào nằm giữa `high` và `high + 1`. Dùng:

```python
right = bisect_left(catalog, (high + 1,))
```

sẽ dừng ở sản phẩm đầu tiên có giá **>= high + 1**, tức sau toàn bộ sản phẩm có giá `<= high`. Nhờ vậy lát cắt `catalog[left:right]` tính cả sản phẩm đúng bằng `high`.

Dùng `bisect_right(catalog, (high,))` sẽ sai ở biên phải: với `high = 8.990.000`, tuple `(8990000,)` là **nhỏ hơn** các tuple sản phẩm `(8990000, "NK1004", ...)` và `(8990000, "NK1008", ...)` vì nó ngắn hơn khi phần đầu bằng nhau. Vì vậy `bisect_right` dừng **trước** nhóm sản phẩm giá `8.990.000`, làm mất hai sản phẩm đúng bằng mức giá đến.

## 5. Big-O

Gọi `n` là số sản phẩm trong danh mục, `k` là số sản phẩm trả về.

| Thao tác | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `in_range` | `O(log n)` cho hai lần `bisect_left` + `O(k)` cho lát cắt | `O(k)` cho list kết quả |
| `below`, `at_least` | `O(log n + k)` | `O(k)` cho list kết quả |
| `suggest` | `O(log n)` | `O(1)` |
| `add_product` | `O(log n)` tìm vị trí + `O(n)` chèn vào list (dịch phần tử) = `O(n)` | `O(1)` phụ, ngoài danh mục đã lưu |
| `check_price`, kiểm tra mã/tên | `O(1)` với độ dài chuỗi nhỏ | `O(1)` |

Các truy vấn lọc và gợi ý không có `for`/`while`: chúng dựa vào `bisect_left` và lát cắt. Bộ nhớ lưu danh mục là `O(n)`.

Kiểm tra: `python kiem_tra.py` đạt **4/4 mục**, gồm truy vấn trên 100.000 sản phẩm trong 2 giây và kịch bản menu có dữ liệu sai.
