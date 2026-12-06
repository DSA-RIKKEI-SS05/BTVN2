"""Chương trình giao diện dòng lệnh EVN Neighborhood Billing CLI."""

from tien_dien import (
    TIERS,
    bill,
    breakdown,
    consumption,
    find_customer,
    format_vnd,
    make_customers,
    top_user,
    total_bill,
    update_reading,
)


def print_menu() -> None:
    """In menu chính của chương trình."""
    print("===== EVN HÀ NỘI - TIỀN ĐIỆN TỔ DÂN PHỐ 12 =====")
    print("1. Xem tiền điện")
    print("2. Ghi chỉ số mới")
    print("3. Tổng tiền cả tổ")
    print("4. Hộ dùng nhiều điện nhất")
    print("5. Thoát")


def handle_view_menu(customers: list[list]) -> None:
    """Xử lý Chức năng 1: Xem tiền điện (tất cả hộ hoặc chi tiết từng bậc)."""
    print("1. Tất cả các hộ  2. Chi tiết bậc của một hộ")
    sub_choice = input("Chọn cách xem: ").strip()
    if sub_choice == "1":
        for cust in customers:
            kwh = consumption(cust)
            amount = bill(kwh, TIERS)
            print(f"{cust[0]} | {cust[1]} | {kwh} kWh | {format_vnd(amount)}")
    elif sub_choice == "2":
        code = input("Mã khách hàng: ").strip()
        cust = find_customer(customers, code)
        if cust is None:
            print("Lỗi: Không tìm thấy mã khách hàng.")
            return
        kwh = consumption(cust)
        if kwh <= 0:
            print("Tháng này không dùng điện.")
            return
        details = breakdown(kwh, TIERS)
        for tier_idx, tier_kwh, tier_money in details:
            print(f"Bậc {tier_idx}: {tier_kwh} kWh = {format_vnd(tier_money)}")
    else:
        print("Lựa chọn không hợp lệ.")


def handle_update_menu(customers: list[list]) -> None:
    """Xử lý Chức năng 2: Ghi chỉ số mới."""
    code = input("Mã khách hàng: ")
    new_reading = input("Chỉ số mới: ")
    _, message = update_reading(customers, code, new_reading)
    print(message)


def handle_total_menu(customers: list[list]) -> None:
    """Xử lý Chức năng 3: Tổng tiền cả tổ."""
    total = total_bill(customers, TIERS)
    print(f"Tổng tiền điện cả tổ: {format_vnd(total)}")


def handle_top_user_menu(customers: list[list]) -> None:
    """Xử lý Chức năng 4: Hộ dùng nhiều điện nhất."""
    winner = top_user(customers)
    if winner is None:
        print("Danh sách hộ dân trống.")
        return
    kwh = consumption(winner)
    amount = bill(kwh, TIERS)
    print(f"Hộ dùng nhiều điện nhất: {winner[0]} | {winner[1]} | {kwh} kWh | {format_vnd(amount)}")


def main() -> None:
    """Vòng lặp điều khiển chính của CLI."""
    customers = make_customers()
    first_run = True
    while True:
        if not first_run:
            print()
        first_run = False
        print_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            handle_view_menu(customers)
        elif choice == "2":
            handle_update_menu(customers)
        elif choice == "3":
            handle_total_menu(customers)
        elif choice == "4":
            handle_top_user_menu(customers)
        elif choice == "5":
            print("Cảm ơn đã sử dụng hệ thống EVN Hà Nội!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
