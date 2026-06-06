from django.shortcuts import redirect, render
from functools import wraps

def role_required(allowed_roles):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            
            # Auto-allow superuser/staff for teacher pages
            if 'TEACHER' in allowed_roles and (request.user.is_superuser or request.user.is_staff):
                return view_func(request, *args, **kwargs)
            
            try:
                profile = request.user.profile
                # Case-insensitive check
                if any(profile.role.upper() == r.upper() for r in allowed_roles):
                    return view_func(request, *args, **kwargs)
                else:
                    return render(request, '403.html', status=403)
            except Exception:
                return render(request, '403.html', status=403)
                
        return _wrapped_view
    return decorator

def teacher_required(view_func):
    return role_required(['TEACHER'])(view_func)

def student_required(view_func):
    return role_required(['STUDENT'])(view_func)
