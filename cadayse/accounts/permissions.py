from django.contrib.auth import get_user_model


User = get_user_model()


# ==========================================================
# ROLE PERMISSIONS
# ==========================================================

ROLE_PERMISSIONS = {

    "admin": {
        "users",
        "customers",
        "properties",
        "services",
        "technicians",
        "payments",
        "memberships",
        "reports",
    },

    "manager": {
        "customers",
        "properties",
        "services",
        "technicians",
        "payments",
        "memberships",
        "reports",
    },

    "staff": {
        "customers",
        "properties",
        "services",
        "technicians",
        "payments",
        "memberships",
        "reports",
    },

    "technician": {
        "services",
    },

    "customer": {
        "customers",
        "properties",
        "services",
        "payments",
        "memberships",
    },
}


# ==========================================================
# CHECK PERMISSION
# ==========================================================

def has_permission(user, module):

    if not user.is_authenticated:
        return False

    if user.is_superuser:
        return True

    return module in ROLE_PERMISSIONS.get(
        user.role,
        set()
    )


# ==========================================================
# DELETE PERMISSION
# ==========================================================

def can_delete(user):

    if not user.is_authenticated:
        return False

    if user.is_superuser:
        return True

    return user.role == "admin"