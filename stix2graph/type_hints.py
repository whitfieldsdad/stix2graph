from typing import Any, ClassVar, Protocol, Union

import datetime

TIMESTAMP = Union[str, datetime.date, datetime.datetime]

class DataclassInstance(Protocol):
    __dataclass_fields__: ClassVar[dict[str, Any]]
