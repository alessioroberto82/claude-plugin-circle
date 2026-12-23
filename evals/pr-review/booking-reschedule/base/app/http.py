class Forbidden(Exception):
    pass


ROUTES = []


def route(method, path):
    def register(handler):
        ROUTES.append((method, path, handler))
        return handler

    return register


def require_user(request):
    if request.user is None:
        raise Forbidden("login required")
    return request.user


def require_admin(request):
    user = require_user(request)
    if not user.is_admin:
        raise Forbidden("admin only")
    return user


def json_response(payload, status=200):
    return payload, status, {"Content-Type": "application/json"}


def error_response(status, message):
    return json_response({"error": {"status": status, "message": message}}, status)
