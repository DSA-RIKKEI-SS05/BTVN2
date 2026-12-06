"""Bộ kiểm thử tự động 6 mục cho bài tập EVN Neighborhood Billing CLI."""

import inspect
import subprocess
import sys

from tien_dien import (
    TIERS,
    bill,
    breakdown,
    make_customers,
    top_user,
    total_bill,
    update_reading,
)


def test_1_bill():
    assert bill(0, TIERS) == 0
    assert bill(40, TIERS) == 75720
    assert bill(50, TIERS) == 50 * 1893
    assert bill(51, TIERS) == 50 * 1893 + 1 * 1956
    assert bill(230, TIERS) == 505350
    assert bill(400, TIERS) == 1025250
    assert bill(450, TIERS) == 1025250 + 50 * 3302
    src = inspect.getsource(bill)
    assert "for " not in src and "while " not in src
    print("[ĐẠT] Mục 1: Hàm bill() đệ quy tính đúng mọi ranh giới bậc.")


def test_2_breakdown():
    assert breakdown(0, TIERS) == []
    assert breakdown(230, TIERS) == [
        (1, 50, 94650),
        (2, 50, 97800),
        (3, 100, 227100),
        (4, 30, 85800),
    ]
    src = inspect.getsource(breakdown)
    assert "for " not in src and "while " not in src
    print("[ĐẠT] Mục 2: Hàm breakdown() đệ quy phân rã đúng từng bậc.")


def test_3_total_bill():
    customers = make_customers()
    expected = 505350 + 75720 + 1025250 + 0
    assert total_bill(customers, TIERS) == expected
    assert total_bill([], TIERS) == 0
    src = inspect.getsource(total_bill)
    assert "for " not in src and "while " not in src
    print("[ĐẠT] Mục 3: Hàm total_bill() đệ quy tính tổng cả tổ chính xác.")


def test_4_top_user():
    customers = make_customers()
    assert top_user(customers)[0] == "PE003"
    # Kiểm tra bằng nhau lấy hộ đứng trước
    tie_customers = [
        ["PE001", "Hộ A", 100, 300],
        ["PE002", "Hộ B", 200, 400],
    ]
    assert top_user(tie_customers)[0] == "PE001"
    src = inspect.getsource(top_user)
    assert "for " not in src and "while " not in src and "max(" not in src
    print("[ĐẠT] Mục 4: Hàm top_user() đệ quy không dùng max(), hòa lấy hộ trước.")


def test_5_update_reading():
    customers = make_customers()
    # Sai mã
    ok1, _ = update_reading(customers, "PE999", "1000")
    assert ok1 is False
    # Chỉ số âm / chữ
    ok2, _ = update_reading(customers, "PE001", "-50")
    assert ok2 is False
    ok3, _ = update_reading(customers, "PE001", "abc")
    assert ok3 is False
    # Chỉ số mới < chỉ số cũ
    ok4, _ = update_reading(customers, "PE001", "1100")
    assert ok4 is False
    assert customers[0][3] == 1430  # Dữ liệu giữ nguyên

    # Cập nhật hợp lệ
    ok5, msg5 = update_reading(customers, "pe004", "550")
    assert ok5 is True and msg5 == "Đã ghi PE004: 50 kWh, 94.650đ."
    print("[ĐẠT] Mục 5: Nghiệp vụ ghi chỉ số mới và bẫy dữ liệu chuẩn xác.")


def test_6_cli_integration():
    inputs = "\n".join([
        "9",                    # Menu chính sai
        "1", "9",               # Menu phụ sai
        "1", "1",               # Xem tất cả hộ
        "1", "2", "pe004",      # Chi tiết hộ 0 kWh
        "1", "2", "pe001",      # Chi tiết hộ 230 kWh
        "2", "PE999", "100",    # Ghi sai mã
        "2", "PE001", "1000",   # Ghi chỉ số nhỏ hơn cũ
        "2", "pe004", "550",    # Ghi chỉ số hợp lệ
        "3",                    # Tổng tiền cả tổ
        "4",                    # Hộ dùng nhiều điện nhất
        "5",                    # Thoát
    ]) + "\n"

    proc = subprocess.run(
        [sys.executable, "main.py"],
        input=inputs,
        text=True,
        capture_output=True,
        check=True,
    )
    out = proc.stdout
    assert "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5." in out
    assert "Lựa chọn không hợp lệ." in out
    assert "PE001 | Nguyễn Văn Hòa | 230 kWh | 505.350đ" in out
    assert "Tháng này không dùng điện." in out
    assert "Bậc 1: 50 kWh = 94.650đ" in out
    assert "Bậc 4: 30 kWh = 85.800đ" in out
    assert "Đã ghi PE004: 50 kWh, 94.650đ." in out
    print("[ĐẠT] Mục 6: Chạy tích hợp CLI main.py qua toàn bộ kịch bản thành công.")


if __name__ == "__main__":
    test_1_bill()
    test_2_breakdown()
    test_3_total_bill()
    test_4_top_user()
    test_5_update_reading()
    test_6_cli_integration()
    print("\n>>> TẤT CẢ 6 MỤC KIỂM TRA ĐỀU ĐẠT! <<<")
