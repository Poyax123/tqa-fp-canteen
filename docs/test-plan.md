# Campus Canteen - Milestone 3 Test Plan

Group FP-G__ | Repository: tqa-fp-campus-canteen | Tag: m3

## 1. Test items and scope

The test item is the Campus Canteen pre-order web application: a menu with stock, a cart with a running total, pre-orders with a status (pending, ready, claimed), staff tools for orders and menu, and a daily sales summary. The build under test is the one tagged for each milestone in the repository tqa-fp-campus-canteen.

| In scope | Requirement IDs |
|---|---|
| Student features: menu with stock, cart, sold-out items, placing a pre-order, checking order status | REQ-F01 to REQ-F08 |
| Staff features: order list, status updates (pending, ready, claimed), menu and stock management | REQ-F09 to REQ-F11 |
| Daily sales summary, including the day with no orders | REQ-F12, REQ-F13 |
| Performance: menu load, cart update, order confirmation, sales summary load | REQ-NF01 to REQ-NF04 |
| Security basics: staff pages require login | REQ-NF05 |
| Responsiveness (360 px screen) and price display format | REQ-NF06, REQ-NF07 |

Out of scope: online payment; real student or university accounts; email or SMS notifications; browsers other than Chrome and Firefox; load testing above 500 orders per day; native mobile apps; and anything that is not written as a requirement above.

## 2. Test levels

| Level | What is tested | How |
|---|---|---|
| Unit | Small pieces of logic: stock check, cart total calculation, order status rules | The Developer writes unit tests in the app's language (for example pytest for Python). These are not part of the listed test cases. |
| Integration / API | The JSON endpoints and the data they read and write (menu, orders, order status, sales) | Postman collection with automated checks for status code and response body (TC-API01 to TC-API08). |
| System | The whole web application through the browser, from the student and staff points of view | Robot Framework automated UI tests (12 cases) plus manual test cases (TC-F, TC-NF). |
| Acceptance | The three main use cases: UC-01 Place pre-order, UC-02 Update order status, UC-03 View daily sales summary | The group walks through each use case with the sample data. Acceptance passes when all High priority test cases pass. |

## 3. Test types

| Test type | What it covers | Tool |
|---|---|---|
| Functional, manual | Features, negative inputs, and boundary values that are not worth automating | Test case sheet (Excel), browser |
| Functional, automated | Repeatable UI checks: menu, cart, ordering, status changes, login | Robot Framework with a browser library |
| API, automated | Endpoints, status codes, JSON content, error messages | Postman collection and tests |
| Non-functional: performance | Load and response times (REQ-NF01 to REQ-NF04) | Chrome DevTools (Network, Performance), Lighthouse |
| Non-functional: responsiveness and usability | 360 px layout, clear labels and messages, price format | Chrome DevTools device toolbar, Lighthouse accessibility, heuristic review |
| Non-functional: security basics | Login required for staff pages; wrong password rejected | Manual check and one automated Robot case (TC-NF05) |
| Defect tracking and traceability | Reporting and following defects and requirement coverage | GitHub Issues; rtm.xlsx |

## 4. Test environment

| Item | Details |
|---|---|
| Operating system | Windows 11 or macOS on each member's laptop |
| Browsers | Google Chrome (latest) and Mozilla Firefox (latest) |
| Tools | Python 3.11 or newer; Robot Framework 7.x with a browser library; Postman desktop (latest); Git and GitHub; Excel or Google Sheets. Exact versions are recorded in the README at the start of Milestone 4. |
| Application | Runs locally using the "How to run" steps in the README (for example http://127.0.0.1:5000) |
| Test data: menu | Chicken Adobo 55.00 stock 12; Pancit Canton 40.00 stock 5; Fried Egg 15.00 stock 0; Iced Tea 20.00 stock 30 |
| Test data: orders and users | Sample orders 100 (claimed), 101 (pending), 102 (ready), 103 (pending); staff account staff01; extra data sets of 50 menu items and 500 orders for the performance tests |
| Data reset | The database is reset to this sample data before every test run, because placing orders reduces stock |

## 5. Entry and exit criteria

Entry criteria (testing of a milestone starts when all are true):

- The application starts by following the README "How to run" steps.
- All members have reviewed the test cases and the sample test data is loaded.
- Tools in the test environment are installed on every tester's laptop.

Exit criteria (testing is finished when all are true):

- At least 90% of the test cases have been run and pass.
- All High priority test cases pass.
- No Critical defect is open and no more than 2 Major defects are open.
- Every requirement has at least one executed test case and the RTM statuses are updated.

Suspension: testing stops if the application cannot start or staff login is broken, and resumes when the Developer fixes it.

## 6. Roles and responsibilities

| Role | Member | Owns |
|---|---|---|
| Test Lead | [Full name] | Test plan, RTM, defect triage, progress tracking, final test report, repository tags |
| Developer | [Full name] | Application and README, unit tests, sample data and reset script, fixing defects |
| Automation Tester | [Full name] | Robot Framework UI suite (12 cases) and Postman collection (8 cases) |
| Manual and Non-Functional Tester | [Full name] | Manual test cases, performance, responsiveness, and usability checks, defect reports |

In a group of 3, the Test Lead also takes the Manual and Non-Functional Tester role.

## 7. Schedule

| Milestone | Planned work | Output |
|---|---|---|
| Milestone 3 | Write the test plan, 39 test cases, and the RTM | Test plan PDF, test-cases.xlsx, rtm.xlsx, tag m3 |
| Milestone 4 | Prepare the environment and test data; run the manual functional tests; build the Robot Framework UI automation (12 cases); report defects | Robot test files, first defect list, updated RTM |
| Milestone 5 | Build the Postman API collection (8 cases); run the non-functional tests; retest fixed defects | Postman collection, non-functional results, updated RTM |
| Milestone 6 | Full regression run of all cases; update all RTM statuses; check the exit criteria; write the final test report | Final test report and RTM, tag m6 |

## 8. Risks

| Risk | How we reduce it |
|---|---|
| Changes to the app break the automated UI tests | Agree on fixed element IDs and names with the Developer; rerun the automated suite after every merge. |
| A team member is unavailable or the workload is uneven | Every role has a backup person; tasks are tracked in GitHub Issues; a short weekly check-in. |
| Not enough time to automate everything | Automate High priority and repeatable cases first; keep the rest manual. |
| The app is incomplete or unstable when testing starts | Agree on the order of features with the Developer; use the entry criteria; test finished features first. |
| Test data changes between runs (stock goes down after orders) | Use a reset script to load the sample data before every run. |
| Performance results differ between laptops | Measure 3 times on the same laptop and report the slowest result. |
