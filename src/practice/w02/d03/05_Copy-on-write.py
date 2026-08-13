


items = dict(self._items)
events = {key: list(value) for key, value in self._events.items()}
records = dict(self._records)



items[task.task_id] = task
events[task.task_id] = []
records[normalized] = record


self._before_commit()
self._items = items
self._events = events
self._records = records
return CreateOutcome(True, task, record)