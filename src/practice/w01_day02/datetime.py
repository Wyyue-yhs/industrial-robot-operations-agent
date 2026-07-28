from time import timezone

import datetime

fromisoformat = datetime.fromisoformat("2026-07-28T17:00:00+08:00")
print(fromisoformat)
print(fromisoformat.astimezone(timezone.utc).isoformat())



from datetime import datetime, timezone


local = datetime.fromisoformat("2026-07-28T17:00:00+08:00")
utc = local.astimezone(timezone.utc)
print(local.isoformat())
print(utc.utcoffset())



print("=======middle======")

def parse_aware_utc(raw:object,field_name: str)->datetime:

    if not isinstance(raw,str):
        raise ValueError(f"{field_name} must be ISO-8601 text")
    try:
     datetime_fromisoformat = datetime.fromisoformat(raw)
    except ValueError as e:
        raise ValueError(f"{field_name} must be ISO-8601 text") from e

    if datetime_fromisoformat.tzinfo is None or datetime_fromisoformat.utcoffset() is None:
        raise ValueError(f"{field_name} must be timezone-aware")
    return datetime_fromisoformat.astimezone(timezone.utc)

print(parse_aware_utc("2026-07-28T17:00:00+08:00", "deadline").isoformat())

