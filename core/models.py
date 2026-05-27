from django.conf import settings
from django.db import models


class UserProfile(models.Model):
    """Per-user data that doesn't belong on the auth User model.

    Created automatically for every user via a post_save signal (see
    core.signals). Holds org context, preferences, and the TOTP secret/flag
    used by the OTP feature.
    """
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')

    # Org context
    job_title = models.CharField(max_length=128, blank=True, default='', verbose_name='Position')
    department = models.CharField(max_length=128, blank=True, default='', verbose_name='Abteilung')

    # Preferences
    LANGUAGE_CHOICES = [('de', 'Deutsch'), ('en', 'English')]
    preferred_language = models.CharField(max_length=8, choices=LANGUAGE_CHOICES, default='de', verbose_name='Sprache')

    # OTP (TOTP via pyotp) — populated during enrolment (separate task).
    # NOTE: stored plaintext for now; encrypt/secure before production use.
    totp_secret = models.CharField(max_length=64, blank=True, default='', verbose_name='TOTP-Schlüssel')
    otp_enabled = models.BooleanField(default=False, verbose_name='OTP aktiv')

    # Company access — which companies this user may work in, and which one is
    # currently active (remembered across logins). String refs avoid a
    # core<->masterdata circular import. Every user should have >=1 company
    # (enforced at the form level, not the DB).
    companies = models.ManyToManyField('masterdata.CompanyMaster', blank=True, related_name='members', verbose_name='Firmenzugehörigkeit')
    current_company = models.ForeignKey('masterdata.CompanyMaster', null=True, blank=True, on_delete=models.SET_NULL, related_name='+', verbose_name='Aktive Firma')

    def __str__(self):
        return f"Profil: {self.user.username}"

    def resolve_active_company(self):
        """The active company: current_company if still a member, else the
        first assigned company (by cluster, name), else None."""
        qs = self.companies.all()
        if self.current_company_id and qs.filter(pk=self.current_company_id).exists():
            return self.current_company
        return qs.order_by('cluster', 'name').first()
