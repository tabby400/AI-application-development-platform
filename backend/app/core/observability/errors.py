import sentry_sdk


def capture_error(exception: Exception, context: dict = None):
    """
    Centralized Sentry error capture for Veyron agents.
    Keeps all agent error reporting consistent.
    """

    with sentry_sdk.push_scope() as scope:

        if context:
            for key, value in context.items():
                scope.set_extra(key, value)

        sentry_sdk.capture_exception(exception)