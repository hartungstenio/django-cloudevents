# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

This project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- `CloudEventWebhookView`, a base view that answers the CloudEvents HTTP webhook validation handshake (`OPTIONS`) according to the `WEBHOOK_ALLOWED_ORIGINS` and `WEBHOOK_ALLOWED_RATE` settings; subclass it and implement `post`.
- CloudEvents over WebSockets with Django Channels: `CloudEventConsumer` and `AsyncCloudEventConsumer` in `django_cloudevents.contrib.channels`, with the `cloudevents.json` subprotocol (`JSONSubprotocol`), installed with the new `websockets` extra (`django-cloudevents[websockets]`).
- Support for Python 3.14 and Django 5.2.
- A `django-cloudevents` Agent Skill, following the [Library Skills](https://library-skills.io/) project, bundled with the package for integrating and using the library in Django projects.
- A `django-cloudevents-upgrade` Agent Skill, bundled with the package, for upgrading projects across breaking changes.

### Changed

- **Breaking:** Requires the CloudEvents Python SDK 2.0 or newer, and uses its `cloudevents.core` API; the 1.x API (`cloudevents.http`, `cloudevents.abstract`, `cloudevents.conversion`) is only available as `cloudevents.v1`.

### Removed

- **Breaking:** `WebhookView` and `django_cloudevents.urls`; route your own `CloudEventWebhookView` subclass instead.
- **Breaking:** The event processors (`django_cloudevents.processors`, the `CLOUDEVENT_PROCESSORS` setting) and the `cloudevent_received` signal (`django_cloudevents.signals`); handle events in the view's `post`.
- **Breaking:** Support for Python 3.9.

## [0.0.1] - 2024-11-19

### Added

- A `request` parameter for processors.
- `@override` markers on overridden methods.

## [0.0.1a1] - 2024-11-18

## [0.0.1dev1] - 2024-11-13

[unreleased]: https://github.com/hartungstenio/django-cloudevents/compare/0.0.1...HEAD
[0.0.1]: https://github.com/hartungstenio/django-cloudevents/compare/0.0.1a1...0.0.1
[0.0.1a1]: https://github.com/hartungstenio/django-cloudevents/compare/0.0.1dev1...0.0.1a1
[0.0.1dev1]: https://github.com/hartungstenio/django-cloudevents/releases/tag/0.0.1dev1
