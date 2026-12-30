from stix2.serialization import STIXJSONEncoder

import dataclasses


class JSONEncoder(STIXJSONEncoder):
    """
    Supports dataclasses, `stix2` objects, and timestamps.
    """
    def default(self, obj):
        if dataclasses.is_dataclass(obj):
            return dataclasses.asdict(obj)
        return super().default(obj)
