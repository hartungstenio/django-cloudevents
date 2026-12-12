from django.urls import path

from django_cloudevents.views import CloudEventWebhookView

urlpatterns = [
    path("", CloudEventWebhookView.as_view(), name="webhook"),
]
