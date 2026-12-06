"""Module xử lý nghiệp vụ tính tiền điện bậc thang EVN Hà Nội."""

TIERS = [
    (50, 1893),
    (50, 1956),
    (100, 2271),
    (100, 2860),
    (100, 3197),
    (None, 3302),
]


def make_customers() -> list[list]:
    """Trả về dữ liệu mẫu gồm 4 hộ dân PE001 đến PE004.
    Mỗi phần tử: [mã_khách_hàng, tên_chủ_hộ, chỉ_số_cũ, chỉ_số_mới].
    """
    return [
        ["PE001", "Nguyễn Văn Hòa", 1200, 1430],   # 230 kWh -> 505.350đ
        ["PE002", "Trần Thị Lan", 850, 890],      # 40 kWh -> 75.720đ
        ["PE003", "Lê Minh Tâm", 2100, 2500],     # 400 kWh -> 1.025.250đ
        ["PE004", "Đỗ Khánh Vy", 500, 500],       # 0 kWh -> 0đ
    ]


def format_vnd(amount: int) -> str:
    """Định dạng số tiền VNĐ phân tách hàng nghìn bằng dấu chấm (VD: 505.350đ)."""
    return f"{amount:,}".replace(",", ".") + "đ"


def consumption(customer: list) -> int:
    """Tính số kWh tiêu thụ của một hộ dân."""
    return customer[3] - customer[2]


def bill(kwh: int, tiers: list[tuple] = TIERS) -> int:
    """Tính tiền điện bậc thang bằng đệ quy (không vòng lặp, không đổi dữ liệu).
    - kwh: lượng điện tiêu thụ (kWh).
    - tiers: danh sách các bậc [(định_mức, đơn_giá), ...].
    """
    if kwh <= 0 or not tiers:
        return 0
    limit, price = tiers[0]
    if limit is None or kwh <= limit:
        return kwh * price
    return limit * price + bill(kwh - limit, tiers[1:])


def breakdown(kwh: int, tiers: list[tuple] = TIERS, tier_index: int = 1) -> list[tuple[int, int, int]]:
    """Phân rã chi tiết tiền điện từng bậc bằng đệ quy.
    Trả về danh sách các bộ (bậc_số, số_kwh_bậc_đó, thành_tiền).
    """
    if kwh <= 0 or not tiers:
        return []
    limit, price = tiers[0]
    if limit is None or kwh <= limit:
        return [(tier_index, kwh, kwh * price)]
    return [(tier_index, limit, limit * price)] + breakdown(
        kwh - limit, tiers[1:], tier_index + 1
    )


def total_bill(customers: list[list], tiers: list[tuple] = TIERS) -> int:
    """Tính tổng tiền điện của toàn bộ danh sách hộ dân bằng đệ quy."""
    if not customers:
        return 0
    first_amount = bill(consumption(customers[0]), tiers)
    return first_amount + total_bill(customers[1:], tiers)


def top_user(customers: list[list]) -> list | None:
    """Tìm hộ dùng nhiều điện nhất bằng đệ quy thuần túy (bằng nhau lấy hộ đứng trước)."""
    if not customers:
        return None
    if len(customers) == 1:
        return customers[0]
    best_rest = top_user(customers[1:])
    if consumption(customers[0]) >= consumption(best_rest):
        return customers[0]
    return best_rest


def find_customer(customers: list[list], code: str) -> list | None:
    """Tìm hộ dân theo mã khách hàng (không phân biệt hoa thường)."""
    target = code.strip().upper()
    if not customers:
        return None
    if customers[0][0].upper() == target:
        return customers[0]
    return find_customer(customers[1:], target)


def update_reading(customers: list[list], code: str, new_reading_raw: str) -> tuple[bool, str]:
    """Cập nhật chỉ số mới cho hộ khách hàng (Chức năng 2).
    - Kiểm tra mã khách hàng tồn tại
    - Kiểm tra chỉ số mới là số nguyên không âm
    - Kiểm tra chỉ số mới >= chỉ số cũ
    Trả về (True, thông_báo_thành_công) hoặc (False, thông_báo_lỗi).
    """
    customer = find_customer(customers, code)
    if customer is None:
        return False, "Lỗi: Không tìm thấy mã khách hàng."

    cleaned_val = new_reading_raw.strip()
    if not cleaned_val.isdigit():
        return False, "Lỗi: Chỉ số mới phải là số nguyên không âm."

    new_val = int(cleaned_val)
    old_val = customer[2]
    if new_val < old_val:
        return False, f"Lỗi: Chỉ số mới ({new_val}) không được nhỏ hơn chỉ số cũ ({old_val})."

    customer[3] = new_val
    used_kwh = new_val - old_val
    amount = bill(used_kwh, TIERS)
    return True, f"Đã ghi {customer[0]}: {used_kwh} kWh, {format_vnd(amount)}."
