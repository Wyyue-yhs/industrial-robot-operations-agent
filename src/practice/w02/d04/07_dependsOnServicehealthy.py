def has_healthy_dependency(compose_text: str) -> bool:
    return (
        "depends_on:" in compose_text
        and "condition: service_healthy" in compose_text
    )



def startup_contract_errors(compose_text: str) -> list[str]:
    errors = []
    if "depends_on:" not in compose_text:
        errors.append("api dependency missing")
    if "condition: service_healthy" not in compose_text:
        errors.append("api does not wait for healthy db")
    return errors


def readiness_after_disconnect(service: HealthService, probe: SpyProbe) -> int:
    probe.error = ConnectionError("db host and password secret")
    return service.ready().status

