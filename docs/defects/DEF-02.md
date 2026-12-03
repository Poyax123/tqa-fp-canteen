**Title:** "Track your order" shows Internal Server Error when the order number contains a superscript digit

**Label:** defect

**Steps to reproduce**
1. Start the app and open http://127.0.0.1:5000
2. In "Track your order", copy and paste the character `²` (superscript two) into the order number box.
3. Click "Check status".

**Expected result:** The page shows the message "Order not found".

**Actual result:** The browser shows "Internal Server Error" (HTTP 500). The app window shows `ValueError: invalid literal for int() with base 10: '²'` from the `index` function in `app/app.py`.

**Severity:** Medium (a student can reach it from the normal page by typing a special character)

**Priority:** High (it is in the student's main screen)

**Tag where found:** m4

**Screenshot:** attach `DEF-02.png` (the Internal Server Error page and the order number box)
