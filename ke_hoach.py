"""Lập kế hoạch tiết kiệm góp tăng dần cho tính năng "Heo đất" của ví MoMo."""


def money(amount):
    """Có sẵn. Số tiền có dấu chấm ngăn cách hàng nghìn, ví dụ 1234567 thành "1.234.567"."""
    if amount < 0:
        return "-" + money(-amount)
    if amount < 1000:
        return str(amount)
    return money(amount // 1000) + "." + str(amount % 1000).zfill(3)


LIMIT_MONTHS = 600


def _is_valid_input(balance, goal):
    """Kiểm tra dữ liệu hợp lệ: goal > 0 và balance >= 0."""
    return goal > 0 and balance >= 0


def _contribution_at(month, monthly, step):
    """Tính mức góp ở tháng thứ `month` (bắt đầu từ 1)."""
    return monthly + (month - 1) * step


def _schedule_rec(month, current_balance, goal, monthly, step):
    """Đệ quy lập lịch từ tháng `month` tới khi đạt `goal` hoặc vượt `LIMIT_MONTHS`."""
    if month > LIMIT_MONTHS:
        return None

    contrib = _contribution_at(month, monthly, step)
    next_balance = current_balance + contrib if contrib > 0 else current_balance

    if next_balance >= goal:
        return [(month, next_balance)]

    rest = _schedule_rec(month + 1, next_balance, goal, monthly, step)
    if rest is None:
        return None
    return [(month, next_balance)] + rest


def savings_schedule(balance, goal, monthly, step):
    """List các bộ (tháng, số dư cuối tháng) từ tháng 1 tới tháng đầu tiên số dư đạt goal; mức góp tăng step sau mỗi tháng; đã đủ thì []; quá 600 tháng thì None."""
    if not _is_valid_input(balance, goal):
        return None
    if balance >= goal:
        return []
    return _schedule_rec(1, balance, goal, monthly, step)


def months_needed(balance, goal, monthly, step):
    """Số tháng cần góp; đã đủ thì 0; không đạt trong 600 tháng thì None."""
    schedule = savings_schedule(balance, goal, monthly, step)
    if schedule is None:
        return None
    return len(schedule)


def plan_message(balance, goal, monthly, step):
    """Thông báo trên màn hình Heo đất."""
    if not _is_valid_input(balance, goal):
        return "Dữ liệu không hợp lệ."
    if balance >= goal:
        return "Đã đủ mục tiêu."

    schedule = savings_schedule(balance, goal, monthly, step)
    if schedule is None:
        return "Không đạt mục tiêu trong 600 tháng, hãy tăng mức góp."

    last_month, last_balance = schedule[-1]
    last_contrib = _contribution_at(last_month, monthly, step)
    return (
        f"Cần {last_month} tháng, "
        f"tháng cuối góp {money(last_contrib)}đ, "
        f"số dư {money(last_balance)}đ."
    )


if __name__ == "__main__":
    print(plan_message(1000000, 5000000, 800000, 0))
    print(plan_message(0, 10000000, 500000, 100000))
    print(savings_schedule(0, 2000000, 500000, 100000))
    print(plan_message(6000000, 5000000, 800000, 0))
    print(plan_message(0, 3000000, -200000, 100000))
    print(plan_message(0, 5000000, 0, 0))
    print(plan_message(0, 500000000, 100000, 0))
    print(plan_message(0, 0, 100000, 0)) 