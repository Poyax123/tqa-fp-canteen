*** Settings ***
Documentation     Shared settings and user keywords for the Campus Canteen UI tests.
Library           SeleniumLibrary
Library           Process
Library           OperatingSystem
Resource          secrets.robot

*** Variables ***
${BASE_URL}          http://127.0.0.1:5000
${PYTHON}            python
${HEADLESS}          ${False}
${CHROME_BINARY}     ${EMPTY}
${INVALID_STATUS}    Invalid status change. An order must go pending > ready > claimed.

*** Keywords ***
Click And Wait For Reload
    [Documentation]    Click a submit button and wait until the next page has loaded.
    [Arguments]    ${locator}
    Execute Javascript    window.__before_click = true;
    Click Element    ${locator}
    Wait For Condition    return window.__before_click === undefined    timeout=10s

Reset Database
    [Documentation]    Reload the sample data so every test starts from the same state.
    ${result}=    Run Process    ${PYTHON}    app/seed.py    cwd=${EXECDIR}
    Should Be Equal As Integers    ${result.rc}    0    seed.py failed: ${result.stderr}

Open Canteen
    [Documentation]    Open the browser on the student home page.
    ${options}=    Evaluate    selenium.webdriver.ChromeOptions()    modules=selenium.webdriver
    IF    ${HEADLESS}
        Call Method    ${options}    add_argument    --headless\=new
        Call Method    ${options}    add_argument    --no-sandbox
        Call Method    ${options}    add_argument    --disable-gpu
        Call Method    ${options}    add_argument    --disable-dev-shm-usage
    END
    IF    '${CHROME_BINARY}' != ''
        Evaluate    setattr($options, 'binary_location', $CHROME_BINARY)
    END
    Open Browser    ${BASE_URL}    chrome    options=${options}
    Set Window Size    1280    900

Start Fresh Session
    Reset Database
    Open Canteen

Start Staff Session
    Start Fresh Session
    Login As Staff

Add To Cart
    [Arguments]    ${item_id}    ${quantity}
    Input Text    id=qty-${item_id}    ${quantity}
    Click And Wait For Reload    id=add-${item_id}

Message Should Be
    [Arguments]    ${expected}
    Element Text Should Be    id=message    ${expected}

Cart Total Should Be
    [Arguments]    ${expected}
    Element Text Should Be    id=cart-total    ${expected}

Place Order As
    [Arguments]    ${student_name}
    Input Text    id=student-name    ${student_name}
    Click And Wait For Reload    id=place-order

Menu Row Should Contain
    [Arguments]    ${item_name}    @{expected_texts}
    ${row}=    Get Text    xpath=//table[@id='menu-table']//tr[td[normalize-space()='${item_name}']]
    FOR    ${text}    IN    @{expected_texts}
        Should Contain    ${row}    ${text}
    END

Login As
    [Arguments]    ${username}    ${password}
    Go To    ${BASE_URL}/staff/login
    Input Text    id=username    ${username}
    Input Password    id=password    ${password}
    Click And Wait For Reload    id=login

Login As Staff
    Login As    ${STAFF_USERNAME}    ${STAFF_PASSWORD}
    Location Should Contain    /staff/orders

Order Status Should Be
    [Arguments]    ${order_id}    ${expected_status}
    Element Text Should Be    css=#order-${order_id} .badge    ${expected_status}

Add Menu Item Should Show
    [Documentation]    Template keyword: add an item on the staff Menu page and check the message.
    [Arguments]    ${name}    ${price}    ${stock}    ${expected_message}
    Go To    ${BASE_URL}/staff/menu
    Input Text    id=new-name    ${name}
    Input Text    id=new-price    ${price}
    Input Text    id=new-stock    ${stock}
    Click And Wait For Reload    id=save-new
    Message Should Be    ${expected_message}

Add Item To Cart Should Show
    [Documentation]    Template keyword: add an item to the cart on the student page and check the message.
    [Arguments]    ${item_id}    ${quantity}    ${expected_message}
    Go To    ${BASE_URL}
    Add To Cart    ${item_id}    ${quantity}
    Message Should Be    ${expected_message}

Post Form And Get Status
    [Documentation]    Send a form POST from the browser (like a hand-made request) and return the final HTTP status.
    [Arguments]    ${path}    ${body}
    ${status}=    Execute Async Javascript
    ...    var done = arguments[arguments.length - 1]; fetch('${path}', {method: 'POST', headers: {'Content-Type': 'application/x-www-form-urlencoded'}, body: '${body}'}).then(function (r) { done(r.status); }).catch(function () { done(-1); });
    RETURN    ${status}
