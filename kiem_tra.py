"""Kiểm tra bài An Khang (tự viết). Chạy: python3 kiem_tra.py"""
import subprocess
import sys
import time

from don_thuoc import (cancel_order, create_order, make_book, orders_of,
                       parse_lines, parse_phone, top_medicine)

n_ok = 0


def check(name, cond):
    global n_ok
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        sys.exit(1)
    n_ok += 1


def err(func, *args):
    try:
        func(*args)
    except ValueError as e:
        return str(e)
    return None


# 1. sổ mẫu, tra cứu, số điện thoại
b = make_book()
check("1 sổ mẫu", list(b.orders) == ["DT0001", "DT0002", "DT0003"])
check("1 đơn của khách", orders_of(b, "0912345678") == ["DT0001", "DT0003"] and orders_of(b, "0987654321") == ["DT0002"])
check("1 mua nhiều nhất", top_medicine(b, "0912345678") == ("VITC", 4) and top_medicine(b, "0987654321") == ("AMOX", 1))
check("1 khách chưa có đơn", err(orders_of, b, "0111111111") == "Khách 0111111111 chưa có đơn")
check("1 số điện thoại có khoảng trắng", parse_phone(" 091 234 5678 ") == "0912345678")
for bad in ["", "123456789", "09123456789", "1912345678", "091234567a", "٠٩١٢٣٤٥٦٧٨"]:
    check(f"1 số sai {bad!r}", err(parse_phone, bad) == "Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")
b3 = make_book()
b3.orders.clear(); b3.by_phone.clear()
create_order(b3, "0900000001", "BB x2, AA x2")
check("1 hòa: BB xuất hiện trước AA", top_medicine(b3, "0900000001") == ("BB", 2))

# 2. tạo đơn và bẫy 1-3
b = make_book()
check("2 bẫy 1: thuốc lặp khác kiểu", err(create_order, b, "0987654321", "PARA x1, VITC x2, para x3") == "Thuốc lặp trong đơn: PARA")
check("2 thiếu x", err(create_order, b, "0987654321", "AMOX 2") == "Dòng thuốc sai dạng: AMOX 2")
for bad in ["PARA x0", "PARA x11", "P x1", "PARA, VITC x1", "PARA x1,,VITC x1", "PARA x1,", "", "PARA x-1", "PARA x1.5", "PA@A x1", "ABCDEFGHI x1", "PARA x"]:
    e = err(create_order, b, "0987654321", bad)
    check(f"2 bẫy 2 sai dạng {bad!r}", e is not None and e.startswith("Dòng thuốc sai dạng: "))
check("2 số điện thoại sai thì báo lỗi số điện thoại", err(create_order, b, "12", "PARA x1") == "Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")
check("2 bẫy 3: đơn lỗi không làm mã nhảy", create_order(b, "0987654321", "PARA x1, vitc x10") == "DT0004" and b.next_number == 5)
check("2 hợp lệ: mã thuốc 2-8, chữ thường, x hoa", parse_lines("ab x1, ABCDEFGH X10, a1b2 x 3") == [("AB", 1), ("ABCDEFGH", 10), ("A1B2", 3)])

# 3. hủy đơn, bẫy 4
b = make_book()
check("3 hủy đơn", cancel_order(b, " dt0002 ") == ("DT0002", "0987654321"))
check("3 hết đơn thì chưa có đơn", err(orders_of, b, "0987654321") == "Khách 0987654321 chưa có đơn")
check("3 hủy lại đơn đã hủy", err(cancel_order, b, "DT0002") == "Không có đơn DT0002")
check("3 hủy đơn không tồn tại", err(cancel_order, b, "DT9999") == "Không có đơn DT9999")
cancel_order(b, "DT0001")
check("3 hủy đơn đầu, khách còn đơn cuối", orders_of(b, "0912345678") == ["DT0003"] and top_medicine(b, "0912345678") == ("VITC", 3))
check("3 mã đơn mới vẫn tăng tiếp", create_order(b, "0987654321", "AMOX x1") == "DT0004")

# 4. hiệu năng, bẫy 5
start = time.perf_counter()
big = make_book()
for i in range(30000):
    create_order(big, f"09{i % 3000:08d}", "PARA x2, VITC x1")
for i in range(3000):
    assert len(orders_of(big, f"09{i:08d}")) == 10
    top_medicine(big, f"09{i:08d}")
elapsed = time.perf_counter() - start
check(f"4 30000 đơn, 3000 khách, 3000 lần tra ({elapsed:.2f}s < 3s)", elapsed < 3 and len(big.by_phone) == 3002)


# 5. main.py
def run(text):
    return subprocess.run([sys.executable, "main.py"], input=text, capture_output=True, text=True).stdout


out = run("2\n0912345678\n1\n2\n0912345678\n2\n1\n0987654321\nPARA x1, VITC x2, para x3\n1\n0987654321\nAMOX 2\n4\n")
check("5 màn hình mẫu", "Các đơn: DT0001, DT0003" in out and "Mua nhiều nhất: VITC (4)" in out
      and "Lỗi: Thuốc lặp trong đơn: PARA" in out and "Lỗi: Dòng thuốc sai dạng: AMOX 2" in out)
out = run("1\n0987654321\nbad\n1\n0987654321\nPARA x1\n3\nDT0004\n3\ndt0004\n3\nDT0002\n2\n0987654321\n1\n2\n12\n2\n0912345678\n7\n9\n\n4\n")
check("5 mã đơn không nhảy, hủy, tra khách hết đơn, dữ liệu sai", "Đã tạo đơn DT0004 cho 0987654321." in out
      and "Đã hủy đơn DT0004." in out and "Lỗi: Không có đơn DT0004" in out and "Đã hủy đơn DT0002." in out
      and "Lỗi: Khách 0987654321 chưa có đơn" in out
      and "Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0" in out and "Lựa chọn không hợp lệ.\n" in out
      and "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4." in out and out.rstrip().endswith("Tạm biệt!"))
check("5 hết input không lỗi", subprocess.run([sys.executable, "main.py"], input="", capture_output=True, text=True).returncode == 0)
print(f"\nTất cả {n_ok} mục đạt.")
