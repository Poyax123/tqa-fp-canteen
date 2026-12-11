<<<<<<< HEAD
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

# Milestone 4: what to do (step by step)

## A. Put the files in your repository
1. Copy everything from this package into your repository folder (merge folders; replace the old `app/` skeleton if asked).
2. Open `README.md`. Delete your old "How to run" section and paste in the text from `README-additions.md`.
3. Open Command Prompt in the repo folder and check the app starts:
   - `pip install -r app/requirements.txt`
   - `python app/seed.py`
   - `python app/app.py`
   - open http://127.0.0.1:5000

## B. Unit tests (screenshot needed)
1. Stop the app (Ctrl+C) or open a new Command Prompt.
2. Run: `python -m pytest tests/unit -v`
3. Take a screenshot showing "58 passed". Save it as `docs/evidence/unit-tests-pass.png`.

## C. Run the 24 functional test cases by hand
1. Open `docs/test-cases.xlsx`. Work on TC-F01 to TC-F24 (the yellow cells).
2. Before each test case run `python app/seed.py` and restart the app (stop with Ctrl+C, then `python app/app.py`), so the data is fresh. Staff login: `staff01` / `Canteen123`.
3. Follow the Steps column in the browser. Write what you really saw in "Actual result" and set Status to Pass, Fail, or Blocked.
4. Take a screenshot of every Fail and of at least 5 Pass cases. Save in `docs/evidence/` as `TC-F05_pass.png` or `TC-F05_fail.png` and type the file name in the Evidence column.

## D. Log defects as GitHub Issues
1. In your repo on GitHub create a label called `defect` (Issues > Labels > New label).
2. Reproduce each draft in `docs/defects/` yourself. Only log the ones you can reproduce.
3. For each, click New issue, copy the title and text from the draft, attach your own screenshot, add the label `defect`, and submit.
4. Add anything else you find while testing. At least 3 issues are needed.

## E. Finish
1. Send me the filled `test-cases.xlsx`, your screenshots, and your issue links. I will update the RTM and build `FP-M4-G<number>.pdf`.
2. Then: `git add .`, `git commit -m "Milestone 4"`, `git push`, `git tag m4`, `git push origin m4`.

# Milestone 5: what to do (step by step)

## A. Put the files in your repo
1. Copy everything from this package into your repository folder (merge folders).
2. Append the text of `README-additions-m5.md` to your README.md.
3. Do NOT commit `tests/robot/secrets.robot` (the new .gitignore blocks it).

## B. Robot Framework (UI tests)
1. `pip install robotframework robotframework-seleniumlibrary`  (Google Chrome must be installed)
2. Copy `tests/robot/secrets.example.robot` to `tests/robot/secrets.robot`. Edit it: STAFF_USERNAME staff01, STAFF_PASSWORD Canteen123, WRONG_PASSWORD any wrong password.
3. Window 1 (project folder): `python app/seed.py` then `python app/app.py` and leave it running.
4. Window 2 (project folder): `robot --outputdir evidence/m5 tests/robot`
5. Open `evidence/m5/report.html`. It should say 16 tests. Screenshot the report page.
6. Commit `evidence/m5/log.html` and `evidence/m5/report.html` (output.xml is optional).

## C. Postman (API tests)
1. Import both JSON files from `tests/postman/` (see README-additions-m5.md). Set the current value of staffPassword.
2. `python app/seed.py`, start the app, then run the collection with the Collection Runner. All 10 requests should show green tests.
3. Screenshot the run results page (requests, passed tests, response times).

## D. Non-functional tests (fill in docs/m5-worksheet.xlsx)
1. Lighthouse on 2 pages (sheet "Lighthouse"): record the scores and top issues, take screenshots.
2. Heuristic evaluation (sheet "Heuristics"): at least 5 heuristics, each with a rating, a finding, and a screenshot.
3. One more NF test (sheet "Other NF tests"): the 360 px check, plus the Postman response time check.

## E. Defects and finish
1. If you find a real new problem, log it as a GitHub Issue with the `defect` label and a screenshot.
2. Send me: the Robot report screenshot, the Postman run screenshot, your filled worksheet, all screenshots, and any new issue links. I will update the RTM and build FP-M5-G1.pdf.
3. Then: `git add .`, `git commit -m "Milestone 5"`, `git push`, `git tag m5`, `git push origin m5`.

## Run the Robot Framework UI tests

1. Install: `pip install robotframework robotframework-seleniumlibrary` (Google Chrome must be installed).
2. Copy `tests/robot/secrets.example.robot` to `tests/robot/secrets.robot` and put the real staff login in it. This file is in `.gitignore` and is never committed.
3. Start the app in one window: `python app/app.py`
4. In a second window, from the project folder: `robot --outputdir evidence/m5 tests/robot`
5. Open `evidence/m5/report.html` and `evidence/m5/log.html` to see the results. Each test reloads the sample data first (it runs `python app/seed.py`).

Run only the smoke tests: `robot --include smoke --outputdir evidence/m5-smoke tests/robot`

## Run the Postman API tests

1. In Postman choose Import and select `tests/postman/canteen.postman_collection.json` and `tests/postman/canteen.postman_environment.json`.
2. Pick the environment "Campus Canteen Local" and set the current value of `staffPassword` (it is not stored in the exported file).
3. Run `python app/seed.py`, start the app, then run the collection with the Collection Runner (all 10 requests).
=======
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

# Milestone 4: what to do (step by step)

## A. Put the files in your repository
1. Copy everything from this package into your repository folder (merge folders; replace the old `app/` skeleton if asked).
2. Open `README.md`. Delete your old "How to run" section and paste in the text from `README-additions.md`.
3. Open Command Prompt in the repo folder and check the app starts:
   - `pip install -r app/requirements.txt`
   - `python app/seed.py`
   - `python app/app.py`
   - open http://127.0.0.1:5000

## B. Unit tests (screenshot needed)
1. Stop the app (Ctrl+C) or open a new Command Prompt.
2. Run: `python -m pytest tests/unit -v`
3. Take a screenshot showing "58 passed". Save it as `docs/evidence/unit-tests-pass.png`.

## C. Run the 24 functional test cases by hand
1. Open `docs/test-cases.xlsx`. Work on TC-F01 to TC-F24 (the yellow cells).
2. Before each test case run `python app/seed.py` and restart the app (stop with Ctrl+C, then `python app/app.py`), so the data is fresh. Staff login: `staff01` / `Canteen123`.
3. Follow the Steps column in the browser. Write what you really saw in "Actual result" and set Status to Pass, Fail, or Blocked.
4. Take a screenshot of every Fail and of at least 5 Pass cases. Save in `docs/evidence/` as `TC-F05_pass.png` or `TC-F05_fail.png` and type the file name in the Evidence column.

## D. Log defects as GitHub Issues
1. In your repo on GitHub create a label called `defect` (Issues > Labels > New label).
2. Reproduce each draft in `docs/defects/` yourself. Only log the ones you can reproduce.
3. For each, click New issue, copy the title and text from the draft, attach your own screenshot, add the label `defect`, and submit.
4. Add anything else you find while testing. At least 3 issues are needed.

## E. Finish
1. Send me the filled `test-cases.xlsx`, your screenshots, and your issue links. I will update the RTM and build `FP-M4-G<number>.pdf`.
2. Then: `git add .`, `git commit -m "Milestone 4"`, `git push`, `git tag m4`, `git push origin m4`.

# Milestone 5: what to do (step by step)

## A. Put the files in your repo
1. Copy everything from this package into your repository folder (merge folders).
2. Append the text of `README-additions-m5.md` to your README.md.
3. Do NOT commit `tests/robot/secrets.robot` (the new .gitignore blocks it).

## B. Robot Framework (UI tests)
1. `pip install robotframework robotframework-seleniumlibrary`  (Google Chrome must be installed)
2. Copy `tests/robot/secrets.example.robot` to `tests/robot/secrets.robot`. Edit it: STAFF_USERNAME staff01, STAFF_PASSWORD Canteen123, WRONG_PASSWORD any wrong password.
3. Window 1 (project folder): `python app/seed.py` then `python app/app.py` and leave it running.
4. Window 2 (project folder): `robot --outputdir evidence/m5 tests/robot`
5. Open `evidence/m5/report.html`. It should say 16 tests. Screenshot the report page.
6. Commit `evidence/m5/log.html` and `evidence/m5/report.html` (output.xml is optional).

## C. Postman (API tests)
1. Import both JSON files from `tests/postman/` (see README-additions-m5.md). Set the current value of staffPassword.
2. `python app/seed.py`, start the app, then run the collection with the Collection Runner. All 10 requests should show green tests.
3. Screenshot the run results page (requests, passed tests, response times).

## D. Non-functional tests (fill in docs/m5-worksheet.xlsx)
1. Lighthouse on 2 pages (sheet "Lighthouse"): record the scores and top issues, take screenshots.
2. Heuristic evaluation (sheet "Heuristics"): at least 5 heuristics, each with a rating, a finding, and a screenshot.
3. One more NF test (sheet "Other NF tests"): the 360 px check, plus the Postman response time check.

## E. Defects and finish
1. If you find a real new problem, log it as a GitHub Issue with the `defect` label and a screenshot.
2. Send me: the Robot report screenshot, the Postman run screenshot, your filled worksheet, all screenshots, and any new issue links. I will update the RTM and build FP-M5-G1.pdf.
3. Then: `git add .`, `git commit -m "Milestone 5"`, `git push`, `git tag m5`, `git push origin m5`.

## Run the Robot Framework UI tests

1. Install: `pip install robotframework robotframework-seleniumlibrary` (Google Chrome must be installed).
2. Copy `tests/robot/secrets.example.robot` to `tests/robot/secrets.robot` and put the real staff login in it. This file is in `.gitignore` and is never committed.
3. Start the app in one window: `python app/app.py`
4. In a second window, from the project folder: `robot --outputdir evidence/m5 tests/robot`
5. Open `evidence/m5/report.html` and `evidence/m5/log.html` to see the results. Each test reloads the sample data first (it runs `python app/seed.py`).

Run only the smoke tests: `robot --include smoke --outputdir evidence/m5-smoke tests/robot`

## Run the Postman API tests

1. In Postman choose Import and select `tests/postman/canteen.postman_collection.json` and `tests/postman/canteen.postman_environment.json`.
2. Pick the environment "Campus Canteen Local" and set the current value of `staffPassword` (it is not stored in the exported file).
3. Run `python app/seed.py`, start the app, then run the collection with the Collection Runner (all 10 requests).
>>>>>>> 0e8105b (Milestone 5)

## Final version (tag `final`)

### Fixes since version 1
| Issue | Problem | Fix |
|---|---|---|
| #6 | Remove from cart crashed (HTTP 500) when item_id was not a number | `logic.parse_id`, used by the cart routes |
| #7 | Track your order crashed on special digits such as the superscript 2 | the order number is read with `logic.parse_id` |
| #8 | Menu names that differ only by capital letters were accepted | `logic.normalize_name` and `COLLATE NOCASE` in the schema |
| #9 | No limit on wrong staff passwords | `logic.LoginThrottle`: 5 wrong passwords block the login for 60 seconds |

After pulling these changes, run `python app/seed.py` once to rebuild the database (the schema changed).

### Run all tests
1. Unit tests: `python -m pytest tests/unit -v`
2. UI tests (app running in another window): `robot --outputdir evidence/final tests/robot`
3. API tests: run the collection in `tests/postman/` with the Postman Collection Runner (environment `Campus Canteen Local`).

Final results and evidence are in `evidence/final/` and in the final documentation PDF.

### Known limitations
- State-changing form requests have no CSRF token (not logged as a defect; recommended in the test summary).
- Student orders cannot be cancelled or edited after they are placed.