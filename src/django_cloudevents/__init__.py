"""Django integration for CloudEvents.

This package integrates the CloudEvents Python SDK (``cloudevents.core``)
with Django.

The main features include:

- :class:`~django_cloudevents.views.CloudEventWebhookView`, a base view that
  handles the CloudEvents HTTP webhook validation handshake (``OPTIONS``)
  according to the ``WEBHOOK_*`` settings
- WebSocket consumers for Django Channels in
  :mod:`django_cloudevents.contrib.channels`, installed with the
  ``websockets`` extra

Quick start::

    from django.urls import path
    from django_cloudevents.views import CloudEventWebhookView


    class MyWebhookView(CloudEventWebhookView):
        async def post(self, request):
            # Process the CloudEvent
            return HttpResponse(status=202)


    urlpatterns = [
        path("webhook/", MyWebhookView.as_view()),
    ]

For more information about CloudEvents, see:
https://cloudevents.io/
"""

import django_stubs_ext

django_stubs_ext.monkeypatch()

del django_stubs_ext
