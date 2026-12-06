"""Nghiệp vụ tư vấn combo món ăn cho GrabFood."""

import timeit

SAMPLE_MENU = [
    ["CT01", "Cơm tấm sườn", 55000],
    ["CT02", "Cơm tấm sườn bì chả", 69000],
    ["CT03", "Canh khổ qua", 25000],
    ["CT04", "Trà đá", 5000],
    ["CT05", "Chả trứng thêm", 15000],
    ["CT06", "Nước sâm", 18000],
    ["CT07", "Sườn thêm", 30000],
]


def make_menu():
    """Có sẵn. Trả về bản sao thực đơn mẫu."""
    return [item[:] for item in SAMPLE_MENU]


def make_big_menu(n):
    """Tạo thực đơn giả lập n món để đo hiệu năng."""
    return [[f"M{k:02d}", f"Món giả lập {k}", 5000 + k * 3000]
            for k in range(1, n + 1)]


def money(amount):
    """Định dạng tiền đồng theo dấu chấm phân cách hàng nghìn."""
    return f"{amount:,}".replace(",", ".") + "đ"


def _prices(values):
    """Lấy dãy giá từ list giá hoặc list món mà không sửa dữ liệu gốc."""
    if not values:
        return []
    if isinstance(values[0], (list, tuple)):
        return [item[2] for item in values]
    return list(values)


def count_combos_v1(prices, budget):
    """Đếm bằng cách duyệt đủ cây chọn/không chọn, không tính tập rỗng."""
    values = _prices(prices)

    def count_from(index, total):
        if index == len(values):
            return 1 if 0 < total <= budget else 0
        without_item = count_from(index + 1, total)
        with_item = count_from(index + 1, total + values[index])
        return without_item + with_item

    return count_from(0, 0)


def count_combos_v2(prices, budget):
    """Đếm bằng đệ quy có nhớ theo (chỉ số, ngân sách còn lại)."""
    values = tuple(_prices(prices))
    memo = {}

    def count_from(index, remaining):
        key = (index, remaining)
        if key in memo:
            return memo[key]
        if index == len(values):
            return 1
        result = count_from(index + 1, remaining)
        if values[index] <= remaining:
            result += count_from(index + 1, remaining - values[index])
        memo[key] = result
        return result

    # Trừ tập rỗng; mọi giá món đều dương nên nó luôn nằm trong ngân sách.
    if budget < 0:
        return 0
    return count_from(0, budget) - 1


def best_combo(menu, budget):
    """Trả về (tổng tiền, list món) tốt nhất theo các luật ưu tiên đề bài."""
    best = None

    def better(candidate, current):
        if current is None:
            return True
        candidate_total, candidate_items = candidate
        current_total, current_items = current
        if candidate_total != current_total:
            return candidate_total > current_total
        return len(candidate_items) < len(current_items)

    def search(index, total, selected):
        nonlocal best
        if index == len(menu):
            if total > 0:
                candidate = (total, selected[:])
                if better(candidate, best):
                    best = candidate
            return
        price = menu[index][2]
        if total + price <= budget:
            selected.append(menu[index])
            search(index + 1, total + price, selected)
            selected.pop()
        search(index + 1, total, selected)

    search(0, 0, [])
    return best


def benchmark(sizes, budget=150000, number=1):
    """Đo hai cách đếm trên thực đơn giả lập, trả về các dòng số đo."""
    rows = []
    for size in sizes:
        menu = make_big_menu(size)
        prices = [item[2] for item in menu]
        v1_ms = timeit.timeit(lambda: count_combos_v1(prices, budget),
                              number=number) * 1000 / number
        v2_ms = timeit.timeit(lambda: count_combos_v2(prices, budget),
                              number=number) * 1000 / number
        rows.append((size, v1_ms, v2_ms))
    return rows
