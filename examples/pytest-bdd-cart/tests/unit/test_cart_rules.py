import pytest

from cart import Cart


@pytest.mark.parametrize(
    "total, pay",
    [
        (999, 999),    # 差 1 元，不打折
        (1000, 900),   # 剛好達標
        (1001, 900),   # 900.9 捨去
    ],
)
def test_discount_boundaries(total, pay):
    cart = Cart()
    cart.add(total)
    assert cart.checkout() == pay
