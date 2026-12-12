---
name: django-cloudevents-upgrade
description: Official django-cloudevents upgrade guidance. Use when upgrading django-cloudevents in a Django project, or when fixing errors from imports, URLs or settings it no longer supports, such as WebhookView, django_cloudevents.urls, django_cloudevents.processors, CLOUDEVENT_PROCESSORS or the cloudevent_received signal, or from the CloudEvents SDK 1.x API (cloudevents.http, cloudevents.abstract).
---

# Upgrade django-cloudevents

Use this skill when upgrading `django-cloudevents` in a Django project. It
changes the project's code, never the django-cloudevents library itself.

1. Find the installed version (`pip show django-cloudevents`, or the lock
   file) and the target version.
2. Apply, in order, every section below whose version is newer than the
   installed one and not newer than the target. `Unreleased` describes changes
   not yet published.
3. Run the project's tests and `python manage.py check`, and fix what remains.

For how to use the current APIs, follow the `django-cloudevents` skill.

## Unreleased

This release removes the processor-based webhook of 0.0.1 without a
deprecation period, and moves to the CloudEvents Python SDK 2.x. It also needs
Python 3.10 or newer.

### `WebhookView`, `django_cloudevents.urls`, processors and signals were removed

`WebhookView`, the `django_cloudevents.urls` URLconf, the
`django_cloudevents.processors` module (`EventProcessor`,
`SyncEventProcessor`, `AsyncEventProcessor`, `AcceptEventProcessor`,
`event_processors`), the `CLOUDEVENT_PROCESSORS` setting and the
`cloudevent_received` signal (`django_cloudevents.signals`) are gone.
Importing them raises `ImportError`, and including the URLconf makes
`manage.py check` fail with `ModuleNotFoundError: No module named
'django_cloudevents.urls'`.

Find the affected code:

```console
grep -rnE "django_cloudevents\.(urls|processors|signals)|\bWebhookView\b|CLOUDEVENT_PROCESSORS|cloudevent_received" --include=*.py .
```

The pattern misses multi-line imports, such as `processors` inside
`from django_cloudevents import (...)`; step 3 catches those.

Replace the URLconf, the processors and the signal receivers with a
`CloudEventWebhookView` subclass that parses the event in `post` and
dispatches it on its type. It keeps answering the `OPTIONS` handshake with the
same `WEBHOOK_ALLOWED_ORIGINS` and `WEBHOOK_ALLOWED_RATE` settings. Unlike
`WebhookView`, it is not CSRF exempt: exempt it yourself, or webhook `POST`s
get a `403`.

```python
# Before
# settings.py
CLOUDEVENT_PROCESSORS = {
    "com.example.order.created": {
        "BACKEND": "orders.processors.OrderCreatedProcessor",
        "OPTIONS": {"status_code": HTTPStatus.ACCEPTED},
    },
    "com.example.order.cancelled": {
        "BACKEND": "django_cloudevents.processors.AcceptEventProcessor",
    },
}

# urls.py
urlpatterns = [
    path("webhooks/", include("django_cloudevents.urls", namespace="django_cloudevents")),
]

# orders/processors.py
from cloudevents.abstract import CloudEvent
from django.http import HttpRequest, HttpResponse

from django_cloudevents.processors import SyncEventProcessor


class OrderCreatedProcessor(SyncEventProcessor):
    def __init__(self, *, status_code: HTTPStatus = HTTPStatus.ACCEPTED) -> None:
        self.status_code = status_code

    def process_event(self, cloudevent: CloudEvent, request: HttpRequest) -> HttpResponse | None:
        create_order(cloudevent.data)
        return HttpResponse(status=self.status_code)


# orders/receivers.py
from django.dispatch import receiver

from django_cloudevents.signals import cloudevent_received


@receiver(cloudevent_received)
def log_cloudevent(sender, cloudevent, **kwargs):
    logger.info("Received %s", cloudevent["type"])
```

```python
# After
# orders/views.py
from http import HTTPStatus

from cloudevents.core.bindings.http import HTTPMessage, from_http_event
from django.http import HttpRequest, HttpResponse
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from django_cloudevents.views import CloudEventWebhookView


@method_decorator(csrf_exempt, name="dispatch")
class OrderEventsView(CloudEventWebhookView):
    http_method_names = ["post", "options"]

    def post(self, request: HttpRequest) -> HttpResponse:
        event = from_http_event(HTTPMessage(headers=dict(request.headers), body=request.body))
        logger.info("Received %s", event.get_type())

        match event.get_type():
            case "com.example.order.created":
                create_order(event.get_data())
            case "com.example.order.cancelled":
                pass
            case _:
                return HttpResponse(status=HTTPStatus.UNSUPPORTED_MEDIA_TYPE)

        return HttpResponse(status=HTTPStatus.ACCEPTED)


# urls.py
urlpatterns = [
    path("webhooks/", OrderEventsView.as_view(), name="webhook"),
]
```

- Delete `CLOUDEVENT_PROCESSORS` from the settings, and the processor
  classes once their logic has moved into the view (or into functions the
  view calls).
- `WebhookView` answered `415 Unsupported Media Type` for event types without
  a processor and `202 Accepted` when the processor returned `None`; keep
  those statuses if the senders rely on them.
- Move the `cloudevent_received` receivers' code into `post`, before the
  dispatch, or send your own `Signal` from there.
- `reverse("django_cloudevents:webhook")` no longer resolves: reverse the
  name of your own route instead.
- For an async view, define `post` as `async def`, as `AsyncEventProcessor`
  subclasses did with `aprocess_event`. All the view's handlers must be either
  sync or async; `options` follows them.

### The CloudEvents Python SDK 2.x API is required

django-cloudevents now requires `cloudevents>=2.0` and its `cloudevents.core`
API. In 2.x, the 1.x modules `cloudevents.http`, `cloudevents.abstract` and
`cloudevents.conversion` only exist under `cloudevents.v1`, so code that
imports them raises `ModuleNotFoundError`.

Find the affected code:

```console
grep -rnE "cloudevents\.(http|abstract|conversion|sdk|pydantic|kafka)\b" --include=*.py .
```

Rewrite it with `cloudevents.core`. Events are read through getters instead
of item access and attributes:

```python
# Before
from cloudevents.abstract import CloudEvent
from cloudevents.conversion import to_structured
from cloudevents.http import from_http

event: CloudEvent = from_http(request.headers, request.body)
event["type"], event["source"], event.data
headers, body = to_structured(event)

# After
from cloudevents.core.base import BaseCloudEvent
from cloudevents.core.bindings.http import HTTPMessage, from_http_event, to_structured_event

event: BaseCloudEvent = from_http_event(HTTPMessage(headers=dict(request.headers), body=request.body))
event.get_type(), event.get_source(), event.get_data()
message = to_structured_event(event)
headers, body = message.headers, message.body
```

As a stopgap, the old imports keep working with the `v1` prefix
(`from cloudevents.v1.http import from_http`), but the events they return are
not the `BaseCloudEvent` that the WebSocket consumers and the rest of
`cloudevents.core` expect.
