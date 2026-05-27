import time

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.views import View

from . import otp

# Session keys used to carry a password-verified-but-not-yet-logged-in user
# through the OTP step.
_OTP_KEYS = ('otp_user_id', 'otp_redirect_to', 'otp_ts', 'otp_setup_secret', 'otp_attempts')
_OTP_PENDING_MAX_AGE = 600   # seconds a pending OTP step stays valid
_OTP_MAX_ATTEMPTS = 5


def _clear_otp(session):
    for k in _OTP_KEYS:
        session.pop(k, None)


class UserLoginView(View):
    """Step 1 of login: username + password. On success, defer to the OTP step."""

    def get(self, request):
        _clear_otp(request.session)  # reset any half-finished attempt
        return render(request, 'login/login.html', context={
            'error': False,
            'redirect_to': request.GET.get('redirect_to', '/'),
        })

    def post(self, request):
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        redirect_to = request.POST.get('redirect_to', '/') or '/'

        user = authenticate(request, username=username, password=password)
        if user is not None and user.is_active:
            # Password OK — do NOT log in yet; hand off to the OTP step.
            _clear_otp(request.session)
            request.session['otp_user_id'] = user.pk
            request.session['otp_redirect_to'] = redirect_to
            request.session['otp_ts'] = time.time()
            return redirect('otp')

        return render(request, 'login/login.html', context={
            'error': True,
            'redirect_to': redirect_to,
        })


class OTPView(View):
    """Step 2 of login: TOTP enrollment (first time) or challenge (thereafter)."""

    def _pending_user(self, request):
        uid = request.session.get('otp_user_id')
        ts = request.session.get('otp_ts', 0)
        if not uid or (time.time() - ts) > _OTP_PENDING_MAX_AGE:
            return None
        try:
            return User.objects.select_related('profile').get(pk=uid, is_active=True)
        except User.DoesNotExist:
            return None

    def _render(self, request, user, error=False):
        profile = user.profile
        if profile.otp_enabled and profile.totp_secret:
            return render(request, 'login/otp.html', {'setup': False, 'error': error})

        # Enrollment: keep a stable secret across reloads for the same session.
        secret = request.session.get('otp_setup_secret')
        if not secret:
            secret = otp.make_secret()
            request.session['otp_setup_secret'] = secret
        uri = otp.provisioning_uri(user, secret)
        return render(request, 'login/otp.html', {
            'setup': True,
            'error': error,
            'qr_svg': otp.qr_svg(uri),
            'manual_key': secret,
        })

    def get(self, request):
        user = self._pending_user(request)
        if user is None:
            _clear_otp(request.session)
            return redirect('login')
        return self._render(request, user)

    def post(self, request):
        user = self._pending_user(request)
        if user is None:
            _clear_otp(request.session)
            return redirect('login')

        profile = user.profile
        code = request.POST.get('code', '')
        setup = not (profile.otp_enabled and profile.totp_secret)
        secret = request.session.get('otp_setup_secret', '') if setup else profile.totp_secret

        if otp.verify(secret, code):
            if setup:
                profile.totp_secret = secret
                profile.otp_enabled = True
                profile.save(update_fields=['totp_secret', 'otp_enabled'])
            redirect_to = request.session.get('otp_redirect_to', '/') or '/'
            _clear_otp(request.session)
            login(request, user)
            # Land the user in their remembered (or first available) company.
            profile.current_company = profile.resolve_active_company()
            profile.save(update_fields=['current_company'])
            return redirect(redirect_to)

        # Wrong code — count attempts, bounce back to login after too many.
        attempts = request.session.get('otp_attempts', 0) + 1
        if attempts >= _OTP_MAX_ATTEMPTS:
            _clear_otp(request.session)
            return redirect('login')
        request.session['otp_attempts'] = attempts
        return self._render(request, user, error=True)


class SetCompanyView(LoginRequiredMixin, View):
    """Switch the user's active company (only among companies they may access)."""

    def post(self, request, pk):
        profile = request.user.profile
        if not profile.companies.filter(pk=pk).exists():
            return HttpResponse(status=403)
        profile.current_company_id = pk
        profile.save(update_fields=['current_company'])
        response = HttpResponse(status=204)
        response['HX-Refresh'] = 'true'  # reload so the whole page picks up the new context
        return response


class UserLogoutView(View):

    def get(self, request):
        logout(request)
        return redirect(to='/')


class MainInterfaceView(LoginRequiredMixin, View):
    title = "Startseite HGCRM"

    def get(self, request):
        context = {
            'title': self.title,
            'hide_sidebar': True,
            # Greet by first name; fall back to username when it's unset.
            'display_name': request.user.first_name or request.user.username,
        }
        return render(request, 'tiles.html', context)
