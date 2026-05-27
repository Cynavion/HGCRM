from django.conf import settings


def settings_context(request):
    """
    Context processor to expose specific settings to all templates.
    """
    return {
        'VERSION': settings.VERSION,
        'VERSION_DATE': settings.VERSION_DATE,
        'DEBUG': settings.DEBUG,
    }


def company_context(request):
    """Expose the user's active company + accessible companies to all templates.

    Persists a sensible default into current_company so it sticks across logins
    ("remember the last selected company"). Empty for anonymous users.
    """
    user = getattr(request, 'user', None)
    if not user or not user.is_authenticated:
        return {}
    profile = getattr(user, 'profile', None)
    if profile is None:
        return {}
    active = profile.resolve_active_company()
    if active and profile.current_company_id != active.pk:
        profile.current_company = active
        profile.save(update_fields=['current_company'])
    return {
        'active_company': active,
        'user_companies': profile.companies.order_by('cluster', 'name'),
    }


def ui_presets(request):
    """Shared Tailwind class presets for master-data edit & table views.

    Exposed to every template render — including the HTMX-loaded edit and
    table fragments, which are rendered standalone and therefore can't
    inherit a {% with %} block from admin.html — so all master-data views
    stay visually consistent. Edit views standardise on a 4-column grid
    (header_css spans all 4). A view can override any of these locally
    with {% with %} if it needs a variant.
    """
    return {
        # --- edit-view form controls ---
        'field_css': (
            "shadow-xs border rounded-lg block w-full p-2 text-sm bg-gray-700 border-gray-600 "
            "placeholder-gray-400 text-white focus:outline-hidden focus:ring-2 focus:ring-amber-500 focus:border-amber-500"
        ),
        'label_css': "block mb-1 text-sm font-medium text-white",
        'header_css': "col-span-4 text-amber-500 font-semibold uppercase text-sm tracking-wide border-b border-gray-700 pb-1",
        'check_css': "h-4 w-4 rounded border-gray-600 bg-gray-700 text-amber-500 focus:outline-hidden focus:ring-2 focus:ring-amber-500",

        # --- table-view (list) ---
        'table_css': "w-full text-left text-gray-400 rounded-2xl",
        'thead_css': "uppercase bg-gray-200 text-gray-800 rounded-t-2xl select-none",
        'th_css': "py-3 px-6",
        'row_css': "border-b bg-gray-800 border-gray-700 hover:bg-gray-600 hover:text-gray-300 cursor-pointer select-none",
        'cell_css': "py-4 px-6",
        'cell_primary_css': "py-4 px-6 font-medium whitespace-nowrap text-white",
    }
