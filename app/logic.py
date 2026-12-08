"""Pure business rules (no database, no Flask). These are covered by tests/unit."""
import math
import re
import threading
import time
from datetime import datetime
from decimal import Decimal, InvalidOperation

MAX_NAME = 50
MAX_PRICE_CENTS = 999999          # 9999.99
MAX_STOCK = 999
MAX_QTY = 20
STATUSES = ("pending", "ready", "claimed")
NEXT_STATUS = {"pending": "ready", "ready": "claimed"}


def validate_name(text):
    """Return (clean_name, error). Name must be 1 to 50 characters."""
    name = (text or "").strip()
    if not 1 <= len(name) <= MAX_NAME:
        return None, "Name must be 1 to 50 characters."
    return name, None


def normalize_name(text):
    """Key used to compare menu item names: extra spaces and capital letters do not matter."""
    return " ".join(str(text).split()).casefold()


def parse_price(text):
    """Return (cents, error). Price must be greater than 0, at most 9999.99, max 2 decimals."""
    err = "Price must be greater than 0 and at most 9999.99, with up to 2 decimal places."
    s = str(text).strip()
    if not re.fullmatch(r"\d+(\.\d{1,2})?", s):
        return None, err
    try:
        cents = int((Decimal(s) * 100).to_integral_value())
    except InvalidOperation:
        return None, err
    if cents <= 0 or cents > MAX_PRICE_CENTS:
        return None, err
    return cents, None


def parse_stock(text):
    """Return (stock, error). Stock must be a whole number from 0 to 999."""
    err = "Stock must be a whole number from 0 to 999."
    s = str(text).strip()
    if isinstance(text, bool) or not re.fullmatch(r"\d+", s):
        return None, err
    n = int(s)
    if n > MAX_STOCK:
        return None, err
    return n, None


def parse_id(text):
    """Return an int for an id made only of the digits 0-9 (1 to 9 digits), else None.

    Used for item ids and order numbers that arrive from a form or the address bar.
    Characters such as the superscript 2 or Arabic-Indic digits are rejected on purpose.
    """
    s = "" if text is None else str(text).strip()
    if not re.fullmatch(r"[0-9]{1,9}", s):
        return None
    return int(s)


def parse_quantity(value):
    """Return (qty, error). Quantity must be a whole number from 1 to 20."""
    err = "Quantity must be a whole number from 1 to 20."
    if isinstance(value, bool) or isinstance(value, float):
        return None, err
    s = str(value).strip()
    if not re.fullmatch(r"\d+", s):
        return None, err
    n = int(s)
    if not 1 <= n <= MAX_QTY:
        return None, err
    return n, None


def stock_error(stock, in_cart, requested):
    """Return 'Only X left' when requested is more than what is still available, else None."""
    remaining = max(stock - in_cart, 0)
    if requested > remaining:
        return f"Only {remaining} left"
    return None


def cart_total(lines):
    """lines: iterable of (price_cents, quantity). Returns total in cents."""
    return sum(price * qty for price, qty in lines)


def format_money(cents):
    """Format cents with exactly 2 decimals and a thousands separator: 124500 -> '1,245.00'."""
    cents = int(cents)
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}{cents // 100:,}.{cents % 100:02d}"


def can_transition(current, new):
    """Order status may only move pending -> ready -> claimed."""
    return NEXT_STATUS.get(current) == new


def parse_date(text):
    """Return (YYYY-MM-DD string, error)."""
    s = (text or "").strip()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        return None, "Please select a valid date."
    try:
        datetime.strptime(s, "%Y-%m-%d")
    except ValueError:
        return None, "Please select a valid date."
    return s, None


class LoginThrottle:
    """Blocks a login for a short time after too many wrong passwords.

    After max_failures wrong attempts within window_seconds, the key (for example the
    computer address plus the username) is blocked for lock_seconds. A correct login clears
    the count. The clock can be replaced in tests.
    """

    def __init__(self, max_failures=5, window_seconds=300, lock_seconds=60, clock=None):
        self.max_failures = max_failures
        self.window = window_seconds
        self.lock_seconds = lock_seconds
        self.clock = clock or time.monotonic
        self._failures = {}
        self._locked_until = {}
        self._mutex = threading.Lock()

    def seconds_locked(self, key):
        """Return how many seconds the key is still blocked (0 when it is not blocked)."""
        with self._mutex:
            until = self._locked_until.get(key)
            if until is None:
                return 0
            remaining = until - self.clock()
            if remaining <= 0:
                self._locked_until.pop(key, None)
                self._failures.pop(key, None)
                return 0
            return math.ceil(remaining)

    def record_failure(self, key):
        now = self.clock()
        with self._mutex:
            recent = [t for t in self._failures.get(key, []) if now - t < self.window]
            recent.append(now)
            self._failures[key] = recent
            if len(recent) >= self.max_failures:
                self._locked_until[key] = now + self.lock_seconds

    def reset(self, key):
        with self._mutex:
            self._failures.pop(key, None)
            self._locked_until.pop(key, None)
