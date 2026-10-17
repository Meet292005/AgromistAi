"""
Role Context Processor for AgriMist
Maintains role state across all pages, ensuring correct dashboard routing,
role-specific sidebars, and profile views based on actual authenticated user state.
"""

def role_context(request):
    user = getattr(request, 'user', None)

    # 1. Base role from authenticated user if available
    if user and user.is_authenticated:
        if user.is_staff or user.is_superuser:
            detected_role = 'admin'
        elif hasattr(user, 'agronomist_profile'):
            detected_role = 'agronomist'
        else:
            detected_role = 'farmer'
        role = request.session.get('user_role', detected_role)
    else:
        role = request.session.get('user_role', 'farmer')

    # 2. Query parameter or path-based overrides for seamless portal navigation
    req_role = request.GET.get('role')
    if req_role in ['agronomist', 'admin', 'farmer']:
        role = req_role
        request.session['user_role'] = role
    else:
        path = request.path
        if path.startswith('/agronomist/'):
            role = 'agronomist'
            request.session['user_role'] = role
        elif path.startswith('/admin-portal/'):
            role = 'admin'
            request.session['user_role'] = role
        elif path.startswith('/farmer/'):
            role = 'farmer'
            request.session['user_role'] = role

    # 3. Determine display name, title and initials
    if user and user.is_authenticated:
        user_name = user.get_full_name() or user.username
        parts = user_name.strip().split()
        if len(parts) >= 2:
            user_initials = f"{parts[0][0]}{parts[-1][0]}".upper()
        elif len(parts) == 1 and parts[0]:
            user_initials = parts[0][:2].upper()
        else:
            user_initials = "AM"

        if role == 'agronomist':
            dashboard_url = 'agronomist_dashboard'
            dashboard_title = 'Agronomist Dashboard'
            user_role = 'Verified Agronomist'
        elif role == 'admin':
            dashboard_url = 'admin_dashboard'
            dashboard_title = 'Administrator Console'
            user_role = 'Platform Administrator'
        else:
            dashboard_url = 'farmer_dashboard'
            dashboard_title = 'Farmer Dashboard'
            user_role = 'Farmer'
    else:
        # Unauthenticated visitor - clean Guest state
        dashboard_url = 'login'
        dashboard_title = 'Sign In'
        user_name = None
        user_role = 'Guest'
        user_initials = 'G'

    return {
        'current_role': role,
        'user_role': role,
        'dashboard_url_name': dashboard_url,
        'dashboard_title': dashboard_title,
        'active_user_name': user_name,
        'active_user_role': user_role,
        'active_user_initials': user_initials,
    }
