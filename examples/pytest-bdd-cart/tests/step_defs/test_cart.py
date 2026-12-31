from pytest_bdd import given, parsers, scenarios, then, when

from cart import Cart

scenarios("cart.feature")


@given("一個空的購物車", target_fixture="cart")
def empty_cart():
    return Cart()


@given(parsers.parse("購物車有總額 {total:d} 元的商品"))
def add_total(cart, total):
    cart.add(total)


@given("購物車有以下商品")
def add_items(cart, datatable):
    header, *rows = datatable
    for row in rows:
        item = dict(zip(header, row))
        cart.add(int(item["price"]))


@when("結帳", target_fixture="payable")
def checkout(cart):
    return cart.checkout()


@then(parsers.parse("應付金額為 {pay:d} 元"))
def check_payable(payable, pay):
    assert payable == pay
