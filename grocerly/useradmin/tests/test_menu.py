"""
The side menu of the staff pages (L-102, D-073).

The menu had two items that came from the multi-seller theme or repeated another
page: "Add product", while the product list and the dashboard both have that
button, and "Store page", a seller's profile page with "products you added" that
has no place in a single shop (D-015). Both are gone from the menu; the store page
itself still answers at its URL (D-073).

The menu also lit the right item on two pages only: products and orders lists. On
the dashboard, the reviews page, an order, the add and edit product pages and the
two profile pages no item was lit.
"""

import re

import pytest
from django.urls import reverse

pytestmark = pytest.mark.django_db

ACTIVE_ITEM = re.compile(r'<li class="menu-item active">\s*<a class="menu-link" href="([^"]+)"')


def active_links(page):
    return ACTIVE_ITEM.findall(page)


def test_menu_has_no_add_product_or_store_page_item(staff_client):
    page = staff_client.get(reverse("useradmin:dashboard")).content.decode()
    menu = page.split('<nav>')[1].split('</nav>')[0]

    assert reverse("useradmin:dashboard-add-products") not in menu
    assert reverse("useradmin:shop_page") not in menu


def test_store_page_still_opens_at_its_url(staff_client):
    # D-073: hidden from the menu only, the view, its route and its tests stay.
    response = staff_client.get(reverse("useradmin:shop_page"))

    assert response.status_code == 200


@pytest.mark.parametrize(
    "page_name, lit_item",
    [
        ("dashboard", "dashboard"),
        ("dashboard-products", "dashboard-products"),
        ("dashboard-add-products", "dashboard-products"),
        ("orders", "orders"),
        ("reviews", "reviews"),
        ("settings", "settings"),
        ("change_password", "change_password"),
    ],
)
def test_menu_lights_the_item_of_the_page_being_viewed(staff_client, page_name, lit_item):
    page = staff_client.get(reverse(f"useradmin:{page_name}")).content.decode()

    assert active_links(page) == [reverse(f"useradmin:{lit_item}")]


def test_editing_a_product_lights_the_products_item(staff_client, product):
    url = reverse("useradmin:dashboard-edit-products", args=[product.p_id])

    page = staff_client.get(url).content.decode()

    assert active_links(page) == [reverse("useradmin:dashboard-products")]


def test_an_order_page_lights_the_orders_item(staff_client, order_with_item):
    url = reverse("useradmin:order_detail", args=[order_with_item.oid])

    page = staff_client.get(url).content.decode()

    assert active_links(page) == [reverse("useradmin:orders")]
