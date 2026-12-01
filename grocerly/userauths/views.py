from django.shortcuts import redirect, render
from userauths.forms import UserRegisterForm, ProfileForm
from django.contrib.auth import login, authenticate
from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.utils.translation import gettext as _
from userauths.models import Profile

# User = settings.AUTH_USER_MODEL

# Create your views here.
def register_view(request):

    if request.method == 'POST':
        form = UserRegisterForm(request.POST or None)
        if form.is_valid():
            new_user = form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, _('Welcome, %(name)s! Your account has been created successfully!') % {'name': username})
            # Sign in the account just saved. Looking it up again with authenticate()
            # and the email as typed found nothing once the saved email differed in
            # capitals, and login(None) answered 500 (L-85).
            login(request, new_user)
            return redirect('core:index')
    else:
        form = UserRegisterForm()


    context = {
        'form': form
    }

    return render(request, 'userauths/sign-up.html', context)

def login_view(request):
    if request.user.is_authenticated:
        messages.warning(request, _('You are already signed in.'))
        if request.user.is_superuser:
            return redirect('/admin/')
        elif request.user.is_staff:
            return redirect('useradmin:dashboard')
        return redirect('core:index')
    
    email = ''
    if request.method == 'POST':
        # Spaces around the email are dropped; capitals are matched by
        # User.objects.get_by_natural_key (L-85).
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(request, email=email, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, _('Welcome back %(name)s!') % {'name': user.username})

            if user.is_superuser:
                return redirect('/admin/')
            elif user.is_staff:
                return redirect('useradmin:dashboard')
            else:
                return redirect('core:index')

        # One message whatever was wrong, and not the email typed: the page does not
        # tell a stranger which emails have an account (L-52, D-054).
        messages.warning(request, _('Wrong email or password.'))

    # The email box keeps what was typed, so a typo in the password costs one box.
    context = {
        'email': email,
    }

    return render(request, 'userauths/sign-in.html', context)


def logout_view(request):
    logout(request)
    messages.success(request, _('You have been signed out.'))
    return redirect('userauths:sign-in')


@login_required
def profile_update(request):
    profile = Profile.objects.get(user=request.user)
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            new_form = form.save(commit=False)
            new_form.user = request.user
            new_form.save()
            messages.success(request, _("Profile Updated Successfully."))
            return redirect("core:dashboard")
    else:
        form = ProfileForm(instance=profile)

    context = {
        "form": form,
        "profile": profile,
    }
    return render(request, "userauths/profile-edit.html", context)