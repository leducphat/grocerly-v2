from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.utils.translation import gettext_lazy as _
from userauths.models import User, Profile


class CaseInsensitiveEmailMixin:
    """For a form that saves the email of an account: one account per mailbox,
    whatever the capitals (L-85).

    `User.email` is unique, but the database compares it exactly, so "An@x.com"
    and "an@x.com" could both be saved. The email is kept in lower case, and one
    that another account already has in other capitals gets the same error as an
    exact match. Django's UserCreationForm checks `username` the same way.

    An email the admin's change page sends back unchanged is left as it is: an
    account saved before L-85 keeps its capitals, and can still be saved when
    another account has the same email in other capitals.
    """

    def clean_email(self):
        if "email" not in self.changed_data:
            return self.cleaned_data["email"]
        email = self.cleaned_data["email"].strip().lower()
        others = User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk)
        if others.exists():
            raise self.instance.unique_error_message(User, ["email"])
        return email


class UserRegisterForm(CaseInsensitiveEmailMixin, UserCreationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={'placeholder': _('Username')}))
    email = forms.CharField(widget=forms.EmailInput(attrs={'placeholder': _('Email')}))
    password1 = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': _('Password')}))
    password2 = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': _('Confirm Password')}))


    class Meta:
        model = User
        fields = ['email', 'username']


class ProfileForm(forms.ModelForm):
    full_name = forms.CharField(widget=forms.TextInput(attrs={"placeholder": _("Full Name")}), required=False)
    bio = forms.CharField(widget=forms.TextInput(attrs={"placeholder": _("Bio")}), required=False)
    phone = forms.CharField(widget=forms.TextInput(attrs={"placeholder": _("Phone")}), required=False)
    address = forms.CharField(widget=forms.TextInput(attrs={"placeholder": _("Address")}), required=False)

    class Meta:
        model = Profile
        fields = ['full_name', 'image', 'bio', 'phone', 'address']
