"""W02-D04 ? 7 ??????????????"""

import tempfile
import unittest
from pathlib import Path

from industrial_task_service.health import HealthService
from scripts.check_deployment_files import validate_deployment_files


REQUIRED_FILES = ("Dockerfile", "compose.yaml", ".env.example", ".dockerignore")


class SpyProbe:
    def __init__(self, error: Exception | None = None) -> None:
        self.calls = 0
        self.error = error

    def ping(self) -> None:
        self.calls += 1
        if self.error is not None:
            raise self.error


class DeploymentStaticTests(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(__file__).resolve().parents[1]

    def test_liveness_does_not_probe_database(self) -> None:
        probe = SpyProbe(ConnectionError("must not be called"))
        response = HealthService(probe).liveness()
        self.assertEqual(200, response.status_code)
        self.assertEqual({"status": "ok"}, response.body)
        self.assertEqual(0, probe.calls)

    def test_readiness_returns_ready_after_one_probe(self) -> None:
        probe = SpyProbe()
        response = HealthService(probe).readiness()
        self.assertEqual(200, response.status_code)
        self.assertEqual({"status": "ready"}, response.body)
        self.assertEqual(1, probe.calls)

    def test_readiness_failure_is_redacted(self) -> None:
        probe = SpyProbe(ConnectionError("password=secret host=db"))
        response = HealthService(probe).readiness()
        self.assertEqual(503, response.status_code)
        self.assertEqual({"status": "not_ready"}, response.body)
        self.assertNotIn("password", str(response.body))

    def test_current_deployment_files_pass_static_gate(self) -> None:
        self.assertEqual((), validate_deployment_files(self.root))

    def test_missing_file_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            issues = validate_deployment_files(Path(directory))
        self.assertIn("missing file: Dockerfile", issues)

    def test_missing_healthcheck_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in REQUIRED_FILES:
                (root / name).write_text(
                    (self.root / name).read_text(encoding="utf-8"),
                    encoding="utf-8",
                )
            dockerfile = root / "Dockerfile"
            dockerfile.write_text(
                dockerfile.read_text(encoding="utf-8").replace(
                    "HEALTHCHECK", "# healthcheck removed"
                ),
                encoding="utf-8",
            )
            issues = validate_deployment_files(root)
        self.assertTrue(any("HEALTHCHECK" in issue for issue in issues))

    def test_literal_password_and_host_network_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in REQUIRED_FILES:
                (root / name).write_text(
                    (self.root / name).read_text(encoding="utf-8"),
                    encoding="utf-8",
                )
            compose = root / "compose.yaml"
            compose.write_text(
                compose.read_text(encoding="utf-8")
                + "\n    network_mode: host\n    POSTGRES_PASSWORD: postgres\n",
                encoding="utf-8",
            )
            issues = validate_deployment_files(root)
        self.assertIn("compose.yaml: literal database password is forbidden", issues)
        self.assertIn("compose.yaml: host network is forbidden for this lab", issues)


if __name__ == "__main__":
    unittest.main()
