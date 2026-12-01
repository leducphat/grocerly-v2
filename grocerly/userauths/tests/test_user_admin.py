"""
The user pages of the Django admin (UC-22, CN-25).

SRS §6.1: a staff account is made by the person signing up as a customer, then the
admin ticks is_staff in the admin. Sign-up never asks for a bio, but User.bio has no
blank=True, so the admin change form refused to save until the admin typed one
(L-80, seen on the host on 18/11/2026).

NFR-03 (a), AC-1.3: passwords are stored hashed only. User was registered with a
plain ModelAdmin, so `password` was an ordinary text box: the add page saved the
typed password as it was, and the change page showed the hash in an editable box
(L-90, seen on 30/11/2026).
"""

import pytest
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import identify_hasher
from django.test import RequestFactory
from django.urls import reverse

pytestmark = pytest.mark.django_db

NEW_PASSWORD = "Rau-cu-sach#2026"
# The tests hash with MD5 for speed (settings_test.py); the host uses PBKDF2-SHA256.
# So the tests check that the stored value is a hash, not which hasher made it.


@pytest.fixture
def superuser(django_user_model, password):
    return django_user_model.objects.create_superuser(
        email="quantri@example.com", username="quantri", password=password
    )


@pytest.fixture
def superuser_client(client, superuser):
    """The test client, signed in to the Django admin."""
    client.force_login(superuser)
    return client


@pytest.fixture
def admin_user_form(superuser):
    """The form class the admin change page of a user is built from."""
    request = RequestFactory().get("/")
    request.user = superuser
    return admin.site._registry[get_user_model()].get_form(request, obj=superuser)


def add_user(client, password1=NEW_PASSWORD, password2=NEW_PASSWORD):
    """Fill the admin's "Add user" page the way an admin would."""
    return client.post(
        reverse("admin:userauths_user_add"),
        {
            "email": "nhanvienmoi@example.com",
            "username": "nhanvienmoi",
            "password1": password1,
            "password2": password2,
        },
    )


def test_admin_user_form_does_not_require_a_bio(admin_user_form, customer):
    assert customer.bio == ""  # sign-up leaves it empty

    form = admin_user_form(instance=customer)

    assert form.fields["bio"].required is False


def test_password_typed_on_the_add_user_page_is_stored_hashed(superuser_client, django_user_model):
    add_user(superuser_client)

    user = django_user_model.objects.get(email="nhanvienmoi@example.com")
    assert user.password != NEW_PASSWORD
    identify_hasher(user.password)  # raises ValueError for a password stored as typed
    assert user.check_password(NEW_PASSWORD)


def test_user_added_in_the_admin_can_sign_in_with_that_password(superuser_client, client):
    add_user(superuser_client)
    client.logout()

    assert client.login(email="nhanvienmoi@example.com", password=NEW_PASSWORD) is True


def test_add_user_page_rejects_two_passwords_that_differ(superuser_client, django_user_model):
    add_user(superuser_client, password2=NEW_PASSWORD + "x")

    assert not django_user_model.objects.filter(email="nhanvienmoi@example.com").exists()


def test_add_user_page_rejects_a_password_the_validators_refuse(superuser_client, django_user_model):
    # NFR-03 (a): at least 8 characters, as on the sign-up page.
    add_user(superuser_client, password1="1234", password2="1234")

    assert not django_user_model.objects.filter(email="nhanvienmoi@example.com").exists()


def test_change_user_page_has_no_box_holding_the_password_hash(superuser_client, customer):
    response = superuser_client.get(reverse("admin:userauths_user_change", args=[customer.pk]))

    page = response.content.decode()
    assert response.status_code == 200
    assert customer.password not in page
    assert 'name="password"' not in page


def test_admin_sets_a_new_password_on_its_own_page(superuser_client, customer):
    superuser_client.post(
        reverse("admin:auth_user_password_change", args=[customer.pk]),
        {"password1": NEW_PASSWORD, "password2": NEW_PASSWORD},
    )

    customer.refresh_from_db()
    assert customer.check_password(NEW_PASSWORD)  # check_password reads the hash


# ---------- one account per mailbox, whatever the capitals (L-85) ----------


def test_add_user_page_rejects_an_email_taken_in_other_capitals(superuser_client, django_user_model, customer):
    superuser_client.post(
        reverse("admin:userauths_user_add"),
        {"email": "KhachHang@Example.com", "username": "khachhang2",
         "password1": NEW_PASSWORD, "password2": NEW_PASSWORD},
    )

    assert django_user_model.objects.filter(email__iexact=customer.email).count() == 1


def test_change_user_page_rejects_the_email_of_another_account_in_other_capitals(admin_user_form, customer, superuser):
    form = admin_user_form(instance=superuser, data={"email": "KhachHang@example.com"})

    assert "email" in form.errors


def test_change_user_page_keeps_the_email_of_the_account_itself(admin_user_form, customer):
    # The only account with this email in other capitals is the one being edited.
    form = admin_user_form(instance=customer, data={"email": "KhachHang@example.com"})

    assert "email" not in form.errors


def test_change_user_page_saves_an_account_without_touching_its_email(admin_user_form, django_user_model, password):
    # Two accounts differing only in capitals, from before L-85: the admin can still
    # edit one of them, to lock it say, and its email stays as it was saved.
    upper = django_user_model.objects.create_user(email="An@example.com", username="an1", password=password)
    django_user_model.objects.create_user(email="an@example.com", username="an2", password=password)

    form = admin_user_form(instance=upper, data={"email": "An@example.com"})

    assert "email" not in form.errors
    assert form.cleaned_data["email"] == "An@example.com"
