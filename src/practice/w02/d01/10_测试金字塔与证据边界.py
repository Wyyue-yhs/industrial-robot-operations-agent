def evidence_level(*, executed: bool, used_fake: bool) -> str:
    if executed and not used_fake:
        return "R"
    if executed and used_fake:
        return "M"
    return "P"


def assert_error_contract(response: HttpResponse, status: int, code: str) -> None:
    if response.status != status:
        raise AssertionError((response.status, status))
    if response.body["error"]["code"] != code:
        raise AssertionError(response.body)








class ExplodingApplication:
    def get_task(self, task_id: UUID) -> dict[str, object]:
        raise RuntimeError("password=do-not-leak; host=internal-db")


def test_unknown_error_contract(adapter_factory: object) -> None:
    adapter = adapter_factory(ExplodingApplication())
    response = adapter.get_task(
        "00000000-0000-0000-0000-000000000299"
    )
    encoded = str(response.body)
    assert response.status == 500
    assert response.body["error"]["code"] == "INTERNAL_ERROR"
    assert "password" not in encoded
    assert "internal-db" not in encoded