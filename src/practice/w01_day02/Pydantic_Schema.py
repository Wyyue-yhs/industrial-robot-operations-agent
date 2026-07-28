from typing import Mapping


def parse_request(payload: Mapping[str, object]) -> str:
    raw = payload.get("station")
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError("station is required")
    return raw.strip()



from dataclasses import dataclass
from typing import Mapping


@dataclass(frozen=True)
class Station:
    station_id: str

    def __post_init__(self) -> None:
        if not isinstance(self.station_id, str) or not self.station_id:
            raise ValueError("domain station_id must be non-blank text")


def parse_station(payload: Mapping[str, object]) -> Station:
    raw = payload.get("station_id")
    if not isinstance(raw, str):
        raise ValueError("input station_id must be text")
    return Station(raw.strip())


print(parse_station({"station_id": " S-1 "}))


from dataclasses import dataclass


@dataclass(frozen=True)
class Percentage:
    value: int

    def __post_init__(self) -> None:
        if type(self.value) is not int or not 0 <= self.value <= 100:
            raise ValueError("percentage must be 0..100")


print(Percentage(0), Percentage(100))



