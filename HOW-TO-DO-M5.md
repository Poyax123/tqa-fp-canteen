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
