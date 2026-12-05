"""
The banner at the top of the home page (L-96).

Each banner slide has a photo on its right side. The Vietnamese title and text are
longer than the theme's English ones, and before L-96 they ran across the photo:
"trong" and "giỏ giúp bạn" sat on the vegetables. The slider is built by script and
the photo is a CSS background, so only a browser shows where the text ends.
"""

import pytest

pytestmark = [pytest.mark.e2e, pytest.mark.django_db(transaction=True)]

# Both banner images are 2376 x 807 px, and their photo (bag, leaf, fruit) starts
# at 60% of the image width. The CSS scales the image to the slide height and
# centres it, so the photo starts 10% of the scaled image width right of the
# slide centre.
IMAGE_WIDTH_PER_HEIGHT = 2376 / 807
PHOTO_STARTS_IN_IMAGE = 0.60


def measure_slide(browser, live_server, width, slide):
    page = browser.new_context(viewport={"width": width, "height": 900}).new_page()
    page.goto(live_server.url + "/vi/", wait_until="load")
    # The title uses a web font wider than the fallback, and the slides exist only
    # once the slider script has run: measure after both.
    page.evaluate("document.fonts.ready.then(() => true)")
    page.wait_for_selector(".hero-slider-1.slick-initialized")
    page.evaluate(f"$('.hero-slider-1').slick('slickPause'); $('.hero-slider-1').slick('slickGoTo', {slide}, true)")
    return page.evaluate(
        """() => {
            const text = document.querySelector('.slick-current .slider-content');
            const slide = text.closest('.single-hero-slider').getBoundingClientRect();
            const box = text.getBoundingClientRect();
            return {
                slide_width: slide.width,
                slide_height: slide.height,
                text_right: box.right - slide.left,
                // the box stops at its max-width; a word longer than that spills out
                // of it, and only the scroll width shows the spill
                text_spills_out: text.scrollWidth > text.clientWidth,
                fits_height: box.top >= slide.top && box.bottom <= slide.bottom,
            };
        }"""
    )


@pytest.mark.parametrize("width", [1920, 1536, 1272, 768, 576, 375])
@pytest.mark.parametrize("slide", [0, 1])
def test_banner_text_stops_before_the_photo(browser, live_server, width, slide):
    m = measure_slide(browser, live_server, width, slide)
    image_width = m["slide_height"] * IMAGE_WIDTH_PER_HEIGHT
    photo_left = m["slide_width"] / 2 + (PHOTO_STARTS_IN_IMAGE - 0.5) * image_width

    assert m["text_right"] <= photo_left
    assert not m["text_spills_out"]
    assert m["fits_height"]
