"""Chương trình menu dòng lệnh lọc sản phẩm theo giá Nguyễn Kim. Chạy: python main.py"""
from loc_gia import make_catalog, money, check_price, in_range, below, at_least, suggest, add_product


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== NGUYỄN KIM - LỌC SẢN PHẨM THEO GIÁ =====")
    print("1. Xem danh mục")
    print("2. Lọc theo giá")
    print("3. Gợi ý theo ngân sách")
    print("4. Thêm sản phẩm")
    print("5. Thoát")


def show_rows(rows):
    """Có sẵn. In từng dòng "1. NK1007 | Nồi chiên không dầu | 2.490.000đ" và dòng tổng."""
    for k, (price, code, name) in enumerate(rows, 1):
        print("%d. %s | %s | %s" % (k, code, name, money(price)))
    print("Có %d sản phẩm" % len(rows))


def filter_menu(catalog):
    """Menu phụ lọc giá: 1 trong khoảng, 2 dưới mức giá, 3 từ mức giá trở lên, 4 quay lại."""
    print("1. Trong khoảng giá")
    print("2. Dưới mức giá")
    print("3. Từ mức giá trở lên")
    print("4. Quay lại")
    lua_chon = input("Chọn cách lọc (1-4): ").strip()

    if lua_chon == "1":
        try:
            gia_tu = check_price(input("Giá từ: "))
            gia_den = check_price(input("Giá đến: "))
            show_rows(in_range(catalog, gia_tu, gia_den))
        except ValueError as loi:
            print(f"Lỗi: {loi}")
    elif lua_chon == "2":
        try:
            muc_gia = check_price(input("Mức giá: "))
            show_rows(below(catalog, muc_gia))
        except ValueError as loi:
            print(f"Lỗi: {loi}")
    elif lua_chon == "3":
        try:
            muc_gia = check_price(input("Mức giá: "))
            show_rows(at_least(catalog, muc_gia))
        except ValueError as loi:
            print(f"Lỗi: {loi}")
    elif lua_chon != "4":
        print("Lỗi: Lựa chọn lọc phải từ 1 đến 4")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    catalog = make_catalog()
    codes = {san_pham[1] for san_pham in catalog}

    while True:
        show_menu()
        lua_chon = input("Chọn chức năng (1-5): ").strip()

        if lua_chon == "1":
            show_rows(catalog)

        elif lua_chon == "2":
            filter_menu(catalog)

        elif lua_chon == "3":
            try:
                ngan_sach = check_price(input("Ngân sách: "))
                best, next_item = suggest(catalog, ngan_sach)
            except ValueError as loi:
                print(f"Lỗi: {loi}")
            else:
                if best is None:
                    print("Vừa túi tiền nhất: không có")
                else:
                    print(
                        "Vừa túi tiền nhất: %s | %s | %s"
                        % (best[1], best[2], money(best[0]))
                    )
                if next_item is None:
                    print("Rẻ nhất vượt ngân sách: không có")
                else:
                    print(
                        "Rẻ nhất vượt ngân sách: %s | %s | %s"
                        % (next_item[1], next_item[2], money(next_item[0]))
                    )

        elif lua_chon == "4":
            gia_text = input("Giá: ")
            ma_san_pham = input("Mã sản phẩm: ")
            ten_san_pham = input("Tên sản phẩm: ")
            try:
                san_pham, vi_tri = add_product(
                    catalog, codes, gia_text, ma_san_pham, ten_san_pham
                )
            except ValueError as loi:
                print(f"Lỗi: {loi}")
            else:
                print(f"Đã thêm {san_pham[1]} ở vị trí {vi_tri + 1}")

        elif lua_chon == "5":
            print(f"Danh mục có {len(catalog)} sản phẩm. Tạm biệt!")
            break

        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
