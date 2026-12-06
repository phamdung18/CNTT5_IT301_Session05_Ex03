"""Chương trình menu dòng lệnh tư vấn combo GrabFood."""

from combo import (make_menu, money, best_combo, count_combos_v1,
                   count_combos_v2, benchmark)


def show_menu():
    print()
    print("===== GRABFOOD - CƠM TẤM PHÚC LỘC THỌ =====")
    print("1. Xem thực đơn")
    print("2. Gợi ý combo sát ngân sách")
    print("3. Đếm số combo trong ngân sách")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def parse_budget(text):
    """Đổi ngân sách thành số nguyên và kiểm tra miền hợp lệ."""
    value = text.strip()
    if not value.isdigit():
        raise ValueError("Ngân sách phải là số nguyên từ 10.000 đến 2.000.000")
    budget = int(value)
    if budget < 10000 or budget > 2000000:
        raise ValueError("Ngân sách phải là số nguyên từ 10.000 đến 2.000.000")
    return budget


def show_menu_items(menu):
    def show_at(index):
        if index == len(menu):
            return
        item = menu[index]
        print(f"{item[0]} | {item[1]} | {money(item[2])}")
        show_at(index + 1)
    show_at(0)


def combo_menu(menu):
    try:
        budget = parse_budget(input("Ngân sách (đồng): "))
    except ValueError as error:
        print(f"Lỗi: {error}")
        return
    result = best_combo(menu, budget)
    if result is None:
        print("Không có món nào vừa ngân sách.")
        return
    total, items = result
    print(f"Combo {money(total)} ({len(items)} món): "
          f"{', '.join(item[1] for item in items)}")


def count_menu(menu):
    print("1. Giải pháp 1  2. Giải pháp 2")
    choice = input("Chọn giải pháp: ").strip()
    if choice not in ("1", "2"):
        print("Lựa chọn không hợp lệ.")
        return
    try:
        budget = parse_budget(input("Ngân sách (đồng): "))
    except ValueError as error:
        print(f"Lỗi: {error}")
        return
    prices = [item[2] for item in menu]
    counter = count_combos_v1 if choice == "1" else count_combos_v2
    print(f"Có {counter(prices, budget)} combo trong {money(budget)}.")


def benchmark_menu():
    print("số món | giải pháp 1 (ms) | giải pháp 2 (ms)")
    for size, first_ms, second_ms in benchmark((16, 18, 20), 150000):
        print(f"{size} | {first_ms:.1f} | {second_ms:.2f}")


def main():
    menu = make_menu()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            show_menu_items(menu)
        elif choice == "2":
            combo_menu(menu)
        elif choice == "3":
            count_menu(menu)
        elif choice == "4":
            benchmark_menu()
        elif choice == "5":
            print("Đã đóng tư vấn combo. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
