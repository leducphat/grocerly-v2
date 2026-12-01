"""
Checkout tests (UC-09, CN-11): shipping information, coupons, cash on delivery,
and orders of other customers. VNPay is tested in test_payment.py.
"""

from decimal import Decimal
from importlib import import_module

import pytest
from django.conf import settings
from django.urls import reverse
from django.utils.html import escape

from core.models import CartOrder, CartOrderItem, Coupon, Product
from core.views import _wait_for_other_checkouts

pytestmark = pytest.mark.django_db

SHIPPING_INFO = {
    "full_name": "Nguyễn Văn A",
    "email": "khachhang@example.com",
    "mobile": "0901234567",
    "address": "1 Võ Văn Ngân",
    "city": "Thủ Đức",
    "state": "TP.HCM",
    "country": "Việt Nam",
}


def submit_shipping_info(client, data=SHIPPING_INFO):
    return client.post(reverse("core:save_checkout_info"), data)


# ---------- Shipping information → order ----------


def test_checkout_requires_sign_in(client):
    response = client.get(reverse("core:checkout-info"))

    assert response.status_code == 302
    assert response.url.startswith(reverse("userauths:sign-in"))


def test_checkout_without_address_creates_no_order(customer_client, product, add_to_cart, error_under_box):
    add_to_cart(customer_client, product)

    response = submit_shipping_info(customer_client, {**SHIPPING_INFO, "address": ""})

    # The page comes back with the error under the address box and keeps what the
    # customer typed; it used to redirect to an empty form (L-50, D-054).
    assert response.status_code == 200
    message = response.context["form"].errors["address"][0]
    assert error_under_box(response.content.decode(), "address", message)
    assert 'value="Nguyễn Văn A"' in response.content.decode()
    assert CartOrder.objects.count() == 0


def test_checkout_creates_unpaid_order_from_cart(customer_client, customer, product, add_to_cart):
    add_to_cart(customer_client, product, qty=2)

    response = submit_shipping_info(customer_client)

    order = CartOrder.objects.get(user=customer)
    assert response.url == reverse("core:checkout", args=[order.oid])
    assert (order.price, order.paid_status) == (Decimal("50000.00"), False)
    item = CartOrderItem.objects.get(order=order)
    assert (item.item, item.quantity, item.total) == (product.title, 2, Decimal("50000.00"))
    assert customer_client.session["pending_order_oid"] == order.oid


def test_submitting_checkout_twice_keeps_one_order(customer_client, product, add_to_cart):
    add_to_cart(customer_client, product)

    submit_shipping_info(customer_client)
    submit_shipping_info(customer_client)

    assert CartOrder.objects.count() == 1
    assert CartOrderItem.objects.count() == 1


def test_checkout_that_waited_reads_the_order_saved_by_the_one_before_it(rf, customer, order):
    # L-24. Two submits at the same moment cannot be run in parallel on the test
    # database (SQLite in memory), so this checks the step that makes the second
    # one reuse the first one's order: after the wait, the request's own copy of
    # the session, read before the wait, is brought up to date from the store.
    session_store = import_module(settings.SESSION_ENGINE).SessionStore
    request = rf.post(reverse("core:save_checkout_info"))
    request.user = customer
    request.session = session_store()
    request.session.create()  # this request's copy: no checkout in progress yet
    stored = session_store(request.session.session_key)
    stored["pending_order_oid"] = order.oid  # saved by the request that went first
    stored.save()

    _wait_for_other_checkouts(request)

    assert request.session["pending_order_oid"] == order.oid


def test_order_total_uses_product_price_not_price_sent_by_browser(
    customer_client, customer, product, add_to_cart
):
    add_to_cart(customer_client, product, qty=2, price="1000")  # real price: 25,000

    submit_shipping_info(customer_client)

    order = CartOrder.objects.get(user=customer)
    assert order.price == product.price * 2


def test_order_quantity_does_not_go_above_stock(customer_client, customer, product, add_to_cart):
    # L-7: the cart is checked again when the order is created, not only when the
    # product is added - the stock may have run down in between.
    add_to_cart(customer_client, product, qty=product.stock_count)
    Product.objects.filter(id=product.id).update(stock_count=3)

    submit_shipping_info(customer_client)

    order = CartOrder.objects.get(user=customer)
    item = CartOrderItem.objects.get(order=order)
    assert (item.quantity, order.price) == (3, product.price * 3)


# ---------- Coupons ----------


def apply_coupon(client, order, code):
    return client.post(reverse("core:checkout", args=[order.oid]), {"code": code})


def test_active_coupon_takes_percentage_off_order(customer_client, order):
    Coupon.objects.create(code="GIAM10", discount=10, active=True)

    apply_coupon(customer_client, order, "GIAM10")

    order.refresh_from_db()
    assert (order.price, order.saved) == (Decimal("45000.00"), Decimal("5000.00"))


def test_same_coupon_is_applied_only_once(customer_client, order):
    Coupon.objects.create(code="GIAM10", discount=10, active=True)

    apply_coupon(customer_client, order, "GIAM10")
    apply_coupon(customer_client, order, "GIAM10")

    order.refresh_from_db()
    assert order.price == Decimal("45000.00")


def test_inactive_coupon_does_not_change_order(customer_client, order):
    Coupon.objects.create(code="HETHAN", discount=50, active=False)

    apply_coupon(customer_client, order, "HETHAN")

    order.refresh_from_db()
    assert order.price == Decimal("50000.00")


# ---------- Cash on delivery ----------


def test_cash_on_delivery_places_order_and_empties_cart(customer_client, customer, product, add_to_cart):
    # TC_05
    add_to_cart(customer_client, product)
    submit_shipping_info(customer_client)
    order = CartOrder.objects.get(user=customer)

    response = customer_client.post(reverse("core:place-cod-order", args=[order.oid]))

    order.refresh_from_db()
    assert response.url == reverse("core:payment-completed", args=[order.oid])
    assert (order.payment_method, order.paid_status) == ("cod", False)  # paid on delivery
    assert "cart_data_obj" not in customer_client.session


def test_customer_cannot_place_order_of_another_customer(client, order, django_user_model, password):
    stranger = django_user_model.objects.create_user(
        email="nguoila@example.com", username="nguoila", password=password
    )
    client.force_login(stranger)

    response = client.post(reverse("core:place-cod-order", args=[order.oid]))

    order.refresh_from_db()
    assert response.url == reverse("core:checkout-info")
    assert order.payment_method == "online"  # unchanged


# ---------- Payment completed page (L-8) ----------


def test_payment_completed_page_does_not_mark_unpaid_order_as_paid(customer_client, order):
    response = customer_client.get(reverse("core:payment-completed", args=[order.oid]))

    order.refresh_from_db()
    assert order.paid_status is False
    assert response.url == reverse("core:checkout", args=[order.oid])  # not the success page


def test_payment_completed_page_shows_online_order_confirmed_by_vnpay(customer_client, order):
    order.paid_status = True  # as vnpay_return leaves it after checking the signature
    order.save()

    response = customer_client.get(reverse("core:payment-completed", args=[order.oid]))

    assert response.status_code == 200


def test_payment_completed_page_shows_unpaid_cod_order(customer_client, customer, product, add_to_cart):
    add_to_cart(customer_client, product)
    submit_shipping_info(customer_client)
    order = CartOrder.objects.get(user=customer)
    customer_client.post(reverse("core:place-cod-order", args=[order.oid]))

    response = customer_client.get(reverse("core:payment-completed", args=[order.oid]))

    order.refresh_from_db()
    assert response.status_code == 200  # COD is paid on delivery, so unpaid is expected here
    assert order.paid_status is False


# ---------- Orders the staff has already handled (D-033, L-12) ----------


def test_cancelled_order_cannot_be_placed_again_as_cod(customer_client, order):
    order.product_status = "cancelled"
    order.save()

    response = customer_client.post(reverse("core:place-cod-order", args=[order.oid]))

    order.refresh_from_db()
    assert response.url == reverse("core:dashboard")
    assert (order.product_status, order.payment_method) == ("cancelled", "online")


def test_checkout_page_of_cancelled_order_sends_customer_to_their_account(customer_client, order):
    order.product_status = "cancelled"
    order.save()

    response = customer_client.get(reverse("core:checkout", args=[order.oid]))

    assert response.url == reverse("core:dashboard")


def test_placing_cod_order_again_does_not_move_shipped_order_back(customer_client, order):
    """L-12: the COD button used to write `processing` over whatever status the
    order had. A shipped order went back, the staff shipped it again, and the stock
    was deducted a second time - the defect L-11 through another door."""
    order.payment_method = "cod"
    order.product_status = "shipped"
    order.save()

    customer_client.post(reverse("core:place-cod-order", args=[order.oid]))

    order.refresh_from_db()
    assert order.product_status == "shipped"


def test_checkout_after_a_cancelled_order_creates_a_new_order(
    customer_client, customer, product, add_to_cart
):
    """The session still remembers the cancelled order as the checkout in progress.
    The next checkout must not write its items into that order."""
    add_to_cart(customer_client, product)
    submit_shipping_info(customer_client)
    cancelled = CartOrder.objects.get(user=customer)
    cancelled.product_status = "cancelled"
    cancelled.save()

    response = submit_shipping_info(customer_client)

    assert CartOrder.objects.filter(user=customer).count() == 2
    new_order = CartOrder.objects.exclude(id=cancelled.id).get()
    assert response.url == reverse("core:checkout", args=[new_order.oid])
    assert new_order.product_status == "processing"


# ---------- An order placed as COD is closed for payment (UC-09, L-88) ----------
# A COD order stays unpaid until delivery, so "not paid" did not stop the checkout
# page from opening again: the customer could take a coupon off a placed order, or
# turn it into an unpaid VNPay order.


@pytest.fixture
def cod_order(order):
    """`order` after the customer pressed the COD button (place_cod_order)."""
    order.payment_method = "cod"
    order.save()
    return order


def test_checkout_page_of_cod_order_goes_to_the_order_placed_page(customer_client, cod_order):
    response = customer_client.get(reverse("core:checkout", args=[cod_order.oid]))

    assert response.url == reverse("core:payment-completed", args=[cod_order.oid])


def test_coupon_cannot_be_applied_to_an_order_placed_as_cod(customer_client, cod_order):
    Coupon.objects.create(code="GIAM10", discount=10, active=True)

    response = apply_coupon(customer_client, cod_order, "GIAM10")

    cod_order.refresh_from_db()
    assert response.url == reverse("core:payment-completed", args=[cod_order.oid])
    assert (cod_order.price, cod_order.saved) == (Decimal("50000.00"), Decimal("0.00"))
    assert not cod_order.coupons.exists()


def test_order_placed_as_cod_cannot_be_turned_into_a_vnpay_order(customer_client, cod_order):
    response = customer_client.get(reverse("core:vnpay_payment", args=[cod_order.oid]))

    cod_order.refresh_from_db()
    assert response.url == reverse("core:payment-completed", args=[cod_order.oid])
    assert cod_order.payment_method == "cod"


def test_order_placed_page_does_not_link_back_to_the_checkout_page(customer_client, cod_order):
    response = customer_client.get(reverse("core:payment-completed", args=[cod_order.oid]))

    assert response.status_code == 200
    assert reverse("core:checkout", args=[cod_order.oid]) not in response.content.decode()


def test_next_checkout_does_not_write_into_an_order_placed_as_cod(
    customer_client, customer, product, add_to_cart
):
    """The session keeps the oid of the checkout in progress until the order-placed
    page opens. If that page never loads (the connection drops right after the COD
    button), the next checkout used to take the COD order as its own and rewrite
    its lines and price."""
    add_to_cart(customer_client, product)
    submit_shipping_info(customer_client)
    placed = CartOrder.objects.get(user=customer)
    customer_client.post(reverse("core:place-cod-order", args=[placed.oid]))  # redirect not followed

    add_to_cart(customer_client, product, qty=3)
    submit_shipping_info(customer_client)

    placed.refresh_from_db()
    assert placed.price == Decimal("25000.00")
    assert CartOrderItem.objects.get(order=placed).quantity == 1
    assert CartOrder.objects.filter(user=customer).count() == 2


def test_checkout_page_of_an_online_order_not_paid_yet_still_opens(customer_client, order):
    # The other side of L-88: an order with no payment method chosen is still in checkout.
    response = customer_client.get(reverse("core:checkout", args=[order.oid]))

    assert response.status_code == 200


# ---------- Order lines know their product (L-25, D-045) ----------


def test_checkout_links_each_order_line_to_its_product(customer_client, product, add_to_cart):
    add_to_cart(customer_client, product, qty=2)

    customer_client.post(reverse("core:save_checkout_info"), SHIPPING_INFO)

    assert CartOrderItem.objects.get().product == product


def test_order_line_keeps_the_title_of_the_day_it_was_bought(customer_client, product, add_to_cart):
    add_to_cart(customer_client, product)
    customer_client.post(reverse("core:save_checkout_info"), SHIPPING_INFO)

    product.title = "Cà rốt Đà Lạt loại 1"
    product.save()

    line = CartOrderItem.objects.get()
    assert (line.item, line.product) == ("Cà rốt Đà Lạt", product)


def test_order_line_stays_when_its_product_is_erased(customer_client, product, add_to_cart):
    add_to_cart(customer_client, product)
    customer_client.post(reverse("core:save_checkout_info"), SHIPPING_INFO)

    product.hard_delete()

    line = CartOrderItem.objects.get()
    assert (line.item, line.product) == ("Cà rốt Đà Lạt", None)


# ---------- checking the shipping information (L-50) ----------


def test_checkout_rejects_an_email_that_is_not_an_email(customer_client, product, add_to_cart):
    add_to_cart(customer_client, product)

    submit_shipping_info(customer_client, {**SHIPPING_INFO, "email": "abc"})

    assert CartOrder.objects.count() == 0


@pytest.mark.parametrize("field", ["full_name", "address", "city"])
def test_checkout_never_sends_a_value_longer_than_its_column(customer_client, product, add_to_cart, field):
    # SQLite stores a string longer than the column, PostgreSQL on the host refuses
    # it and the page answers 500. So the rule is checked here, not the crash.
    limit = CartOrder._meta.get_field(field).max_length
    add_to_cart(customer_client, product)

    submit_shipping_info(customer_client, {**SHIPPING_INFO, field: "x" * (limit + 1)})

    assert all(len(getattr(order, field)) <= limit for order in CartOrder.objects.all())


# ---------- messages are shown once (L-54) ----------


def test_unknown_coupon_message_is_shown_once(customer_client, order):
    response = apply_coupon(customer_client, order, "KHONGCO")

    messages = [str(m) for m in response.context["messages"]]
    assert len(messages) == 1
    assert response.content.decode().count(escape(messages[0])) == 1
