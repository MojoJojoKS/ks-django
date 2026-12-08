from functools import wraps
from django.contrib import messages
from django.shortcuts import redirect


def est_officier_r4_r5(user) -> bool:
    if not user.is_authenticated:
        return False
    role = getattr(user, "role", "") or getattr(user, "rang_alliance", "")
    return bool(user.is_staff or user.is_superuser or str(role).upper() in ("R4", "R5"))


def officier_r4_r5_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not est_officier_r4_r5(request.user):
            messages.error(
                request,
                "⛔ Accès refusé : cette zone est strictement réservée aux officiers R4 et R5.",
            )
            return redirect("progression:dashboard")
        return view_func(request, *args, **kwargs)

    return _wrapped_view
