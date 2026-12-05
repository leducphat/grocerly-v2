"""
The stock box on the staff product list (UC-19; L-91, L-101).

L-91 gave the box a label and at least 5rem, and let the save button go under it
when the column is narrower than both. On a 1920 px laptop at 150% display scaling
(1280 CSS pixels) the column was still too narrow for the box and the theme's wide
button, so the button fell under the box on every row (L-101). Only a browser lays the row
out, so only a browser test can see it.
"""

import pytest
from django.urls import reverse

pytestmark = [pytest.mark.e2e, pytest.mark.django_db(transaction=True)]

# 1536 is a 1920 px laptop at 125%, 1280 the same screen at 150% (L-101 was seen
# there). From 1200 px the column has 124 px: the 5rem box, the gap and the 32 px
# button fit. Below that (91 px at 992) they cannot, so the button may still go under
# the box, as L-91 allows on phones and tablets.
DESKTOP_WIDTHS = [1200, 1280, 1366, 1440, 1536, 1920]
NARROW_WIDTHS = [375, 768, 992]


def measure_stock_box(sign_in, staff, live_server, width):
    context = sign_in(staff)
    page = context.new_page()
    page.set_viewport_size({"width": width, "height": 900})
    page.goto(live_server.url + reverse("useradmin:dashboard-products"), wait_until="load")
    page.evaluate("document.fonts.ready.then(() => true)")
    # One script run, so every number comes from the same layout.
    return page.locator(".col-stock").first.evaluate(
        """col => {
            const input = col.querySelector('input');
            const button = col.querySelector('button');
            const box = input.getBoundingClientRect();
            const btn = button.getBoundingClientRect();
            const style = getComputedStyle(input);
            const text = input.clientWidth - parseFloat(style.paddingLeft) - parseFloat(style.paddingRight);
            const probe = document.createElement('span');
            probe.style.font = style.font;
            probe.textContent = '99999';
            document.body.appendChild(probe);
            const five_digits = probe.getBoundingClientRect().width;
            probe.remove();
            return {
                button_below_box: btn.top - box.top,
                button_right: btn.right,
                column_right: col.getBoundingClientRect().right,
                text_room: text,
                five_digits: five_digits,
            };
        }"""
    )


@pytest.mark.parametrize("width", DESKTOP_WIDTHS)
def test_save_button_sits_beside_the_stock_box_on_a_desktop(sign_in, staff, product, live_server, width):
    row = measure_stock_box(sign_in, staff, live_server, width)

    assert row["button_below_box"] == 0, f"the save button fell under the box at {width} px"
    assert row["button_right"] <= row["column_right"] + 0.5, "the button runs out of its column"
    assert row["text_room"] >= row["five_digits"], "five digits no longer fit in the box"


@pytest.mark.parametrize("width", NARROW_WIDTHS)
def test_stock_box_still_holds_five_digits_on_a_narrow_screen(sign_in, staff, product, live_server, width):
    # L-91: on narrow screens the button may go under the box, the box keeps its room.
    row = measure_stock_box(sign_in, staff, live_server, width)

    assert row["text_room"] >= row["five_digits"]
    assert row["button_right"] <= row["column_right"] + 0.5
