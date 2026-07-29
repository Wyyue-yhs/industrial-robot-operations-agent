import unittest


def snapshot(events: list[str]) -> tuple[str, ...]:
    return tuple(events)


events = ["created", "approved"]
snapshot1 = tuple(events)
events.append("running")
snapshot2 = tuple(events)
print(snapshot1) #('created', 'approved')
print(snapshot2) # ('created', 'approved', 'running')


class EventStore:
    def __init__(self) -> None:
        self._events: list[str] = []

    def append(self, event: str) -> None:
        self._events.append(event)

    def list_events(self) -> tuple[str, ...]:
        return tuple(self._events)


store = EventStore()
store.append("created")  #输出 `('created',)`。
print(store.list_events())

print("==============unittest==============")
class SnapshotTest(unittest.TestCase):
    def test_result_is_tuple(self) -> None:
        store = EventStore()
        store.append("one")
        self.assertEqual(store.list_events(), ("one",))
        self.assertIsInstance(store.list_events(), tuple)

    def test_old_snapshot_does_not_change(self) -> None:
        store = EventStore()
        store.append("one")
        old = store.list_events()
        store.append("two")
        self.assertEqual(old, ("one",))
        self.assertEqual(store.list_events(), ("one", "two"))

