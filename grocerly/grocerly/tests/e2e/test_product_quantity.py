"""
The quantity box on the product page (UC-06; review of PR #33).

The up and down arrows are handled by static/assets/js/shop.js, so only a browser
shows what number they put in the box. The customer may type a number first and
then use the arrows; the arrows must start from what is in the box.
"""

import pytest
from django.urls import reverse

pytestmark = [pytest.mark.e2e, pytest.mark.django_db(transaction=True)]


def open_product_page(browser, live_server, product):
    page = browser.new_context().new_page()
    page.goto(live_server.url + reverse("core:product-detail", args=[product.p_id]))
    return page, page.locator(".detail-qty .qty-val")


def test_quantity_arrows_start_from_the_number_typed_in_the_box(browser, live_server, product):
    page, box = open_product_page(browser, live_server, product)

    box.fill("5")
    page.click(".detail-qty .qty-up")
    after_up = box.input_value()
    page.click(".detail-qty .qty-down")
    page.click(".detail-qty .qty-down")

    assert after_up == "6"
    assert box.input_value() == "4"


def test_quantity_down_arrow_stops_at_one(browser, live_server, product):
    page, box = open_product_page(browser, live_server, product)

    box.fill("1")
    page.click(".detail-qty .qty-down")

    assert box.input_value() == "1"
