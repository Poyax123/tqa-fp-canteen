*** Settings ***
Documentation     UI tests for the staff pages (login, orders, menu and stock).
Resource          keywords.resource
Test Setup        Start Fresh Session
Test Teardown     Close All Browsers
Force Tags        ui    staff

*** Test Cases ***
TC-F14 Order Moves From Pending To Ready To Claimed
    [Documentation]    REQ-F10
    [Tags]    REQ-F10
    Login As Staff
    Order Status Should Be    101    pending
    Click And Wait For Reload    id=mark-ready-101
    Order Status Should Be    101    ready
    Click And Wait For Reload    id=mark-claimed-101
    Order Status Should Be    101    claimed

TC-F15 Skipping A Status Is Rejected
    [Documentation]    REQ-F10, negative. The hidden form value is changed to claimed, like a hand-made request.
    [Tags]    REQ-F10    negative
    Login As Staff
    Execute Javascript    document.querySelector('#order-103 input[name="status"]').value = 'claimed';
    Click And Wait For Reload    id=mark-ready-103
    Message Should Be    ${INVALID_STATUS}
    Order Status Should Be    103    pending

TC-F21 Wrong Password Shows Error
    [Documentation]    REQ-NF05, negative
    [Tags]    smoke    REQ-NF05    negative
    Login As    ${STAFF_USERNAME}    ${WRONG_PASSWORD}
    Message Should Be    Invalid username or password.
    Location Should Contain    /staff/login

TC-NF05 Staff Pages Require Login
    [Documentation]    REQ-NF05, security
    [Tags]    smoke    REQ-NF05    security
    FOR    ${page}    IN    orders    menu    sales
        Go To    ${BASE_URL}/staff/${page}
        Location Should Contain    /staff/login
    END

TC-F26 Menu Item Price And Stock Rules Data Driven
    [Documentation]    REQ-F11 with boundary values: stock 0, 999, 1000, -1; price 0.00, 0.01, 9999.99, 10000.00.
    [Tags]    REQ-F11    boundary    negative    data-driven
    [Setup]    Start Staff Session
    [Template]    Add Menu Item Should Show
    # name    price    stock    expected message
    Stock 0 Item       5.00       0       Saved Stock 0 Item.
    Stock 999 Item     5.00       999     Saved Stock 999 Item.
    Stock 1000 Item    5.00       1000    Stock must be a whole number from 0 to 999.
    Stock Minus Item   5.00       -1      Stock must be a whole number from 0 to 999.
    Price 0.00 Item    0.00       10      Price must be greater than 0 and at most 9999.99, with up to 2 decimal places.
    Price 0.01 Item    0.01       10      Saved Price 0.01 Item.
    Price Max Item     9999.99    10      Saved Price Max Item.
    Price Over Item    10000.00   10      Price must be greater than 0 and at most 9999.99, with up to 2 decimal places.

TC-F29 Duplicate Menu Item Name With Different Capitals Is Rejected
    [Documentation]    Confirmation test for defect #8. Before the fix chicken adobo was saved as a second item.
    [Tags]    REQ-F11    negative    defect-8    regression
    [Setup]    Start Staff Session
    Add Menu Item Should Show    chicken adobo    10    5    An item with this name already exists.
    Go To    ${BASE_URL}
    ${count}=    Get Element Count    xpath=//table[@id='menu-table']//td[@class='item-name'][translate(normalize-space(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz')='chicken adobo']
    Should Be Equal As Integers    ${count}    1

TC-F30 Login Is Blocked After Five Wrong Passwords
    [Documentation]    Confirmation test for defect #9. A throw-away username is used so staff01 is not blocked for the other tests.
    [Tags]    REQ-NF05    negative    security    defect-9    regression
    ${suffix}=    Evaluate    random.randint(1000, 9999)    modules=random
    ${user}=    Set Variable    locktest${suffix}
    FOR    ${attempt}    IN RANGE    5
        Login As    ${user}    ${WRONG_PASSWORD}
        Message Should Be    Invalid username or password.
    END
    Login As    ${user}    ${WRONG_PASSWORD}
    Element Should Contain    id=message    Too many failed attempts. Try again in
