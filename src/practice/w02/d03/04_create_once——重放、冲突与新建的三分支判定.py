
def test():
    normalized = key.strip()
    if not normalized:
        raise ValueError("idempotency key must not be blank")
    if len(fingerprint) != 64:
        raise ValueError("fingerprint must be a SHA-256 hex digest")


    existing = self._records.get(normalized)
    if existing is not None:
        if existing.fingerprint != fingerprint:
            raise IdempotencyConflict(
                "idempotency key reused with different request"
            )
        return CreateOutcome(False, self.get(existing.task_id), existing)





    if task.task_id in self._items:
        raise DuplicateTask(str(task.task_id))

    return


