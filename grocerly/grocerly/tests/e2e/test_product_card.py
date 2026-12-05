"""
The product card on the home page (UC-03: product list; L-95).

A laptop at 125% display scaling gives the page about 1270-1540 CSS pixels, and the
home page still shows five cards per row. A card is then too narrow for the price
and the "Add" button side by side: before L-95 the browser broke the price, so "₫"
sat alone on the next line, and the button ran over the edge of the card. Only a
browser lays the card out, so only a browser test can see it.
"""

from decimal import Decimal

import pytest

pytestmark = [pytest.mark.e2e, pytest.mark.django_db(transaction=True)]

# The narrowest width measured for a 1920 px laptop screen at 125% and 150% scaling.
LAPTOP_AT_150_PERCENT = {"width": 1272, "height": 800}


@pytest.fixture
def product_on_sale(product):
    """Long prices on both lines: "144.000 ₫" now, "199.000 ₫" before."""
    product.price = Decimal("144000.00")
    product.old_price = Decimal("199000.00")
    product.save()
    return product


def open_first_card(browser, live_server, product):
    page = browser.new_context(viewport=LAPTOP_AT_150_PERCENT).new_page()
    page.goto(live_server.url + "/vi/")
    card = page.locator(".product-cart-wrap").filter(has=page.locator(".product-card-bottom")).first
    card.scroll_into_view_if_needed()
    return page, card


def lines_of(locator):
    """How many lines the text of one element is laid out on."""
    return locator.evaluate("el => el.getClientRects().length")


def test_price_stays_on_one_line_with_its_currency_sign(browser, live_server, product_on_sale):
    page, card = open_first_card(browser, live_server, product_on_sale)
    number = card.locator(f".current-product-price-{product_on_sale.id}")
    sign = number.locator("xpath=following-sibling::span[1]")
    old_price = card.locator(".old-price")

    number_box, sign_box = number.bounding_box(), sign.bounding_box()

    assert sign_box["y"] == number_box["y"], '"₫" fell onto the line under the price'
    assert lines_of(sign) == 1
    assert lines_of(old_price) == 1


def test_add_button_stays_inside_the_card(browser, live_server, product_on_sale):
    page, card = open_first_card(browser, live_server, product_on_sale)

    card_box = card.bounding_box()
    button_box = card.locator(".add-to-cart-btn").bounding_box()

    assert button_box["x"] + button_box["width"] <= card_box["x"] + card_box["width"]
