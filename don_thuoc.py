"""An Khang: sổ đơn thuốc gom theo khách bằng dict (dict của list) và set để bắt thuốc lặp.

Hàm nghiệp vụ không gọi input()/print(); lỗi báo bằng ValueError với đúng thông báo của đề.
"""
import re

MSG_BAD_PHONE = "Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0"
MIN_QTY = 1
MAX_QTY = 10
# Dòng thuốc: mã 2-8 chữ/số, khoảng trắng, chữ x, số lượng (chỉ chữ số 0-9)
LINE_PATTERN = re.compile(r"([A-Za-z0-9]{2,8})\s+[xX]\s*([0-9]+)")


class PrescriptionBook:
    # orders: dict mã đơn -> đơn {"code", "phone", "lines": [(mã thuốc, số lượng), ...]}
    # by_phone: dict số điện thoại -> list mã đơn của khách đó, theo thứ tự tạo
    # next_number: số của đơn kế tiếp (chỉ tăng khi tạo đơn thành công)
    def __init__(self):
        self.orders = {}
        self.by_phone = {}
        self.next_number = 1


def parse_phone(text):
    # Bỏ mọi khoảng trắng; hợp lệ khi đúng 10 chữ số 0-9 và bắt đầu bằng 0
    phone = "".join(text.split())
    if len(phone) != 10 or not (phone.isascii() and phone.isdigit()) or phone[0] != "0":
        raise ValueError(MSG_BAD_PHONE)
    return phone


def parse_lines(text):
    # "PARA x2, VITC x1" -> [("PARA", 2), ("VITC", 1)]; mã thuốc chuẩn hóa viết hoa.
    # Lỗi đầu tiên (từ trái sang) được báo; set `seen` bắt thuốc lặp trong đơn, mỗi lần kiểm tra O(1)
    lines = []
    seen = set()
    for part in text.split(","):
        part = part.strip()
        match = LINE_PATTERN.fullmatch(part)
        if match is None or not MIN_QTY <= int(match.group(2)) <= MAX_QTY:
            raise ValueError(f"Dòng thuốc sai dạng: {part}")
        code = match.group(1).upper()
        if code in seen:
            raise ValueError(f"Thuốc lặp trong đơn: {code}")
        seen.add(code)
        lines.append((code, int(match.group(2))))
    return lines


def make_book():
    # Sổ mẫu: DT0001..DT0003 của hai khách
    book = PrescriptionBook()
    create_order(book, "0912345678", "PARA x2, VITC x1")
    create_order(book, "0987654321", "AMOX x1")
    create_order(book, "0912345678", "VITC x3")
    return book


def create_order(book, phone_text, lines_text):
    # Tạo đơn, trả mã đơn. Kiểm tra XONG toàn bộ dữ liệu rồi mới lấy mã: đơn lỗi không làm mã đơn nhảy
    phone = parse_phone(phone_text)
    lines = parse_lines(lines_text)
    code = f"DT{book.next_number:04d}"
    book.next_number += 1
    book.orders[code] = {"code": code, "phone": phone, "lines": lines}
    book.by_phone.setdefault(phone, []).append(code)
    return code


def orders_of(book, phone_text):
    # Mã đơn của khách theo thứ tự tạo: tra dict theo số điện thoại, O(k) với k là số đơn của khách
    phone = parse_phone(phone_text)
    codes = book.by_phone.get(phone)
    if not codes:
        raise ValueError(f"Khách {phone} chưa có đơn")
    return list(codes)


def top_medicine(book, phone_text):
    # Thuốc khách mua nhiều nhất: (mã thuốc, tổng số lượng). Bằng nhau lấy thuốc xuất hiện trước.
    # Chỉ duyệt đơn của khách này, không duyệt toàn bộ đơn của chuỗi
    totals = {}                      # dict giữ thứ tự thêm vào = thứ tự xuất hiện đầu tiên
    for order_code in orders_of(book, phone_text):
        for medicine, quantity in book.orders[order_code]["lines"]:
            totals[medicine] = totals.get(medicine, 0) + quantity
    best_code, best_total = None, 0
    for medicine, total in totals.items():
        if total > best_total:       # ">" nghiêm ngặt: bằng nhau thì giữ thuốc đến trước
            best_code, best_total = medicine, total
    return best_code, best_total


def cancel_order(book, code_text):
    # Hủy đơn theo mã (không phân biệt hoa thường). Trả (mã, số điện thoại). Không có thì ValueError
    code = code_text.strip().upper()
    order = book.orders.pop(code, None)
    if order is None:
        raise ValueError(f"Không có đơn {code}")
    phone = order["phone"]
    codes = book.by_phone[phone]
    codes.remove(code)               # O(k) với k là số đơn của khách
    if not codes:                    # khách hết đơn: xóa khóa để tra cứu báo "chưa có đơn"
        del book.by_phone[phone]
    return code, phone
