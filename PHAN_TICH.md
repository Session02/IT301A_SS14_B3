# Phân tích: An Khang Prescription CLI (gom đơn theo khách bằng dict)

> Đề không kèm file mẫu nên tên hàm (`create_order`, `orders_of`, `top_medicine`, `cancel_order`, `parse_phone`, `parse_lines`) và các thông báo đề không ghi chữ (tạo đơn thành công, hủy thành công, menu phụ sai) do mình tự đặt. Có thể khác bản của thầy.

## 1. Input / Output

| Chức năng | Vào | Ra (thường) | Bẫy |
|---|---|---|---|
| 1. Tạo đơn | số điện thoại, dòng thuốc | `Đã tạo đơn DT0004 cho 0987654321.` | `Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`; bẫy 1: `PARA x1, VITC x2, para x3` → `Lỗi: Thuốc lặp trong đơn: PARA`; bẫy 2: `Lỗi: Dòng thuốc sai dạng: <phần sai>` (thiếu `x`, số lượng 0 hoặc 11, mã dưới 2 ký tự, ký tự lạ, dòng rỗng giữa hai dấu phẩy); bẫy 3: đơn lỗi không lấy mã |
| 2. Tra cứu | số điện thoại, rồi `1` hoặc `2` | `1`: `Các đơn: DT0001, DT0003`; `2`: `Mua nhiều nhất: VITC (4)` | số điện thoại sai: báo lỗi ngay, chưa hiện menu phụ; khách chưa có đơn hoặc hủy hết (bẫy 4): `Lỗi: Khách <số> chưa có đơn`; menu phụ sai: `Lựa chọn không hợp lệ.` |
| 3. Hủy đơn | mã đơn (không phân biệt hoa thường) | `Đã hủy đơn DT0001.` | không có hoặc đã hủy rồi (bẫy 4): `Lỗi: Không có đơn <MÃ>` |
| 4. Thoát | | `Tạm biệt!` | menu sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

Quy tắc phụ: số điện thoại bỏ mọi khoảng trắng; mã thuốc 2 đến 8 chữ hoặc số, chuẩn hóa viết hoa; số lượng 1 đến 10; "bằng nhau lấy thuốc xuất hiện trước" tính theo thứ tự đơn rồi thứ tự dòng thuốc.

## 2. Luồng chương trình

```
book = make_book()
lặp: in menu, đọc lựa chọn (match-case)
  1 -> đọc số điện thoại, thuốc; create_order: parse_phone -> parse_lines -> (chỉ khi cả hai đúng) lấy mã, ghi vào hai dict
  2 -> đọc số điện thoại, parse_phone; hiện menu phụ; 1: orders_of; 2: top_medicine
  3 -> cancel_order: bỏ khỏi dict đơn, bỏ mã khỏi list của khách, hết đơn thì xóa khóa khách
  4 -> thoát;  khác -> báo menu sai
mọi ValueError được in thành "Lỗi: <thông báo>" và chương trình chạy tiếp
```

`parse_lines`: tách theo dấu phẩy, mỗi phần đối chiếu mẫu `MÃ x SỐ`, kiểm tra số lượng 1 đến 10, chuẩn hóa viết hoa rồi tra `set` các mã đã thấy (kiểm tra lặp O(1) mỗi dòng).

## 3. Hai dict sau từng thao tác của màn hình mẫu

`orders` (mã đơn → đơn) và `by_phone` (số điện thoại → list mã đơn theo thứ tự tạo).

Sổ mẫu ban đầu (`next_number` = 4):
```
orders:   "DT0001" -> {phone 0912345678, [("PARA",2),("VITC",1)]}
          "DT0002" -> {phone 0987654321, [("AMOX",1)]}
          "DT0003" -> {phone 0912345678, [("VITC",3)]}
by_phone: "0912345678" -> ["DT0001","DT0003"]
          "0987654321" -> ["DT0002"]
```
Các lượt của màn hình mẫu:
| Lượt | Thao tác | Hai dict sau thao tác |
|---|---|---|
| 1 | Tra `0912345678`, chọn 1 | không đổi; đọc `by_phone["0912345678"]` → `DT0001, DT0003` |
| 2 | Tra `0912345678`, chọn 2 | không đổi; cộng PARA 2, VITC 1+3=4 → VITC (4) |
| 3 | Tạo đơn `PARA x1, VITC x2, para x3` | không đổi (lỗi lặp PARA), `next_number` vẫn 4 |
| 4 | Tạo đơn `AMOX 2` | không đổi (sai dạng), `next_number` vẫn 4 |

Thêm hai thao tác để thấy dict đổi:
- Tạo đơn `0987654321`, `PARA x1`: `orders` thêm `"DT0004"`, `by_phone["0987654321"]` = `["DT0002","DT0004"]`, `next_number` = 5.
- Hủy `DT0001`: `orders` bỏ `"DT0001"`; `by_phone["0912345678"]` = `["DT0003"]`. Hủy nốt `DT0003` thì khóa `"0912345678"` bị xóa, tra cứu báo "chưa có đơn".

## 4. Vì sao tạo mã đơn **sau** khi kiểm tra xong dữ liệu

Nếu lấy mã trước rồi mới kiểm tra, mỗi đơn lỗi vẫn làm `next_number` tăng: đơn lỗi "ăn" mất DT0004, đơn hợp lệ kế tiếp thành DT0005, mã bị nhảy (vi phạm bẫy 3). Muốn khôi phục thì phải trả số lại, dễ sai. Kiểm tra hết trước, chỉ khi cả số điện thoại và các dòng thuốc đều đúng mới lấy mã và ghi vào hai dict nên không bao giờ ghi dở dang (đơn có trong `orders` mà chưa vào `by_phone`).

## 5. Độ phức tạp

N = tổng số đơn, k = số đơn của một khách, m = số dòng thuốc của một đơn.

| Cách | Tra đơn của một khách |
|---|---|
| Duyệt list toàn bộ đơn | O(N): xét đơn nào cũng so số điện thoại |
| dict `by_phone` (bản làm) | O(1) trung bình để tìm khách + O(k) để lấy các đơn của khách; không phụ thuộc N |

Với 30 000 đơn của 3 000 khách (k = 10): mỗi lần tra xét khoảng 10 đơn thay vì 30 000; 3 000 lần tra là khoảng 30 000 so với 90 000 000 phép xét. Đo trên máy soạn bài (Python 3.13): tạo 30 000 đơn và 3 000 lần tra (danh sách đơn + thuốc nhiều nhất) mất 0,10 giây (bạn chạy lại trên máy bạn).

Các thao tác khác: `create_order` O(m) (m nhỏ); `top_medicine` O(k·m); `cancel_order` O(1) cho dict đơn và O(k) cho `list.remove` trong list của khách. Bộ nhớ: O(N·m) cho cả sổ, thêm O(N) cho `by_phone`.

## 6. Kiểm tra

`python3 kiem_tra.py`: 39 mục chia thành 5 nhóm (sổ mẫu và tra cứu; tạo đơn và bẫy 1 đến 3; hủy đơn và bẫy 4; hiệu năng bẫy 5; chạy `main.py` với màn hình mẫu, dữ liệu sai, menu sai, hết input). Tất cả đạt.
