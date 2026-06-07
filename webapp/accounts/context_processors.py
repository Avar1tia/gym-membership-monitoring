from .permissions import is_admin


def permissions(request):
    return {"is_app_admin": is_admin(request.user)}
