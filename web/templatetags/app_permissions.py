from django import template

register = template.Library()


@register.filter
def has_app_perm(user, permission_code):
    if not getattr(user, "is_authenticated", False):
        return False

    if getattr(user, "is_superuser", False):
        return True

    try:
        staff = getattr(user, "staff", None)
        if staff and staff.has_app_perm(permission_code):
            return True
    except Exception:
        return False

    return False