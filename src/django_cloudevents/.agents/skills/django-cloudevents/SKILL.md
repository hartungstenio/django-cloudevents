---
name: django-cloudevents
description: Official django-cloudevents usage guidance. Use when integrating or troubleshooting django-cloudevents in a Django project, including CloudEvents HTTP webhook endpoints with CloudEventWebhookView, the webhook validation handshake (WebHook-Allowed-Origin and WebHook-Allowed-Rate) and its WEBHOOK_* settings, and CloudEvents over WebSockets with the Django Channels consumers of the websockets extra.
---

# django-cloudevents

Official django-cloudevents skill for using the library's current APIs and
conventions in Django projects.

Use this skill when changing a Django application where `django-cloudevents`
is already installed. It describes consumer-side integration and usage; do not
modify the django-cloudevents library itself unless the user asks to change
the library.

## Quick Reference

- Receive CloudEvents over HTTP: subclass
  `django_cloudevents.views.CloudEventWebhookView` and implement `post`; see
  [Webhook view](#webhook-view).
- The view answers the CloudEvents webhook validation handshake (`OPTIONS`) on
  its own, controlled by `WEBHOOK_ALLOWED_ORIGINS` and `WEBHOOK_ALLOWED_RATE`;
  see [Settings](#settings).
- Parse and build events with the CloudEvents Python SDK 2.x
  (`cloudevents.core`); this library does not wrap it.
- CloudEvents over WebSockets with Django Channels:
  `django_cloudevents.contrib.channels` (extra `websockets`); see
  [WebSocket consumers](#websocket-consumers).

## Install

```console
pip install django-cloudevents              # webhook view
pip install "django-cloudevents[websockets]"  # also the Channels consumers
```

It needs Django 4.2 or newer and `cloudevents` 2.0 or newer. The view and the
consumers work without adding `"django_cloudevents"` to `INSTALLED_APPS`: the
app has no models, migrations, URLs or startup code. The package provides no
URLconf; route your own view subclasses.

## Webhook view

`CloudEventWebhookView` is a Django `View` that only adds the `OPTIONS`
handshake of the CloudEvents HTTP webhook spec. Implement `post` yourself,
parse the request with the SDK, and answer `202 Accepted` or `200 OK`:

```python
from cloudevents.core.bindings.http import HTTPMessage, from_http_event
from django.http import HttpRequest, HttpResponse
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from django_cloudevents.views import CloudEventWebhookView


@method_decorator(csrf_exempt, name="dispatch")
class OrderEventsView(CloudEventWebhookView):
    def post(self, request: HttpRequest) -> HttpResponse:
        event = from_http_event(HTTPMessage(headers=dict(request.headers), body=request.body))
        if event.get_type() == "com.example.order.created":
            handle_order(event.get_data())
        return HttpResponse(status=202)
```

```python
urlpatterns = [
    path("webhooks/orders/", OrderEventsView.as_view()),
]
```

- `from_http_event` detects binary (`ce-*` headers) and structured
  (`application/cloudevents+json`) content modes and returns a `CloudEvent`.
- Define `post` as `async def` for an async view. As with any Django view, all
  handlers of the class must be either sync or async; `options` follows them.
- Webhook senders do not send a CSRF token: exempt the view, and authenticate
  the sender in `post` if needed.

## Settings

Both are optional and read on every request:

- `WEBHOOK_ALLOWED_ORIGINS` (default `["*"]`): hosts allowed to deliver events,
  matched against the `WebHook-Request-Origin` header with Django's
  `validate_host`, so the `ALLOWED_HOSTS` patterns apply (`".example.com"`
  matches subdomains). When the origin matches, the response carries
  `WebHook-Allowed-Origin`: `*` if the setting is exactly `["*"]`, otherwise the
  requested origin. A non-matching origin gets a `200` without the header,
  which the sender treats as a refusal.
- `WEBHOOK_ALLOWED_RATE` (default `None`): an `int` (requests per minute) or
  `"*"` for unlimited, sent as `WebHook-Allowed-Rate`. When unset, the
  `WebHook-Request-Rate` sent by the client is echoed back.

```python
WEBHOOK_ALLOWED_ORIGINS = ["events.example.com"]
WEBHOOK_ALLOWED_RATE = 120
```

## WebSocket consumers

`django_cloudevents.contrib.channels` implements the CloudEvents WebSocket
binding on top of Channels. `CloudEventConsumer` (sync) and
`AsyncCloudEventConsumer` (async) negotiate a subprotocol from the client's
`Sec-WebSocket-Protocol` list, decode each frame into a CloudEvent, and encode
the ones you send. Override `receive_cloudevent` and call `send_cloudevent`:

```python
from cloudevents.core.base import BaseCloudEvent

from django_cloudevents.contrib.channels import AsyncCloudEventConsumer, JSONSubprotocol


class EventsConsumer(AsyncCloudEventConsumer):
    groups = []

    async def receive_cloudevent(self, cloudevent: BaseCloudEvent) -> None:
        await self.send_cloudevent(cloudevent)


websocket_urlpatterns = [
    path("ws/events/", EventsConsumer.as_asgi(subprotocols=[JSONSubprotocol()])),
]
```

- Pass the supported subprotocols to `__init__` (here through `as_asgi`).
  `JSONSubprotocol` handles `cloudevents.json` text frames. The first client
  subprotocol that a server one accepts wins; with no match, or no
  subprotocols configured, the connection is closed.
- `connect` and `accept` keep their Channels meaning; `accept()` without
  arguments answers with the negotiated subprotocol.
- `send_cloudevent(event, close=True)` sends and then closes the connection.
- The sync consumer has the same methods, without `async`/`await`.
- For another encoding, implement the `Subprotocol` protocol: a `subprotocol`
  class attribute and `accepts`, `encode` (returns `{"text_data": ...}` or
  `{"bytes_data": ...}`) and `decode` methods, on top of a `cloudevents`
  `Format`, as `JSONSubprotocol` does with `JSONFormat`.

## Pitfalls

- Set `groups` on consumer subclasses (`groups = []` if you use none). The
  consumers do not call the Channels `__init__` that defaults it, so without it
  the connection fails with `TypeError: 'NoneType' object is not iterable`.
- If you override the consumer's `__init__`, call
  `super().__init__(subprotocols)`, or the connection fails with an
  `AttributeError`.
- `JSONSubprotocol.decode` raises `ValueError` for frames without text (binary
  frames); it is not caught for you.
- Write `WEBHOOK_ALLOWED_ORIGINS` as a list: `("*",)` allows every origin but
  echoes it back instead of answering `*`.
- Do not import `django_cloudevents.contrib.channels` without the
  `websockets` extra: it imports `channels`.

## Troubleshooting

An `ImportError` for `channels` means the `websockets` extra is not installed.
A `403` on webhook `POST`s usually means the view is not CSRF exempt. If a
sender never starts delivering, check its `OPTIONS` request against
`WEBHOOK_ALLOWED_ORIGINS`. If WebSocket clients are closed right after
connecting, check that they request a subprotocol the consumer was given. For
the complete reference, consult the installed package's README and source.
