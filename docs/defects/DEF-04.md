**Title:** Staff login has no limit on failed password attempts

**Label:** defect

**Steps to reproduce**
1. Start the app and open http://127.0.0.1:5000/staff/login
2. Enter username `staff01` and a wrong password such as `bad1`. Click Login.
3. Repeat step 2 at least 10 times with different wrong passwords.

**Expected result:** After several failed attempts (for example 5) the login is blocked for a short time.

**Actual result:** Every attempt only shows "Invalid username or password." and the next attempt is accepted. There is no limit.

**Note:** No written requirement asks for a lockout. This is reported as a security weakness under the intent of REQ-NF05 (protect staff pages).

**Severity:** Low

**Priority:** Low

**Tag where found:** m4

**Screenshot:** attach `DEF-04.png` (the login page showing the error after many attempts)
