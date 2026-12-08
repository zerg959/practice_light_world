from rest_framework import permissions
from users.models import Role


class IsAdminRole(permissions.BasePermission):
    """
    Разрешение, предоставляющее доступ только пользователям с ролью ADMIN.
    """
    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == Role.ADMIN
        )
