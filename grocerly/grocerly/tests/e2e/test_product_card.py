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
    page.goto(live_server.url + "/vi/", wait_until="load")
    # The prices use a web font that is wider than the fallback; measure after it.
    page.evaluate("document.fonts.ready.then(() => true)")
    card = page.locator(".product-cart-wrap").filter(has=page.locator(".product-card-bottom")).first
    card.scroll_into_view_if_needed()
    return page, card


def test_price_stays_on_one_line_with_its_currency_sign(browser, live_server, product_on_sale):
    page, card = open_first_card(browser, live_server, product_on_sale)

    # Measured in one script run: the page may still scroll a little while the
    # banner above starts, and two separate measurements would then disagree.
    price = card.locator(".product-price").evaluate(
        """el => {
            const [number, sign] = el.querySelectorAll('span');
            return {
                sign_below_number: sign.getBoundingClientRect().top - number.getBoundingClientRect().top,
                sign_lines: sign.getClientRects().length,
                old_price_lines: el.querySelector('.old-price').getClientRects().length,
            };
        }"""
    )

    assert price["sign_below_number"] == 0, '"₫" fell onto the line under the price'
    assert price["sign_lines"] == 1
    assert price["old_price_lines"] == 1


def test_add_button_stays_inside_the_card(browser, live_server, product_on_sale):
    page, card = open_first_card(browser, live_server, product_on_sale)

    overflow = card.evaluate(
        "el => el.querySelector('.add-to-cart-btn').getBoundingClientRect().right - el.getBoundingClientRect().right"
    )

    assert overflow <= 0
