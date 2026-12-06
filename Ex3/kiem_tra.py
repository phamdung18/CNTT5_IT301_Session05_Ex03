"""Tự kiểm tra 7 nhóm chức năng của bài GrabFood Combo Advisor."""

import subprocess
import sys

from combo import (make_menu, make_big_menu, best_combo, count_combos_v1,
                   count_combos_v2, benchmark)


def check_menu():
    menu = make_menu()
    assert len(menu) == 7 and menu[0] == ["CT01", "Cơm tấm sườn", 55000]


def check_counts():
    prices = [item[2] for item in make_menu()]
    assert count_combos_v1(prices, 100000) == 56
    assert count_combos_v2(prices, 100000) == 56
    assert count_combos_v1(prices, 4000) == 0
    assert count_combos_v2([5000], 5000) == 1


def check_best():
    total, items = best_combo(make_menu(), 100000)
    assert total == 100000
    assert [item[0] for item in items] == ["CT01", "CT05", "CT07"]
    assert best_combo(make_menu(), 4000) is None


def check_ties():
    menu = [["A", "A", 5000], ["B", "B", 5000], ["C", "C", 10000]]
    total, items = best_combo(menu, 10000)
    assert total == 10000 and [item[0] for item in items] == ["C"]


def check_large():
    menu = make_big_menu(40)
    prices = [item[2] for item in menu]
    original = prices[:]
    result = count_combos_v2(prices, 200000)
    assert result > 0 and prices == original


def check_benchmark():
    rows = benchmark((16, 18), 150000, 1)
    assert [row[0] for row in rows] == [16, 18]
    assert all(row[1] > 0 and row[2] > 0 for row in rows)


def check_cli():
    keys = "\n".join([
        "1", "2", "100000", "3", "1", "100000", "3", "9",
        "2", "4000", "4", "5",
    ]) + "\n"
    result = subprocess.run([sys.executable, "main.py"], input=keys,
                            capture_output=True, text=True, encoding="utf-8",
                            timeout=10)
    output = result.stdout
    expected = [
        "CT01 | Cơm tấm sườn | 55.000đ",
        "Combo 100.000đ (3 món): Cơm tấm sườn, Chả trứng thêm, Sườn thêm",
        "Có 56 combo trong 100.000đ.",
        "Lựa chọn không hợp lệ.",
        "Lỗi: Ngân sách phải là số nguyên từ 10.000 đến 2.000.000",
        "số món | giải pháp 1 (ms) | giải pháp 2 (ms)",
        "Đã đóng tư vấn combo. Tạm biệt!",
    ]
    assert result.returncode == 0 and "Traceback" not in result.stderr
    position = 0
    for line in expected:
        found = output.find(line, position)
        assert found >= 0, line
        position = found + len(line)


CHECKS = [check_menu, check_counts, check_best, check_ties,
          check_large, check_benchmark, check_cli]


if __name__ == "__main__":
    passed = 0
    for check in CHECKS:
        try:
            check()
            passed += 1
            print("ĐẠT      |", check.__name__)
        except Exception as error:
            print("CHƯA ĐẠT |", check.__name__, "-", error)
    print(f"Kết quả: {passed}/{len(CHECKS)} mục đạt")
