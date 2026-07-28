from markdown_it.rules_core import replace

stations=("a","b","c","d","e","f","g","h")

print(type(stations))

# new = replace(stations, stations + ("i",), )
#
# print(stations)
# print(new)
# print(type(new))


from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Route:
    stations: tuple[str, ...]
    active: bool = True


original = Route(("ST-01", "ST-02"))

updated = replace(
    original,
    stations=original.stations + ("ST-03",),
)

print(original.stations)
print(updated.stations)
print(original is updated)