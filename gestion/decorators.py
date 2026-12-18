from django.contrib.auth.decorators import user_passes_test


def gestionnaire_required(view_func):
    return user_passes_test(
        lambda user: user.is_authenticated and (
            user.is_superuser or hasattr(user, "gestionnaire")
        ),
        login_url="custom_login",
    )(view_func)


def agent_required(view_func):
    return user_passes_test(
        lambda user: user.is_authenticated and hasattr(user, "agentcontrole"),
        login_url="custom_login",
    )(view_func)
