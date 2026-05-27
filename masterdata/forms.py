from django import forms
from django.contrib.auth.models import Group, User
from django_countries.widgets import CountrySelectWidget

from core.models import UserProfile

from .models import CompanyMaster


class CompanyMasterForm(forms.ModelForm):
    # Required + placeholder so a cluster must be picked manually (no default).
    cluster = forms.ChoiceField(
        choices=[('', '— bitte wählen —')] + CompanyMaster.CLUSTER_CHOICES,
        required=True,
        label='Cluster',
    )

    class Meta:
        model = CompanyMaster
        fields = '__all__'
        widgets = {'country': CountrySelectWidget()}


class UserForm(forms.ModelForm):
    """Edit a Django User plus its UserProfile and (optionally) its password."""

    password = forms.CharField(
        required=False,
        widget=forms.PasswordInput(render_value=False),
        label='Passwort',
        help_text='Leer lassen = unverändert.',
    )
    # Mirrored UserProfile fields (saved onto user.profile in save()).
    job_title = forms.CharField(required=False, label='Position')
    department = forms.CharField(required=False, label='Abteilung')
    preferred_language = forms.ChoiceField(choices=UserProfile.LANGUAGE_CHOICES, label='Sprache')
    # Clears the TOTP secret + disables OTP so the user must re-enrol on next login.
    reset_otp = forms.BooleanField(required=False, label='2FA zurücksetzen')
    # Company access — every user needs >=1 (enforced in clean_companies).
    companies = forms.ModelMultipleChoiceField(
        queryset=CompanyMaster.objects.order_by('cluster', 'name'),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        label='Firmenzugehörigkeit',
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email',
                  'is_active', 'is_staff', 'is_superuser', 'groups']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            profile, _ = UserProfile.objects.get_or_create(user=self.instance)
            self.fields['job_title'].initial = profile.job_title
            self.fields['department'].initial = profile.department
            self.fields['preferred_language'].initial = profile.preferred_language
            self.fields['companies'].initial = profile.companies.all()

    def clean_password(self):
        pw = self.cleaned_data.get('password', '')
        if not self.instance.pk and not pw:
            raise forms.ValidationError('Für neue Benutzer ist ein Passwort erforderlich.')
        return pw

    def clean_companies(self):
        companies = self.cleaned_data.get('companies')
        if not companies:
            raise forms.ValidationError('Jeder Benutzer benötigt mindestens eine Firma.')
        return companies

    def save(self, commit=True):
        user = super().save(commit=False)
        pw = self.cleaned_data.get('password')
        if pw:
            user.set_password(pw)
        if commit:
            user.save()
            self.save_m2m()  # groups
            profile, _ = UserProfile.objects.get_or_create(user=user)
            if self.cleaned_data.get('reset_otp'):
                profile.otp_enabled = False
                profile.totp_secret = ''
            profile.job_title = self.cleaned_data.get('job_title', '')
            profile.department = self.cleaned_data.get('department', '')
            profile.preferred_language = self.cleaned_data.get('preferred_language', 'de')

            companies = self.cleaned_data.get('companies')
            profile.companies.set(companies)
            # Keep the active company valid — drop it if no longer a member.
            if profile.current_company_id and not companies.filter(pk=profile.current_company_id).exists():
                profile.current_company = companies.order_by('cluster', 'name').first()

            profile.save()
        return user


class GroupForm(forms.ModelForm):
    class Meta:
        model = Group
        fields = ['name', 'permissions']
