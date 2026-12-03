# Campus Canteen Pre-Order and Pickup System

Software QA Final Project, Scenario 3: Campus Canteen

## Team

| Name | GitHub Account | Roles |
|---|---|---|
| Lester John Paglinawan | poyax123 | Test Lead, Developer, Manual and Non-Functional Tester, Automation Tester |

## How to run

Requirements: Python 3.11 or newer.

1. Clone the repository and open Command Prompt in the project folder.
2. Install the packages: `pip install -r app/requirements.txt`
3. Create the database with fake data (10 menu items, 5 orders, 1 staff user): `python app/seed.py`
4. Start the app: `python app/app.py`
5. Open http://127.0.0.1:5000 in Chrome or Firefox.

Staff login page: http://127.0.0.1:5000/staff/login (username `staff01`, password `Canteen123`).

To reset the data to the starting state: stop the app (Ctrl+C), run `python app/seed.py` again, then start the app.

Performance data (50 menu items, 500 orders on 2026-12-02): `python app/seed.py --perf --db perf.db`, then on Windows run `set CANTEEN_DB=perf.db` before `python app/app.py`.

## Run the unit tests

From the project folder: `python -m pytest tests/unit -v`

The tests are in `tests/unit/test_logic.py` and check the validation rules, cart total, money format, "Only X left" message, order status flow, and date check from `app/logic.py`.
