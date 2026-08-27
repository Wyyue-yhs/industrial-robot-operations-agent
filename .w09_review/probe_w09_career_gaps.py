from __future__ import annotations

from dataclasses import replace
from pathlib import Path
import json
import sys


REFERENCE = Path(
    "/mnt/c/Users/Administrator/.codex/visualizations/2026/08/10/"
    "019fea36-8d46-7153-a742-904d87b73cd1/w09_inputs/"
    "W09_参考代码_静态与Fallback已验证"
)
sys.path.insert(0, str(REFERENCE))

from career import ApplicationRegister, JobRecord, decide_job


def record(index: int = 1, **changes: object) -> JobRecord:
    value = JobRecord(
        company=f"Company {index}",
        role_title="Industrial AI Engineer",
        role_url=f"https://example.com/role-{index}",
        jd_published_date="2026-09-20",
        retrieved_at="2026-09-24",
        source_name="official careers",
        source_url="https://example.com/careers",
        required_skills=("Python", "ROS 2"),
        evidence_skills=("Python",),
        skill_match_percent=72,
        pass_or_work_authorization="verify",
        salary_text="verify",
        overtime_oncall="occasional",
        resume_version="resume-v1",
        application_result="SUBMITTED",
        sample=False,
    )
    return replace(value, **changes)


def main() -> None:
    bool_match_queue = decide_job(record(application_result="READY", skill_match_percent=True)).queue
    reversed_dates_queue = decide_job(
        record(
            application_result="READY",
            jd_published_date="2026-09-24",
            retrieved_at="2026-09-20",
        )
    ).queue

    sample_register = ApplicationRegister()
    sample_bypass = True
    try:
        sample_register.add(record(sample=True, application_result="SUBMITTED"))
    except ValueError:
        sample_bypass = False

    count_register = ApplicationRegister()
    sixth_accepted = True
    try:
        for index in range(1, 7):
            count_register.add(record(index))
    except ValueError:
        sixth_accepted = False

    print(
        json.dumps(
            {
                "bool_match_queue": bool_match_queue,
                "retrieved_before_published_queue": reversed_dates_queue,
                "sample_submitted_bypasses_register": sample_bypass,
                "sixth_application_accepted": sixth_accepted,
                "private_receipt_field_present": False,
                "trusted_attestation_field_present": False,
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
