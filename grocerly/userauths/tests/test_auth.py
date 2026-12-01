"""
Account tests: sign up (UC-01), sign in (UC-02), sign out (UC-10), and the staff
routing rule of RestrictStaffMiddleware (CLAUDE.md section 7).

Automates the manual cases TC_01-TC_04 of docs/SRS.md section 7.
"""

import pytest
from django.contrib.auth.hashers import check_password, identify_hasher
from django.urls import reverse

from userauths.models import Profile, User

pytestmark = pytest.mark.django_db


def is_signed_in(client):
    return "_auth_user_id" in client.session


def sign_up_data(email, password, password2=None):
    return {
        "email": email,
        "username": "khachmoi",
        "password1": password,
        "password2": password if password2 is None else password2,
    }


# ---------- UC-01: sign up ----------


def test_sign_up_with_valid_data_creates_account_and_signs_in(client, password):
    # TC_03
    response = client.post(reverse("userauths:sign-up"), sign_up_data("moi@example.com", password))

    assert response.status_code == 302
    assert response.url == reverse("core:index")
    assert User.objects.filter(email="moi@example.com").exists()
    assert is_signed_in(client)


def test_sign_up_with_email_already_used_is_rejected(client, customer, password):
    # TC_04
    response = client.post(reverse("userauths:sign-up"), sign_up_data(customer.email, password))

    assert response.status_code == 200  # the form is shown again with an error
    assert User.objects.filter(email=customer.email).count() == 1
    assert not is_signed_in(client)


def test_sign_up_with_different_passwords_creates_no_account(client, password):
    response = client.post(
        reverse("userauths:sign-up"), sign_up_data("moi@example.com", password, password + "x")
    )

    assert response.status_code == 200
    assert not User.objects.filter(email="moi@example.com").exists()


def test_sign_up_with_weak_password_creates_no_account(client):
    response = client.post(reverse("userauths:sign-up"), sign_up_data("moi@example.com", "12345678"))

    assert response.status_code == 200
    assert not User.objects.filter(email="moi@example.com").exists()


def test_new_account_gets_a_profile(django_user_model, password):
    # The profile page (UC-11) loads Profile.objects.get(user=...) and would crash without it.
    user = django_user_model.objects.create_user(email="moi@example.com", username="moi", password=password)

    assert Profile.objects.filter(user=user).exists()


def test_sign_up_stores_the_password_hashed_not_as_typed(client, password):
    """AC-1.3. settings_test.py hashes with MD5 so the suite runs fast; the site keeps
    Django's PBKDF2 (NFR-03). Either way the column holds a hash, never the password."""
    client.post(reverse("userauths:sign-up"), sign_up_data("moi@example.com", password))

    stored = User.objects.get(email="moi@example.com").password

    assert password not in stored
    assert identify_hasher(stored)  # raises ValueError when it is not a known hash
    assert check_password(password, stored)


# ---------- UC-02: sign in ----------


def test_sign_in_with_correct_email_and_password_signs_in(client, customer, password):
    # TC_01
    response = client.post(reverse("userauths:sign-in"), {"email": customer.email, "password": password})

    assert response.status_code == 302
    assert response.url == reverse("core:index")
    assert int(client.session["_auth_user_id"]) == customer.pk


def test_sign_in_with_wrong_password_does_not_sign_in(client, customer):
    # TC_02
    response = client.post(reverse("userauths:sign-in"), {"email": customer.email, "password": "sai-mat-khau"})

    assert response.status_code == 200
    assert not is_signed_in(client)


def test_sign_in_with_unknown_email_does_not_sign_in(client, password):
    response = client.post(reverse("userauths:sign-in"), {"email": "khongco@example.com", "password": password})

    assert response.status_code == 200
    assert not is_signed_in(client)


def test_deactivated_account_cannot_sign_in_with_the_right_password(client, customer, password):
    """AC-2.3, AC-22.1: the administrator locks an account by unticking "active"
    in the Django admin; Django's ModelBackend then refuses it."""
    customer.is_active = False
    customer.save()

    response = client.post(reverse("userauths:sign-in"), {"email": customer.email, "password": password})

    assert response.status_code == 200
    assert not is_signed_in(client)


def test_staff_sign_in_goes_to_store_dashboard(client, django_user_model, password):
    staff = django_user_model.objects.create_user(
        email="nhanvien@example.com", username="nhanvien", password=password, is_staff=True
    )

    response = client.post(reverse("userauths:sign-in"), {"email": staff.email, "password": password})

    assert response.url == reverse("useradmin:dashboard")


def test_superuser_sign_in_goes_to_django_admin(client, django_user_model, password):
    admin = django_user_model.objects.create_superuser(
        email="quantri@example.com", username="quantri", password=password
    )

    response = client.post(reverse("userauths:sign-in"), {"email": admin.email, "password": password})

    assert response.url == "/admin/"


# ---------- UC-10: sign out ----------


def test_sign_out_ends_session_and_returns_to_sign_in(customer_client):
    response = customer_client.get(reverse("userauths:sign-out"))

    assert response.url == reverse("userauths:sign-in")
    assert not is_signed_in(customer_client)


# ---------- Staff routing (RestrictStaffMiddleware) ----------


def test_staff_opening_the_storefront_is_sent_to_store_dashboard(client, django_user_model, password):
    staff = django_user_model.objects.create_user(
        email="nhanvien@example.com", username="nhanvien", password=password, is_staff=True
    )
    client.force_login(staff)

    response = client.get(reverse("core:cart"))

    assert response.status_code == 302
    assert response.url == reverse("useradmin:dashboard")


# ---------- how the sign-up page shows an error (L-46) ----------


def test_sign_up_error_is_shown_in_red_under_the_box_it_belongs_to(client, password, error_under_box):
    response = client.post(reverse("userauths:sign-up"), sign_up_data("abc", password, "Mat-khau-khac#2026"))

    page = response.content.decode()
    errors = response.context["form"].errors
    assert error_under_box(page, "email", errors["email"][0])
    assert error_under_box(page, "password2", errors["password2"][0])
    # The customer never sees the technical name of a box.
    assert "<li>password2" not in page


# ---------- what a failed sign-in says (L-52) ----------


def sign_in_attempt(client, email, password):
    """The messages and the page that a sign-in with these values gives back."""
    response = client.post(reverse("userauths:sign-in"), {"email": email, "password": password})
    return [str(m) for m in response.context["messages"]], response.content.decode()


def test_failed_sign_in_gives_one_message_whatever_was_wrong(client, customer):
    wrong_password, _ = sign_in_attempt(client, customer.email, "sai-mat-khau")
    unknown_email, _ = sign_in_attempt(client, "khongco@example.com", "sai-mat-khau")
    nothing_typed, _ = sign_in_attempt(client, "", "")

    assert len(wrong_password) == 1
    assert wrong_password == unknown_email == nothing_typed
    assert "khongco@example.com" not in unknown_email[0]


def test_failed_sign_in_keeps_the_email_in_its_box(client, customer):
    _, page = sign_in_attempt(client, customer.email, "sai-mat-khau")

    assert f'value="{customer.email}"' in page


# ---------- capitals and spaces in the email (SRS 6.1, L-85) ----------
#
# One mailbox, one account, whatever the capitals. Sign-up used to save the email
# with its domain in lower case and then sign in with the email as typed, so
# "an@Example.com" found no account and the page answered 500 although the
# account had been made. "An@x.com" and "an@x.com" also made two accounts.


def test_sign_up_with_capitals_in_the_email_signs_in(client, password):
    response = client.post(reverse("userauths:sign-up"), sign_up_data("An@Example.com", password))

    assert response.status_code == 302
    assert response.url == reverse("core:index")
    assert is_signed_in(client)


def test_sign_up_stores_the_email_in_lower_case_without_spaces(client, password):
    client.post(reverse("userauths:sign-up"), sign_up_data("  Moi.Khach@Example.COM ", password))

    assert User.objects.get().email == "moi.khach@example.com"


def test_sign_up_with_an_email_taken_in_other_capitals_is_rejected(client, customer, password):
    # customer.email is "khachhang@example.com"
    response = client.post(reverse("userauths:sign-up"), sign_up_data("KhachHang@Example.com", password))

    assert response.status_code == 200
    assert response.context["form"].errors["email"]
    assert User.objects.filter(email__iexact=customer.email).count() == 1
    assert not is_signed_in(client)


@pytest.mark.parametrize("typed", ["KHACHHANG@EXAMPLE.COM", "  KhachHang@example.com  "])
def test_sign_in_ignores_capitals_and_spaces_in_the_email(client, customer, password, typed):
    response = client.post(reverse("userauths:sign-in"), {"email": typed, "password": password})

    assert response.status_code == 302
    assert int(client.session["_auth_user_id"]) == customer.pk


@pytest.mark.parametrize("typed", ["Old.Khach@example.com", "old.khach@example.com"])
def test_account_saved_with_capitals_before_the_fix_still_signs_in(client, django_user_model, password, typed):
    # Accounts made before L-85 keep the email as it was typed, domain in lower case.
    old = django_user_model.objects.create_user(email="Old.Khach@example.com", username="cu", password=password)

    client.post(reverse("userauths:sign-in"), {"email": typed, "password": password})

    assert int(client.session["_auth_user_id"]) == old.pk


def test_two_accounts_differing_only_in_capitals_each_sign_in_with_their_own_email(
    client, django_user_model, password
):
    # Only possible from before L-85 (the host had none on 01/12/2026) or from
    # `manage.py createsuperuser`. Each one signs in with its email as saved; any
    # other spelling is a failed sign-in, not a 500.
    upper = django_user_model.objects.create_user(email="An@example.com", username="an1", password=password)
    django_user_model.objects.create_user(email="an@example.com", username="an2", password=password)

    client.post(reverse("userauths:sign-in"), {"email": "An@example.com", "password": password})
    assert int(client.session["_auth_user_id"]) == upper.pk
    client.logout()

    response = client.post(reverse("userauths:sign-in"), {"email": "AN@example.com", "password": password})
    assert response.status_code == 200
    assert not is_signed_in(client)
