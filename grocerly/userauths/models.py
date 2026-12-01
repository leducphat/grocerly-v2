from django.db import models
from django.contrib.auth.models import AbstractUser, UserManager as DjangoUserManager
from django.db.models.signals import post_save


class UserManager(DjangoUserManager):
    def get_by_natural_key(self, email):
        """The account signing in with `email`, whatever its capitals (L-85).

        Django's sign-in (ModelBackend, also used by the admin's sign-in page) finds
        the account through this method, which compared the email exactly. Sign-up
        now saves emails in lower case, but accounts made before keep theirs as
        typed, so the match ignores capitals.
        """
        try:
            return self.get(email__iexact=email)
        except self.model.MultipleObjectsReturned:
            # Two accounts whose emails differ only in capitals, from before L-85 or
            # from two sign-ups at the same moment (the check is in the forms, not
            # in the database, D-071): each one signs in with its own email.
            return self.get(email=email)


class User(AbstractUser):
    email = models.EmailField(unique=True)
    username = models.CharField(max_length=100)
    # Sign-up never asks for a bio; without blank=True the admin form refused to
    # save a customer made staff until the admin typed one (L-80).
    bio = models.CharField(max_length=500, blank=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    objects = UserManager()

    def __str__(self):
        return self.username


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    image = models.ImageField(upload_to="image", null=True, blank=True)
    full_name = models.CharField(max_length=200, null=True, blank=True)
    bio = models.CharField(max_length=200, null=True, blank=True)
    phone = models.CharField(max_length=200, null=True, blank=True)
    address = models.CharField(max_length=200, null=True, blank=True)
    country = models.CharField(max_length=200, null=True, blank=True)
    verified = models.BooleanField(default=False, null=True, blank=True)

    def __str__(self):
        return f"{self.user.username} - {self.full_name} - {self.bio}"


class ContactUs(models.Model):
    full_name = models.CharField(max_length=200)
    email = models.CharField(max_length=200)
    phone = models.CharField(max_length=200)
    subject = models.CharField(max_length=200)
    message = models.TextField()

    class Meta:
        verbose_name = "Contact Us"
        verbose_name_plural = "Contact Us"

    def __str__(self):
        return self.full_name


def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()


post_save.connect(create_user_profile, sender=User)
post_save.connect(save_user_profile, sender=User)