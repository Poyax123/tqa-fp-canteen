**Title:** Remove-from-cart request returns HTTP 500 when item_id is not a number

**Label:** defect

**Steps to reproduce**
1. Start the app (`python app/app.py`).
2. Open a second Command Prompt window.
3. Run: `curl -i -X POST -d "item_id=abc" http://127.0.0.1:5000/cart/remove`

**Expected result:** The request is rejected safely (for example the app goes back to the menu, or shows a clear error) and no server error happens.

**Actual result:** The response is `HTTP/1.1 500 INTERNAL SERVER ERROR`. The app window shows `ValueError: invalid literal for int() with base 10: 'abc'` from the `cart_remove` function in `app/app.py`.

**Severity:** Medium (server error, but only reachable with a hand-made request; no data is lost)

**Priority:** Medium

**Tag where found:** m4

**Screenshot:** attach `DEF-01.png` (Command Prompt showing the 500 response, and the error text in the app window)
