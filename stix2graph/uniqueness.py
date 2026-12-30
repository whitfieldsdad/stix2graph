
import json
import uuid
from typing import Any
import rfc8785
from stix2graph.constants import UUID_NAMESPACE
from stix2graph.json_encoder import JSONEncoder


def get_deterministic_uuid_from_json_like_data(data: Any) -> uuid.UUID:
    plain_data = json.loads(json.dumps(data, cls=JSONEncoder))
    canonical_json = rfc8785.dumps(plain_data)
    return uuid.uuid5(uuid.UUID(UUID_NAMESPACE), canonical_json)
