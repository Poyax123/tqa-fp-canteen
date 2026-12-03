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
