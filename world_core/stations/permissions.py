from rest_framework import permissions
from users.models import Role


class IsAdminRole(permissions.BasePermission):
    """
    Разрешение, предоставляющее доступ только пользователям с ролью ADMIN.
    """
    message = "Доступ разрешен только администраторам."

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == Role.ADMIN
        )


class IsAdminOrReadOnly(permissions.BasePermission):
    """
    Разрешение: чтение для всех авторизованных, запись — только ADMIN.
    Применяется к CRUD-операциям станций и контроллеров.
    """
    message = "Изменение данных доступно только администраторам."

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.role == Role.ADMIN


class IsStationService(permissions.BasePermission):
    """
    Задел под WPF-приложение станции.
    В MVP станция аутентифицируется через сервисного администратора,
    поэтому этот класс пока дублирует IsAdminRole.
    В будущем: отдельная роль SERVICE или проверка по serial_number станции.
    """
    message = "Эндпоинт доступен только приложению станции."

    def has_permission(self, request, view):
        # MVP: станция работает под сервисным админом.
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == Role.ADMIN
        )
