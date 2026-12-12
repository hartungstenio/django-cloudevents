import sys
from typing import Any

import django
from asgiref.sync import sync_to_async
from django.dispatch import Signal as _DjangoSignal

if sys.version_info < (3, 12):
    from typing_extensions import NotRequired, Unpack, override
else:
    from typing import NotRequired, Unpack, override

if sys.version_info < (3, 13):
    from typing_extensions import deprecated
else:
    from warnings import deprecated

if sys.version_info < (3, 15):
    from typing_extensions import TypedDict
else:
    from typing import TypedDict

if django.VERSION >= (5, 0):
    Signal = _DjangoSignal
else:

    class Signal(_DjangoSignal):  # type: ignore[no-redef]
        # pyrefly: ignore [missing-override-decorator]
        async def asend(self, *args: Any, **kwargs: Any) -> Any:  # noqa: ANN401
            return await sync_to_async(self.send)(*args, **kwargs)


__all__ = [
    "NotRequired",
    "Signal",
    "TypedDict",
    "Unpack",
    "deprecated",
    "override",
]
