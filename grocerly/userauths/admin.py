from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.contrib.auth.forms import UserChangeForm, UserCreationForm
from django.utils.translation import gettext_lazy as _

from userauths.forms import CaseInsensitiveEmailMixin
from userauths.models import User, Profile, ContactUs


# L-90: User used to be registered with a plain ModelAdmin, so `password` was an
# ordinary text box. The add page saved the typed password as it was (NFR-03 a),
# and the change page showed the hash in a box anyone could edit. Django's own
# UserAdmin shows the password read-only, with a separate page to set a new one,
# and hashes what it is given. Its forms are written for a User that signs in
# with a username; the two forms below point them at this User, which signs in
# with an email (USERNAME_FIELD), the same way the sign-up form does, and keep
# one account per mailbox whatever the capitals (L-85).

class AdminUserCreationForm(CaseInsensitiveEmailMixin, UserCreationForm):
    """Add-user page: email, name and the password typed twice, as on sign-up."""

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("email", "username")


class AdminUserChangeForm(CaseInsensitiveEmailMixin, UserChangeForm):
    """Change-user page: every field, the password shown read-only."""

    class Meta(UserChangeForm.Meta):
        model = User


class UserAdmin(DjangoUserAdmin):
    form = AdminUserChangeForm
    add_form = AdminUserCreationForm
    # The section titles are Django's own strings, translated by Django.
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        (_("Personal info"), {"fields": ("username", "bio")}),
        (_("Permissions"), {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        (_("Important dates"), {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = (
        (None, {"classes": ("wide",), "fields": ("email", "username", "password1", "password2")}),
    )
    list_display = ("email", "username", "is_staff", "is_active")
    search_fields = ("email", "username")
    ordering = ("email",)

class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'full_name', 'phone', 'verified')

class ContactUsAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'email', 'subject')

admin.site.register(User, UserAdmin)
admin.site.register(Profile, ProfileAdmin)
admin.site.register(ContactUs, ContactUsAdmin)
