
@dataclass(frozen=True)
class IdempotencyRecord:
    key: str
    fingerprint: str
    task_id: UUID
    status_code: int
    response_json: str

def response_body(self) -> dict[str, object]:
    value = json.loads(self.response_json)
    if not isinstance(value, dict):
        raise RuntimeError("stored response must be a JSON object")
    return value



@dataclass(frozen=True)
class CreateOutcome:
    created: bool
    task: InspectionTask
    record: IdempotencyRecord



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
