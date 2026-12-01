"""
Header, menus and footer of the store pages, and the customer's account page (L-93).

Every link of a menu leads to a page the person looking at it can use: a guest is
offered to sign in, a signed-in customer their account and a way to sign out, in
the desktop menu, the phone menu and the footer alike. No menu of the store links
to the staff pages: a customer clicking it only got two messages that contradict
each other, and the staff never see the store pages (RestrictStaffMiddleware).
"""

import pytest
from django.urls import reverse
from django.utils import translation

pytestmark = pytest.mark.django_db

# Where each menu starts and ends in the HTML of a /vi/ page.
MENUS = {
    "account": ("account-dropdown", "</ul>"),
    "phone": ("mobile-header-info-wrap", "site-copyright"),
    "footer": ('widget-title">Tài khoản', "</ul>"),
}


def menu(page, name):
    start, end = MENUS[name]
    begin = page.index(start)
    return page[begin:page.index(end, begin)]


def home_page(client):
    return client.get(reverse("core:index")).content.decode()


def test_guest_menus_offer_sign_in_and_no_sign_out(client):
    page = home_page(client)

    for name in MENUS:
        assert reverse("userauths:sign-in") in menu(page, name), name
        assert reverse("userauths:sign-out") not in menu(page, name), name
    assert reverse("userauths:sign-up") in menu(page, "account")


def test_customer_menus_offer_the_account_and_no_sign_in(customer_client):
    page = home_page(customer_client)

    for name in MENUS:
        assert reverse("core:dashboard") in menu(page, name), name
        assert reverse("userauths:sign-in") not in menu(page, name), name
    # On a phone the off-canvas menu is the only way to sign out.
    assert reverse("userauths:sign-out") in menu(page, "phone")
    assert reverse("userauths:sign-out") in menu(page, "account")


@pytest.mark.parametrize("signed_in", [False, True])
def test_store_pages_never_link_to_the_staff_pages(client, customer, signed_in):
    if signed_in:
        client.force_login(customer)

    page = home_page(client)

    assert "/useradmin/" not in page


def test_menus_drop_the_links_that_have_no_page_of_their_own(client):
    # Each of these opened the Profile tab of the account page: the shop has no
    # voucher page and no order tracking page.
    with translation.override("en"):
        page = home_page(client)

    for label in ("My Voucher", "Order Tracking", "Track My Order", "Vendor Dashboard"):
        assert label not in page


def test_pages_menu_lists_pages_not_account_links(client):
    page = home_page(client)

    pages_menu = page[page.index('Trang <i class="fi-rs-angle-down">'):]
    pages_menu = pages_menu[:pages_menu.index("</ul>")]

    assert reverse("core:purchase_guide") in pages_menu
    for account_link in ("userauths:sign-in", "userauths:sign-up", "core:dashboard"):
        assert reverse(account_link) not in pages_menu


def test_customer_account_tab_reads_overview_not_the_staff_dashboard(customer_client):
    # The tab used the msgid "Dashboard" of the staff pages, so it read
    # "Bảng điều khiển" (Control panel). It has its own msgid now.
    page = customer_client.get(reverse("core:dashboard")).content.decode()

    assert ">Tổng quan</a>" in page
    assert "Bảng điều khiển" not in page


def test_customer_account_page_has_no_verified_badge(customer_client):
    # Profile.verified is never set anywhere, so every customer read "Not verified".
    page = customer_client.get(reverse("core:dashboard")).content.decode()

    assert "Chưa xác thực" not in page


def test_staff_dashboard_keeps_its_dashboard_label(client, django_user_model, password):
    staff = django_user_model.objects.create_user(
        email="nhanvien@example.com", username="nhanvien", password=password, is_staff=True
    )
    client.force_login(staff)

    page = client.get(reverse("useradmin:dashboard")).content.decode()

    assert "Bảng điều khiển" in page
