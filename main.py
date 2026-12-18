from don_thuoc import (cancel_order, create_order, make_book, orders_of,
                       parse_phone, top_medicine)

MAIN_MENU = """===== AN KHANG - ĐƠN THUỐC =====
1. Tạo đơn
2. Tra cứu theo khách
3. Hủy đơn
4. Thoát"""
BAD_SUB = "Lựa chọn không hợp lệ."
BAD_MAIN = "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4."


def create(book):
    phone = input("Số điện thoại: ")
    lines = input("Thuốc: ")
    code = create_order(book, phone, lines)
    print(f"Đã tạo đơn {code} cho {parse_phone(phone)}.")


def lookup(book):
    phone = input("Số điện thoại: ")
    parse_phone(phone)                       # sai số điện thoại thì báo lỗi ngay, chưa hiện menu phụ
    print("1. Danh sách đơn  2. Thuốc mua nhiều nhất")
    choice = input("Chọn: ").strip()
    match choice:
        case "1":
            print("Các đơn: " + ", ".join(orders_of(book, phone)))
        case "2":
            medicine, total = top_medicine(book, phone)
            print(f"Mua nhiều nhất: {medicine} ({total})")
        case _:
            print(BAD_SUB)


def cancel(book):
    code, _ = cancel_order(book, input("Mã đơn: "))
    print(f"Đã hủy đơn {code}.")


def main():
    book = make_book()
    first = True
    while True:
        if not first:
            print()
        first = False
        print(MAIN_MENU)
        try:
            choice = input("Chọn chức năng (1-4): ").strip()
            match choice:
                case "1":
                    create(book)
                case "2":
                    lookup(book)
                case "3":
                    cancel(book)
                case "4":
                    print("Tạm biệt!")
                    return
                case _:
                    print(BAD_MAIN)
        except ValueError as error:          # mọi lỗi dữ liệu: in ra, không dừng chương trình
            print(f"Lỗi: {error}")
        except EOFError:
            return


if __name__ == "__main__":
    main()
