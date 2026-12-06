# Phân Tích & Thiết Kế — Hệ Thống Tính Tiền Điện EVN Tổ Dân Phố 12 (CLI)

## 1. Phân tích Input / Output & Xử lý Edge Cases (Bẫy dữ liệu)

### Chức năng 1: Xem tiền điện (Menu phụ)
* **1.1 Xem tất cả các hộ**
  * **Input:** Danh sách `customers` hiện tại.
  * **Trường hợp thường:** Duyệt từng hộ, tính `kwh = chỉ_số_mới - chỉ_số_cũ` và `tiền = bill(kwh, TIERS)`. In dạng `<mã> | <tên> | <kWh> kWh | <tiền>đ`.
  * **Bẫy 1 (Ranh giới bậc):**
    * `50 kWh` chỉ tính trọn trong bậc 1 (`50 * 1.893 = 94.650đ`).
    * `51 kWh` tính `50 kWh` bậc 1 + `1 kWh` bậc 2 (`94.650 + 1.956 = 96.606đ`).
    * Trên `400 kWh`: 400 kWh đầu chia vào 5 bậc đầu (`1.025.250đ`), phần vượt `400 kWh` nhân với đơn giá bậc 6 (`3.302đ/kWh`, định mức `None`).
  * **Bẫy 2 (Không dùng điện):** Hộ có `0 kWh` (như `PE004`) in `0 kWh | 0đ`.
* **1.2 Chi tiết bậc của một hộ (`breakdown`)**
  * **Input:** Mã khách hàng `code` (không phân biệt hoa thường, VD: `"pe001"`).
  * **Trường hợp thường:** Phân rã từng bậc tiêu thụ và in `Bậc <i>: <kWh> kWh = <tiền>đ`.
  * **Bẫy 2 (Không dùng điện):** Nếu `kwh == 0`, không phân bậc mà in đúng thông báo `Tháng này không dùng điện.`.
  * **Bẫy mã không tồn tại:** Nếu không tìm thấy mã khách hàng, thông báo lỗi và quay lại menu chính.

### Chức năng 2: Ghi chỉ số mới (`update_reading`)
* **Input:** Danh sách `customers`, mã khách hàng `code`, chuỗi chỉ số mới `new_reading_raw`.
* **Trường hợp thường:** Cập nhật `customer[3] = new_val`, tính lại `kwh` và tiền điện, in `Đã ghi <mã>: <kWh> kWh, <tiền>đ.`.
* **Bẫy 3 (Chỉ số sai):**
  * Mã khách hàng không tồn tại $\rightarrow$ báo lỗi không tìm thấy mã.
  * Chỉ số mới không phải số nguyên không âm (số âm, chữ cái, chuỗi rỗng, số thực) $\rightarrow$ báo lỗi định dạng chỉ số.
  * Chỉ số mới nhỏ hơn chỉ số cũ (`new_val < customer[2]`) $\rightarrow$ báo lỗi chỉ số mới nhỏ hơn chỉ số cũ.
  * **Yêu cầu bất biến:** Khi gặp bất kỳ lỗi nào ở trên, dữ liệu gốc trong `customers` phải được giữ nguyên.

### Chức năng 3 & 4 & 5 & Menu điều hướng
* **Chức năng 3 (`total_bill`):** Tính tổng tiền điện của toàn bộ hộ dân bằng đệ quy và in kết quả.
* **Chức năng 4 (`top_user`):** Tìm hộ tiêu thụ nhiều kWh nhất bằng đệ quy (không dùng `max()`, nếu bằng nhau ưu tiên hộ đứng trước trong danh sách).
* **Chức năng 5:** In lời chào và thoát vòng lặp chương trình.
* **Bẫy 4 (Menu sai):**
  * Nhập ngoài `1..5` ở menu chính $\rightarrow$ In `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`
  * Nhập ngoài `1..2` ở menu phụ Chức năng 1 $\rightarrow$ In `Lựa chọn không hợp lệ.`

---

## 2. Luồng chương trình (Mã giả CLI `main.py`)

```text
KHỞI TẠO customers = make_customers()
LẶP VÔ HẠN:
    IN menu chính (1..5)
    NHẬP choice
    NẾU choice == "1":
        IN menu phụ (1. Tất cả các hộ  2. Chi tiết bậc của một hộ)
        NHẬP sub_choice
        NẾU sub_choice == "1":
            VỚI MỖI cust TRONG customers:
                IN "{mã} | {tên} | {kwh} kWh | {bill(kwh)}đ"
        NGƯỢC LẠI NẾU sub_choice == "2":
            NHẬP code
            cust = find_customer(customers, code)
            NẾU cust là None: IN lỗi không tìm thấy
            NGƯỢC LẠI NẾU consumption(cust) == 0: IN "Tháng này không dùng điện."
            NGƯỢC LẠI: gọi breakdown(kwh, TIERS) và IN từng bậc
        NGƯỢC LẠI:
            IN "Lựa chọn không hợp lệ."
    NGƯỢC LẠI NẾU choice == "2":
        NHẬP code, new_reading
        gọi update_reading(customers, code, new_reading) và IN thông báo
    NGƯỢC LẠI NẾU choice == "3":
        IN total_bill(customers, TIERS)
    NGƯỢC LẠI NẾU choice == "4":
        IN top_user(customers)
    NGƯỢC LẠI NẾU choice == "5":
        THOÁT VÒNG LẶP
    NGƯỢC LẠI:
        IN "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

---

## 3. Phân tích đệ quy các hàm nghiệp vụ

### 3.1. Hàm `bill(kwh, tiers)`
* **Trường hợp cơ sở (Base case):** `kwh <= 0` hoặc `tiers` rỗng (`not tiers`) $\rightarrow$ trả về `0`. Ngoài ra, nếu chạm bậc cuối (`limit is None`) hoặc `kwh <= limit` $\rightarrow$ trả về `kwh * price` (kết thúc phân chia).
* **Bước đệ quy (Recursive step):** Khi `kwh > limit`, tính trọn tiền của bậc hiện tại `limit * price` cộng với tiền phần điện dư cho các bậc tiếp theo: `limit * price + bill(kwh - limit, tiers[1:])`.
* **Vì sao dừng:** Mỗi lần đệ quy, danh sách `tiers[1:]` mất đi 1 bậc (tối đa 6 bậc) và `kwh` giảm đi `limit > 0`. Do đó hàm chắc chắn dừng sau tối đa 6 tầng gọi.

### 3.2. Hàm `breakdown(kwh, tiers, tier_index)`
* **Trường hợp cơ sở (Base case):** `kwh <= 0` hoặc `not tiers` trả về `[]`; nếu `limit is None` hoặc `kwh <= limit` trả về `[(tier_index, kwh, kwh * price)]`.
* **Bước đệ quy (Recursive step):** Khi `kwh > limit`, trả về danh sách gồm bậc hiện tại nối với kết quả đệ quy phần còn lại: `[(tier_index, limit, limit * price)] + breakdown(kwh - limit, tiers[1:], tier_index + 1)`.
* **Vì sao dừng:** `tiers` hữu hạn (6 phần tử), mỗi bước cắt `tiers[1:]` và giảm `kwh` nên luôn hội tụ về trường hợp cơ sở.

### 3.3. Hàm `total_bill(customers, tiers)`
* **Trường hợp cơ sở (Base case):** Danh sách `customers` rỗng (`not customers`) $\rightarrow$ trả về `0`.
* **Bước đệ quy (Recursive step):** Tính tiền điện hộ đầu tiên `bill(consumption(customers[0]), tiers)` cộng với tổng tiền các hộ còn lại `total_bill(customers[1:], tiers)`.
* **Vì sao dừng:** Kích thước danh sách `customers[1:]` giảm 1 sau mỗi lần gọi, với $N$ hộ sẽ chạm danh sách rỗng sau đúng $N$ bước.

### 3.4. Hàm `top_user(customers)`
* **Trường hợp cơ sở (Base case):** `not customers` trả về `None`; `len(customers) == 1` trả về `customers[0]`.
* **Bước đệ quy (Recursive step):** Tìm hộ dùng nhiều nhất trong phần đuôi `best_rest = top_user(customers[1:])`. So sánh `consumption(customers[0]) >= consumption(best_rest)` (dùng dấu `>=` để nếu bằng nhau thì ưu tiên giữ hộ đứng trước là `customers[0]`).
* **Vì sao dừng:** Danh sách `customers[1:]` giảm 1 phần tử mỗi bước nên chắc chắn đạt độ dài `1`.

---

## 4. Chạy tay đệ quy `bill(230, TIERS)` từng tầng

Với `TIERS = [(50, 1893), (50, 1956), (100, 2271), (100, 2860), (100, 3197), (None, 3302)]`:

| Tầng gọi | Tham số `kwh` | Bậc đang xét `tiers[0]` | So sánh `kwh` với `limit` | Biểu thức tính & gọi đệ quy | Giá trị trả về |
| :---: | :---: | :---: | :---: | :--- | :---: |
| **Tầng 1** | `230` | `(50, 1893)` (Bậc 1) | `230 > 50` | `50 * 1893 + bill(180, TIERS[1:])` | `94.650 + 410.700 = 505.350` |
| **Tầng 2** | `180` | `(50, 1956)` (Bậc 2) | `180 > 50` | `50 * 1956 + bill(130, TIERS[2:])` | `97.800 + 312.900 = 410.700` |
| **Tầng 3** | `130` | `(100, 2271)` (Bậc 3) | `130 > 100` | `100 * 2271 + bill(30, TIERS[3:])` | `227.100 + 85.800 = 312.900` |
| **Tầng 4** | `30` | `(100, 2860)` (Bậc 4) | `30 <= 100` *(Cơ sở)* | `30 * 2860` (dừng đệ quy) | `85.800` |

**Kết quả cuối cùng:** `bill(230, TIERS) = 505.350` (đồng).

---

## 5. Phân tích độ sâu đệ quy & Vấn đề khi tổ có 2.000 hộ

1. **Độ sâu đệ quy của `bill(kwh, tiers)` phụ thuộc vào gì?**
   * Độ sâu đệ quy của `bill` **phụ thuộc hoàn toàn vào số bậc giá điện** (`len(tiers)`), **không** phụ thuộc vào số `kwh` tiêu thụ.
   * Dù một hộ dùng `1.000 kWh` hay `1.000.000 kWh`, mỗi tầng đệ quy trừ đi trọn định mức của 1 bậc nên độ sâu tối đa luôn bị chặn bởi số bậc trong biểu giá: $O(K)$ với $K = 6$ bậc.

2. **Độ sâu đệ quy của `total_bill(customers, tiers)` phụ thuộc vào gì?**
   * Độ sâu đệ quy của `total_bill` **phụ thuộc tuyến tính vào số lượng hộ dân $N$** (`len(customers)`), tức độ sâu ngăn xếp là $O(N)$ (cộng thêm tối đa 6 tầng khi gọi `bill()` ở mỗi hộ).

3. **Điều gì xảy ra nếu tổ dân phố có 2.000 hộ?**
   * Trong Python, giới hạn độ sâu ngăn xếp đệ quy mặc định (`sys.getrecursionlimit()`) là **`1000`** tầng.
   * Khi gọi `total_bill` (hoặc `top_user`, `find_customer`) trên danh sách **2.000 hộ**, chương trình cần mở tới `2.000` khung ngăn xếp (stack frames) cùng lúc, vượt quá ngưỡng `1000` và sẽ ném ra ngoại lệ **`RecursionError: maximum recursion depth exceeded`**, làm sập chương trình.
   * *Hướng khắc phục trong thực tế:* Chuyển sang dùng vòng lặp / hàm tích hợp (`sum()`), hoặc chia đôi danh sách theo kiểu chia để trị (Divide & Conquer) để giảm độ sâu ngăn xếp xuống còn $\lceil \log_2(2000) \rceil = 11$ tầng (hoặc tăng giới hạn bằng `sys.setrecursionlimit()`).
