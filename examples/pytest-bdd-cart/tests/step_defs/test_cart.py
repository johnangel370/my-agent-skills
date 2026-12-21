import pytest
from pytest_bdd import scenarios, given, when, then, parsers

scenarios("cart.feature")

class Cart:
    def __init__(self): self.items=[]
    def total(self): return sum(self.items)
    def checkout(self):
        t=self.total(); return int(t*0.9) if t>=1000 else t

@given("一個空的購物車", target_fixture="cart")
def empty_cart(): return Cart()

@given(parsers.parse("購物車有總額 {total:d} 元的商品"))
def add_total(cart, total): cart.items.append(total)

@when("加入以下商品")
def add_items(cart, datatable):
    header, *rows = datatable
    for r in rows: cart.items.append(int(dict(zip(header,r))["price"]))

@when("結帳", target_fixture="payable")
def checkout(cart): return cart.checkout()

@then(parsers.parse("應付金額為 {pay:d} 元"))
def check(payable, pay): assert payable == pay
