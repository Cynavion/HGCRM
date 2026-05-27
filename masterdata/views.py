from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.models import Group, User
from django.http import HttpResponse
from django.shortcuts import render
from django.views.generic import ListView

from .forms import CompanyMasterForm, GroupForm, UserForm
from .models import CompanyMaster


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Restrict a view to staff users (account/permission administration)."""
    login_url = '/login/'

    def test_func(self):
        return self.request.user.is_staff


class CompanyMasterAdminView(LoginRequiredMixin, ListView):
    login_url = '/login/'
    template_edit = 'masterdata/fs_edit.html'
    template_table = 'masterdata/fs_table.html'
    filter_options = [{'id': 0, 'name': 'Firmenname'}, {'id': 1, 'name': 'Ort'}, {'id': 2, 'name': 'Firmennummer'}, {'id': 3, 'name': 'Cluster'}]
    title = "Firmenstamm: HGCRM Verwaltung"
    heading = "Firmenstamm verwalten"
    url_name = 'firmenstamm'
    additional_context = {'title': title, 'heading': heading, 'filter_options': filter_options, 'url_name': url_name}

    def get(self, request, action='', pk=-1):
        if action == '':
            companies = CompanyMaster.objects.all().order_by('name')
            context = {'companies': companies, 'template_table': self.template_table, 'template_edit': self.template_edit, **self.additional_context}
            return render(request, 'admin.html', context)

        elif action == 'table':
            companies = CompanyMaster.objects.all().order_by('name')
            context = {'companies': companies, **self.additional_context}
            return render(request, self.template_table, context)

        elif action == 'edit':
            if int(pk) != 0:
                company = CompanyMaster.objects.get(pk=pk)
                form = CompanyMasterForm(instance=company)
            else:
                form = CompanyMasterForm()
            context = {'form': form, 'pk': pk, **self.additional_context}
            return render(request, self.template_edit, context)

    def post(self, request, pk):
        if int(pk) != 0:
            company = CompanyMaster.objects.get(pk=pk)
            form = CompanyMasterForm(request.POST, request.FILES, instance=company)
        else:
            form = CompanyMasterForm(request.POST, request.FILES)

        if form.is_valid():
            company = form.save()

            success = {'Daten erfolgreich gespeichert'}
            form = CompanyMasterForm(instance=company)
            context = {'form': form, 'pk': company.pk, 'success': success, **self.additional_context}
            response = render(request, self.template_edit, context)
            response['HX-Trigger'] = 'dataChanged'
            return response
        else:
            context = {'form': form, 'pk': pk, 'errors': form.errors.items, **self.additional_context}
            return render(request, self.template_edit, context)

    def delete(self, request, pk):
        company = CompanyMaster.objects.get(pk=pk)
        company.delete()

        response = HttpResponse('ok')
        response['HX-Trigger'] = 'dataChanged'
        return response


class UserAdminView(StaffRequiredMixin, ListView):
    template_edit = 'masterdata/usr_edit.html'
    template_table = 'masterdata/usr_table.html'
    filter_options = [{'id': 0, 'name': 'Benutzername'}, {'id': 1, 'name': 'Name'}, {'id': 2, 'name': 'E-Mail'}]
    title = "Benutzer: HGCRM Verwaltung"
    heading = "Benutzer verwalten"
    url_name = 'user'
    additional_context = {'title': title, 'heading': heading, 'filter_options': filter_options, 'url_name': url_name}

    def _queryset(self):
        return User.objects.select_related('profile').order_by('username')

    def get(self, request, action='', pk=-1):
        if action == '':
            context = {'users': self._queryset(), 'template_table': self.template_table, 'template_edit': self.template_edit, **self.additional_context}
            return render(request, 'admin.html', context)

        elif action == 'table':
            context = {'users': self._queryset(), **self.additional_context}
            return render(request, self.template_table, context)

        elif action == 'edit':
            if int(pk) != 0:
                target = User.objects.get(pk=pk)
                form = UserForm(instance=target)
                selected = set(target.profile.companies.values_list('id', flat=True))
            else:
                form = UserForm()
                selected = set()
            context = {'form': form, 'pk': pk, 'companies_qs': self._companies_qs(), 'selected_company_ids': selected, **self.additional_context}
            return render(request, self.template_edit, context)

    @staticmethod
    def _companies_qs():
        return CompanyMaster.objects.order_by('cluster', 'name')

    def post(self, request, pk):
        if int(pk) != 0:
            form = UserForm(request.POST, instance=User.objects.get(pk=pk))
        else:
            form = UserForm(request.POST)

        if form.is_valid():
            user = form.save()
            success = {'Daten erfolgreich gespeichert'}
            form = UserForm(instance=user)
            selected = set(user.profile.companies.values_list('id', flat=True))
            context = {'form': form, 'pk': user.pk, 'success': success, 'companies_qs': self._companies_qs(), 'selected_company_ids': selected, **self.additional_context}
            response = render(request, self.template_edit, context)
            response['HX-Trigger'] = 'dataChanged'
            return response
        else:
            selected = {int(x) for x in request.POST.getlist('companies') if x.isdigit()}
            context = {'form': form, 'pk': pk, 'errors': form.errors.items, 'companies_qs': self._companies_qs(), 'selected_company_ids': selected, **self.additional_context}
            return render(request, self.template_edit, context)

    def delete(self, request, pk):
        if int(pk) == request.user.pk:
            return HttpResponse('Das eigene Konto kann nicht gelöscht werden.', status=409)
        User.objects.get(pk=pk).delete()
        response = HttpResponse('ok')
        response['HX-Trigger'] = 'dataChanged'
        return response


class GroupAdminView(StaffRequiredMixin, ListView):
    template_edit = 'masterdata/grp_edit.html'
    template_table = 'masterdata/grp_table.html'
    filter_options = [{'id': 0, 'name': 'Name'}]
    title = "Gruppen: HGCRM Verwaltung"
    heading = "Benutzergruppen verwalten"
    url_name = 'group'
    additional_context = {'title': title, 'heading': heading, 'filter_options': filter_options, 'url_name': url_name}

    def get(self, request, action='', pk=-1):
        if action == '':
            groups = Group.objects.all().order_by('name')
            context = {'groups': groups, 'template_table': self.template_table, 'template_edit': self.template_edit, **self.additional_context}
            return render(request, 'admin.html', context)

        elif action == 'table':
            groups = Group.objects.all().order_by('name')
            context = {'groups': groups, **self.additional_context}
            return render(request, self.template_table, context)

        elif action == 'edit':
            if int(pk) != 0:
                form = GroupForm(instance=Group.objects.get(pk=pk))
            else:
                form = GroupForm()
            context = {'form': form, 'pk': pk, **self.additional_context}
            return render(request, self.template_edit, context)

    def post(self, request, pk):
        if int(pk) != 0:
            form = GroupForm(request.POST, instance=Group.objects.get(pk=pk))
        else:
            form = GroupForm(request.POST)

        if form.is_valid():
            group = form.save()
            success = {'Daten erfolgreich gespeichert'}
            form = GroupForm(instance=group)
            context = {'form': form, 'pk': group.pk, 'success': success, **self.additional_context}
            response = render(request, self.template_edit, context)
            response['HX-Trigger'] = 'dataChanged'
            return response
        else:
            context = {'form': form, 'pk': pk, 'errors': form.errors.items, **self.additional_context}
            return render(request, self.template_edit, context)

    def delete(self, request, pk):
        Group.objects.get(pk=pk).delete()
        response = HttpResponse('ok')
        response['HX-Trigger'] = 'dataChanged'
        return response
