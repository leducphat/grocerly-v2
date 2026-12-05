"""
The category box beside the search field in the page header (UC-05: search; L-97).

The box is a select2 widget, and its arrow is an icon drawn over the right end of the
box. The Vietnamese "Tất cả danh mục" is longer than the theme's "All Categories",
and before L-97 the box kept the width set for the English text: the last letters
ran under the arrow. Only a browser lays out the text and the icon.
"""

import pytest

pytestmark = [pytest.mark.e2e, pytest.mark.django_db(transaction=True)]


def measure_category_box(browser, live_server, width, language):
    page = browser.new_context(viewport={"width": width, "height": 700}).new_page()
    page.goto(f"{live_server.url}/{language}/", wait_until="load")
    # The text uses a web font wider than the fallback: measure after it.
    page.evaluate("document.fonts.ready.then(() => true)")
    page.wait_for_selector(".search-style-2 .select2-selection__rendered")
    return page.evaluate(
        """() => {
            const box = document.querySelector('.search-style-2 .select2-selection--single');
            const text = box.querySelector('.select2-selection__rendered');
            const arrow = box.querySelector('.select2-selection__arrow b');
            // the text node's own box, not the block that holds it
            const range = document.createRange();
            range.selectNodeContents(text);
            return {
                text_right: range.getBoundingClientRect().right,
                arrow_left: arrow.getBoundingClientRect().left,
                text_cut: text.scrollWidth > text.clientWidth,
            };
        }"""
    )


# The header shows the box from 992 px up; below that the page uses a mobile header.
@pytest.mark.parametrize("width", [1920, 1272, 992])
@pytest.mark.parametrize("language", ["vi", "en"])
def test_category_text_stops_before_the_arrow(browser, live_server, width, language):
    m = measure_category_box(browser, live_server, width, language)

    assert m["text_right"] < m["arrow_left"]
    assert not m["text_cut"]
