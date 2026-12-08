*** Settings ***
Documentation     UI tests for the student pages (menu, cart, pre-order, order status).
...               Run from the project folder with the app running on http://127.0.0.1:5000.
Resource          keywords.resource
Test Setup        Start Fresh Session
Test Teardown     Close All Browsers
Force Tags        ui    student

*** Test Cases ***
TC-F01 Menu Shows Name Price And Stock
    [Documentation]    REQ-F01
    [Tags]    smoke    REQ-F01
    Menu Row Should Contain    Chicken Adobo    55.00    12
    Menu Row Should Contain    Pancit Canton    40.00    5
    Menu Row Should Contain    Fried Egg    15.00    Sold out
    Menu Row Should Contain    Iced Tea    20.00    30

TC-F02 Add In-Stock Item To Cart
    [Documentation]    REQ-F02
    [Tags]    REQ-F02
    Add To Cart    1    2
    Message Should Be    Added 2 x Chicken Adobo to the cart.
    Element Should Contain    id=cart    Chicken Adobo
    Cart Total Should Be    110.00

TC-F03 Cart Total For Several Items
    [Documentation]    REQ-F03
    [Tags]    REQ-F03
    Add To Cart    1    2
    Add To Cart    4    1
    Cart Total Should Be    130.00

TC-F05 Quantity Above Stock Is Rejected
    [Documentation]    REQ-F04, negative, just above the limit (Pancit Canton stock is 5)
    [Tags]    REQ-F04    negative    boundary
    Add To Cart    2    6
    Message Should Be    Only 5 left
    Cart Total Should Be    0.00

TC-F06 Quantity Equal To Stock Is Accepted
    [Documentation]    REQ-F04, boundary, at the limit
    [Tags]    REQ-F04    boundary
    Add To Cart    2    5
    Cart Total Should Be    200.00

TC-F07 Sold-Out Item Cannot Be Added
    [Documentation]    REQ-F05
    [Tags]    REQ-F05
    Menu Row Should Contain    Fried Egg    Sold out
    Element Should Be Disabled    id=add-3

TC-F08 Empty Cart Order Is Rejected
    [Documentation]    REQ-F06, negative
    [Tags]    REQ-F06    negative
    Place Order As    Juan Dela Cruz
    Message Should Be    Your cart is empty
    Element Should Not Be Visible    id=order-number

TC-F10 Place A Valid Order
    [Documentation]    REQ-F07
    [Tags]    smoke    REQ-F07
    Add To Cart    1    2
    Place Order As    Juan Dela Cruz
    Element Should Be Visible    id=order-number
    Menu Row Should Contain    Chicken Adobo    10
    Cart Total Should Be    0.00

TC-F11 Student Checks Order Status
    [Documentation]    REQ-F08
    [Tags]    REQ-F08
    Input Text    id=track-order-no    101
    Click And Wait For Reload    id=check-status
    Element Text Should Be    id=order-status    pending

TC-F12 Unknown Order Number Shows Not Found
    [Documentation]    REQ-F08, negative
    [Tags]    REQ-F08    negative
    Input Text    id=track-order-no    99999
    Click And Wait For Reload    id=check-status
    Element Text Should Be    id=track-message    Order not found

TC-F25 Quantity Rules Data Driven
    [Documentation]    REQ-F02, REQ-F04 with boundary values 0, 1, 20, 21 and text.
    [Tags]    REQ-F02    boundary    negative    data-driven
    [Template]    Add Item To Cart Should Show
    # item_id    quantity    expected message
    4    1      Added 1 x Iced Tea to the cart.
    9    20     Added 20 x Mineral Water to the cart.
    4    0      Quantity must be a whole number from 1 to 20.
    8    21     Quantity must be a whole number from 1 to 20.
    8    abc    Quantity must be a whole number from 1 to 20.

TC-F27 Remove From Cart With A Non-Numeric Item Id Does Not Crash
    [Documentation]    Confirmation test for defect #6. Before the fix the server answered HTTP 500.
    [Tags]    REQ-F02    negative    defect-6    regression
    Add To Cart    1    1
    ${status}=    Post Form And Get Status    /cart/remove    item_id=abc
    Should Be Equal As Integers    ${status}    200
    Go To    ${BASE_URL}
    Cart Total Should Be    55.00

TC-F28 Track Order With A Superscript Digit Shows Not Found
    [Documentation]    Confirmation test for defect #7. Before the fix the page showed Internal Server Error.
    [Tags]    REQ-F08    negative    defect-7    regression
    Go To    ${BASE_URL}/?order_no=%C2%B2
    Element Text Should Be    id=track-message    Order not found
