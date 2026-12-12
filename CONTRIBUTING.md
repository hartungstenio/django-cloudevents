# Contributing to django-cloudevents

## Setup

Install [Hatch](https://hatch.pypa.io/). It manages every environment, so there is no
virtual environment to create or activate.

Changes must work on every Python and Django version declared in `pyproject.toml`
(Python 3.10 to 3.14, Django 4.2 to 5.2), and with the CloudEvents Python SDK 2.x API
(`cloudevents.core`).

## Project structure

- Application code lives in `src/django_cloudevents/`: `views.py` has
  `CloudEventWebhookView`, `_conf.py` reads the `WEBHOOK_*` settings, and `_compat.py`
  holds the imports that depend on the Python or Django version.
- Integrations with optional third-party packages live in `src/django_cloudevents/contrib/`
  and are installed through extras: `contrib/channels.py` (CloudEvents WebSocket consumers)
  needs the `websockets` extra (`channels`). Never import them from the rest of the
  package.
- The package has no models or migrations.
- Tests live in `tests/`, mirroring the package layout (`tests/contrib/` for
  `contrib/`), and use the Django project in `testproj/` through `manage.py`.

## Checks

CI runs all of these:

```console
hatch test                            # current Python
hatch test tests/test_views.py        # a single file
hatch test --all                      # the full Python/Django matrix
hatch fmt --check                     # Ruff lint and formatting
hatch run mypy                        # mypy, strict mode
hatch run pyrefly check               # Pyrefly, strict preset
```

`hatch fmt` (without `--check`) fixes what Ruff can fix. mypy and Pyrefly check `src`,
`testproj` and `tests`.

## Tests

Every behavior change needs tests:

- Group the tests for a class or module in one `Test<Name>` class, with methods named
  `test_<method>_<scenario>`, in the same order as the source file.
- Cover both the synchronous and the asynchronous variant of an API, such as
  `CloudEventConsumer` and `AsyncCloudEventConsumer`; mark async tests with
  `pytest.mark.asyncio`.
- Build requests with the `rf` (`RequestFactory`) fixture and change settings with
  `override_settings`. Use the `cloudevent` fixture in `tests/conftest.py` for event
  attributes, and mocks for the Channels base class methods.

## Conventions

- Preserve strict typing and the existing type annotations, with `@override` on
  overridden methods.
- Follow the Ruff configuration, including the 120-character line limit and pep257
  docstrings.
- Import version-dependent names (`override`, `deprecated`, `NotRequired`, `TypedDict`,
  `Unpack`, `Signal`) from `django_cloudevents._compat`, and keep the `typing-extensions` marker in
  `pyproject.toml` covering every Python version that needs it.
- Read `WEBHOOK_*` settings only through `django_cloudevents._conf.settings`.
- Keep synchronous and asynchronous variants of a paired API behaviorally equivalent.
- Use the CloudEvents SDK (`cloudevents.core` events, formats and bindings) and the Django
  and Channels APIs instead of reimplementing them.

## GitHub Actions

- Every action used in `.github/workflows/` (and local `action.yml` files) is pinned by
  `.github/workflows/actions.lock`, managed by the `gh actions-lock` extension.
- After editing a workflow or `action.yml`, run `gh actions-lock` and commit the lockfile in
  the same change. Never edit `actions.lock` by hand.
- Check with `gh actions-lock --verify` (read-only). If a tag moved upstream, investigate
  before running `gh actions-lock --relock`; never use `--accept-moved` without confirming
  why the commit disappeared.
- New workflows must declare minimal `permissions` and use `persist-credentials: false` on
  `actions/checkout`.

## Documentation

- Update `README.md` when a change affects documented behavior, public APIs,
  configuration, installation, or usage.
- Add user-visible changes to the `[Unreleased]` section of `CHANGELOG.md`.

## Pull requests

Keep them small and focused. Describe what changed and why, how it was tested, and any
breaking changes or actions required from users.

## Issues

Include the django-cloudevents, Python, Django, CloudEvents SDK (`cloudevents`) and, for
the WebSocket consumers, Channels versions, steps to reproduce, the expected and observed
behavior, and any traceback. Leave out tokens, credentials, and private data.
