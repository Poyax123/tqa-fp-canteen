"""Unit tests for the business rules in app/logic.py (validation, totals, status flow)."""
import pytest
import logic


# ---- price: greater than 0, max 9999.99, up to 2 decimals (REQ-F11) ----
@pytest.mark.parametrize("text,cents", [("0.01", 1), ("55", 5500), ("55.5", 5550), ("9999.99", 999999)])
def test_price_valid_values(text, cents):
    assert logic.parse_price(text) == (cents, None)


@pytest.mark.parametrize("text", ["0", "0.00", "-5", "abc", "", "10.999", "10000.00", "1e3"])
def test_price_invalid_values(text):
    value, error = logic.parse_price(text)
    assert value is None and error


# ---- stock: whole number 0 to 999 (REQ-F11) ----
@pytest.mark.parametrize("text,expected", [("0", 0), ("1", 1), ("999", 999)])
def test_stock_boundaries_accepted(text, expected):
    assert logic.parse_stock(text) == (expected, None)


@pytest.mark.parametrize("text", ["1000", "-1", "2.5", "abc", ""])
def test_stock_invalid_values(text):
    value, error = logic.parse_stock(text)
    assert value is None and error


# ---- quantity: whole number 1 to 20 ----
@pytest.mark.parametrize("value", [1, 20, "5"])
def test_quantity_valid(value):
    qty, error = logic.parse_quantity(value)
    assert error is None and qty == int(value)


@pytest.mark.parametrize("value", [0, 21, -1, "2.5", "x", None, True, 2.0])
def test_quantity_invalid(value):
    qty, error = logic.parse_quantity(value)
    assert qty is None and error


# ---- name: 1 to 50 characters ----
def test_name_limits():
    assert logic.validate_name("A" * 50) == ("A" * 50, None)
    assert logic.validate_name("A" * 51)[1]
    assert logic.validate_name("")[1]
    assert logic.validate_name("   ")[1]
    assert logic.validate_name("  Juan  ") == ("Juan", None)


# ---- "Only X left" stock message (REQ-F04) ----
def test_stock_message_above_stock():
    assert logic.stock_error(stock=5, in_cart=0, requested=6) == "Only 5 left"


def test_stock_message_equal_to_stock_is_ok():
    assert logic.stock_error(stock=5, in_cart=0, requested=5) is None


def test_stock_message_counts_items_already_in_cart():
    assert logic.stock_error(stock=5, in_cart=3, requested=3) == "Only 2 left"


def test_stock_message_sold_out():
    assert logic.stock_error(stock=0, in_cart=0, requested=1) == "Only 0 left"


# ---- cart total and money format (REQ-F03, REQ-NF07) ----
def test_cart_total_sums_price_times_quantity():
    assert logic.cart_total([(5500, 2), (2000, 1)]) == 13000


def test_cart_total_empty_cart_is_zero():
    assert logic.cart_total([]) == 0


@pytest.mark.parametrize("cents,text", [(0, "0.00"), (5, "0.05"), (5500, "55.00"), (4050, "40.50"), (124500, "1,245.00")])
def test_format_money_two_decimals(cents, text):
    assert logic.format_money(cents) == text


# ---- order status flow: pending -> ready -> claimed (REQ-F10) ----
@pytest.mark.parametrize("current,new", [("pending", "ready"), ("ready", "claimed")])
def test_valid_status_transitions(current, new):
    assert logic.can_transition(current, new) is True


@pytest.mark.parametrize("current,new", [
    ("pending", "claimed"), ("ready", "pending"), ("claimed", "pending"),
    ("claimed", "ready"), ("pending", "pending"), ("pending", "cancelled")])
def test_invalid_status_transitions(current, new):
    assert logic.can_transition(current, new) is False


# ---- date validation for the sales summary (REQ-F12) ----
def test_valid_date():
    assert logic.parse_date("2026-12-02") == ("2026-12-02", None)


@pytest.mark.parametrize("text", ["2026-13-45", "2026-02-30", "12/02/2026", "", None, "abcd-ef-gh"])
def test_invalid_date(text):
    value, error = logic.parse_date(text)
    assert value is None and error == "Please select a valid date."


# ---- ids from forms and the address bar (defect #6) ----
@pytest.mark.parametrize("text,expected", [("1", 1), ("104", 104), (" 7 ", 7), ("000012", 12), ("999999999", 999999999)])
def test_parse_id_accepts_plain_digits(text, expected):
    assert logic.parse_id(text) == expected


@pytest.mark.parametrize("text", ["abc", "", "   ", None, "-1", "1.5", "1e3", "12 34", "1234567890"])
def test_parse_id_rejects_non_numbers_and_too_long(text):
    assert logic.parse_id(text) is None


# ---- order numbers typed in "Track your order" (defect #7) ----
@pytest.mark.parametrize("text", ["\u00b2", "\u0663", "\uff11", "9" * 40, "\u00bd"])
def test_order_number_with_special_digits_or_too_long_is_rejected(text):
    # superscript two, Arabic-Indic three, full-width one, a 40-digit number, one half
    assert logic.parse_id(text) is None


def test_order_number_101_is_accepted():
    assert logic.parse_id("101") == 101


# ---- menu item names that look the same (defect #8) ----
def test_names_that_differ_only_by_capitals_are_the_same_item():
    assert logic.normalize_name("chicken adobo") == logic.normalize_name("Chicken Adobo")


def test_extra_spaces_do_not_make_a_new_name():
    assert logic.normalize_name("  Chicken    Adobo ") == logic.normalize_name("Chicken Adobo")


def test_different_names_stay_different():
    assert logic.normalize_name("Iced Tea") != logic.normalize_name("Iced Coffee")


# ---- login lockout after wrong passwords (defect #9) ----
class FakeClock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now


def make_throttle(clock):
    return logic.LoginThrottle(max_failures=5, window_seconds=300, lock_seconds=60, clock=clock)


def test_four_wrong_passwords_do_not_lock():
    clock = FakeClock(); t = make_throttle(clock)
    for _ in range(4):
        t.record_failure(("pc", "staff01"))
    assert t.seconds_locked(("pc", "staff01")) == 0


def test_fifth_wrong_password_locks_for_60_seconds():
    clock = FakeClock(); t = make_throttle(clock)
    for _ in range(5):
        t.record_failure(("pc", "staff01"))
    assert t.seconds_locked(("pc", "staff01")) == 60


def test_lock_counts_down_and_then_ends():
    clock = FakeClock(); t = make_throttle(clock)
    for _ in range(5):
        t.record_failure(("pc", "staff01"))
    clock.now += 20
    assert t.seconds_locked(("pc", "staff01")) == 40
    clock.now += 41
    assert t.seconds_locked(("pc", "staff01")) == 0


def test_correct_login_clears_the_failures():
    clock = FakeClock(); t = make_throttle(clock)
    for _ in range(4):
        t.record_failure(("pc", "staff01"))
    t.reset(("pc", "staff01"))
    t.record_failure(("pc", "staff01"))
    assert t.seconds_locked(("pc", "staff01")) == 0


def test_old_failures_outside_the_window_do_not_count():
    clock = FakeClock(); t = make_throttle(clock)
    for _ in range(4):
        t.record_failure(("pc", "staff01"))
    clock.now += 301
    t.record_failure(("pc", "staff01"))
    assert t.seconds_locked(("pc", "staff01")) == 0


def test_other_users_are_not_blocked():
    clock = FakeClock(); t = make_throttle(clock)
    for _ in range(5):
        t.record_failure(("pc", "locktest"))
    assert t.seconds_locked(("pc", "locktest")) == 60
    assert t.seconds_locked(("pc", "staff01")) == 0
