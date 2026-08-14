

def has_pg_isready(compose_text: str) -> bool:
    return "pg_isready" in compose_text


def db_health_tokens(compose_text: str) -> list[str]:
    required = ["healthcheck:", "pg_isready", "interval:", "timeout:", "retries:"]
    return [token for token in required if token not in compose_text]



def validate_db_exposure(compose_text: str) -> list[str]:
    errors = []
    if '"5432:5432"' in compose_text or "'5432:5432'" in compose_text:
        errors.append("database must not publish host port 5432")
    if "pg_isready" not in compose_text:
        errors.append("database healthcheck missing")
    return errors


