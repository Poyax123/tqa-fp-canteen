**Title:** Menu item names that differ only by capital letters are accepted as duplicates

**Label:** defect

**Steps to reproduce**
1. Start the app and log in at http://127.0.0.1:5000/staff/login with `staff01` / `Canteen123`.
2. Open Menu. In "Add menu item" enter name `chicken adobo`, price `10`, stock `5`.
3. Click Save.
4. Open the student menu at http://127.0.0.1:5000

**Expected result:** The item is rejected with the message "An item with this name already exists." because "Chicken Adobo" is already on the menu (item names must be unique, see the data model).

**Actual result:** The message "Saved chicken adobo." is shown, and the student menu now lists both "Chicken Adobo" and "chicken adobo".

**Severity:** Low (the menu becomes confusing, but orders still work)

**Priority:** Medium

**Tag where found:** m4

**Screenshot:** attach `DEF-03.png` (the success message and the student menu with two similar items)
