from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).parent
W11 = ROOT / ".w11_review" / "generate_w11.py"
W13 = ROOT / ".w13_review" / "generate_w13.py"


def one(text: str, old: str, new: str) -> str:
    count = text.count(old)
    if count != 1:
        raise RuntimeError(f"expected one match, got {count}: {old[:120]!r}")
    return text.replace(old, new, 1)


def fix_w11() -> None:
    text = W11.read_text(encoding="utf-8")
    replacements = {
        "'technical_ok and evidence_ok and risk_closed'":
        "'technical_report.status == \"PASSED\" and evidence_report.status == \"PASSED\" and risk_report.open_blockers == 0 and evidence_report.hashes_valid is True'",
        "'all(temp_files) and not output.exists()'":
        "'len(temp_files) == len(required_names) and all(p.exists() and p.parent == staging_dir for p in temp_files) and observed_hashes == expected_hashes and publish_mode == \"ATOMIC_RENAME\" and not output.exists()'",
        "'all((authentic,annotated,assigned,audited,atomic))'":
        "'len(items) == 5 and len({item.name for item in items}) == 5 and {item.name for item in items} == required_names and all(item.status == \"PASSED\" and item.evidence_result == \"ok\" for item in items)'",
        "'non_root and read_only_fs and python_version == pinned_version'":
        "'type(non_root) is bool and non_root is True and type(read_only_fs) is bool and read_only_fs is True and python_version == pinned_version and health_raw.exit_code == 0 and health_raw.status == \"healthy\"'",
        "'queue_m and camera_r and agent_r and edge_r and resource_r'":
        "'len(items) == 5 and len({item.name for item in items}) == 5 and {item.name for item in items} == required_names and all(item.status == \"PASSED\" and item.evidence_level == required_levels[item.name] and item.evidence_result == \"ok\" for item in items)'",
        "'queue_m and receipt_raw and container_raw and resource_raw'":
        "'queue_report.status == \"PASSED\" and receipt_ref.verify(root) == \"ok\" and container_ref.verify(root) == \"ok\" and resource_ref.verify(root) == \"ok\"'",
        "'gate_a == \"PASS\" and gate_b == \"PASS\" and no_robot_dispatch'":
        "'gate_a_report.status == \"PASSED\" and gate_b_report.status == \"PASSED\" and dispatch_count == 0 and gate_a_report.hashes_valid is True and gate_b_report.hashes_valid is True'",
        "'weekly_report_raw and stopped and gates_documented'":
        "'weekly_report_ref.verify(root) == \"ok\" and stopped_at is not None and stopped_at <= deadline and gate_report.status == \"PASSED\" and gate_report.hashes_valid is True'",
    }
    for old, new in replacements.items():
        text = one(text, old, new)

    start = text.index("def svg(day: Day, idx: int, topic: str) -> str:\n")
    end = text.index("\ndef _explicit_inputs(condition: str) -> tuple[str, ...]:\n", start)
    new_svg = r'''def _svg_label(value: str, limit: int = 14) -> tuple[str, str]:
    if len(value) <= limit:
        return value, ""
    for separator in (" ", "_", "/", "→"):
        parts = [part for part in value.split(separator) if part]
        if len(parts) > 1:
            pairs = [
                (separator.join(parts[:i]), separator.join(parts[i:]))
                for i in range(1, len(parts))
            ]
            return min(pairs, key=lambda pair: max(len(pair[0]), len(pair[1])))
    return value, ""


def _visual_terms(topic: str) -> list[str]:
    bank = (
        ("JobSnapshot", "JobSnapshot"), ("Application", "Application"),
        ("Claim", "Claim"), ("Cover Letter", "Cover Letter"),
        ("Resume", "Resume"), ("Talk", "Talk Artifact"),
        ("RawSampleRecord", "Raw Sample"), ("Dataset Card", "Dataset Card"),
        ("EvidenceReference", "Evidence Ref"), ("content SHA", "SHA-256"),
        ("SHA", "SHA-256"), ("UTC", "UTC"), ("72", "72小时"),
        ("Session", "Session"), ("标签", "标签"), ("来源", "来源"),
        ("许可", "许可"), ("隐私", "隐私"), ("路径", "路径"),
        ("原始", "Raw"), ("采集", "采集"), ("标注", "标注"),
        ("划分", "Split"), ("泄漏", "泄漏"), ("指纹", "Fingerprint"),
        ("预处理", "Preprocess"), ("tensor", "Tensor"), ("CNN", "CNN"),
        ("TrainConfig", "TrainConfig"), ("validation", "Validation"),
        ("Checkpoint", "Checkpoint"), ("ONNX", "ONNX"),
        ("混淆矩阵", "混淆矩阵"), ("Precision", "Precision"),
        ("Recall", "Recall"), ("F1", "F1"), ("UNCERTAIN", "UNCERTAIN"),
        ("阈值", "阈值"), ("Test", "Test封存"), ("test", "Test封存"),
        ("Outbox", "Outbox"), ("event_id", "event_id"),
        ("Lease", "Lease"), ("租约", "Lease"), ("Ack", "Ack/Nack"),
        ("断网", "断网"), ("UNKNOWN", "UNKNOWN"), ("Backpressure", "背压"),
        ("Health", "Health"), ("Gate", "Gate"), ("证据", "证据"),
        ("hard gate", "Hard Gate"), ("TARGET", "TARGET"),
        ("STRETCH", "STRETCH"), ("NO_GO", "NO_GO"),
        ("Industrial Edge", "Industrial Edge"), ("Digital Twin", "Digital Twin"),
        ("人工确认", "人工确认"), ("回执", "私有回执"),
        ("原子", "原子发布"), ("公开", "公开边界"),
    )
    values: list[str] = []
    for needle, label in bank:
        if needle.casefold() in topic.casefold() and label not in values:
            values.append(label)
    for fallback in ("输入", "守卫", "失败", "证据"):
        if len(values) >= 4:
            break
        if fallback not in values:
            values.append(fallback)
    return values[:4]


def _layout(topic: str) -> str:
    if any(word in topic for word in ("状态机", "Outbox", "终态", "UNKNOWN", "状态、人工确认")):
        return "state"
    if any(word in topic for word in ("采集链路", "训练循环", "原子发布", "投递", "逐句追溯", "回执")):
        return "flow"
    if any(word in topic for word in ("Gate", "门", "审计", "TDD", "证据审计")):
        return "gate"
    if any(word in topic for word in ("映射", "血缘", "关联", "链接", "版本一致")):
        return "mapping"
    return "compare"


def _flow_labels(topic: str, layout: str) -> list[str]:
    if layout == "state":
        if "Application" in topic or "投递" in topic:
            return ["DRAFT", "人工确认", "执行", "私有回执"]
        if "Outbox" in topic or "队列" in topic:
            return ["PENDING", "LEASED", "ACK/DEAD", "审计"]
        if "采集" in topic:
            return ["READY", "CAPTURED", "FAIL", "Ledger"]
        return ["输入", "VALID", "UNKNOWN", "唯一终态"]
    if "发布" in topic:
        return ["临时目录", "校验哈希", "原子替换", "拒绝覆盖"]
    if "训练" in topic:
        return ["Train", "Validation", "Checkpoint", "Test封存"]
    if "Talk" in topic or "讲解" in topic:
        return ["脚本", "本人录音", "评分", "复测"]
    if "采集" in topic:
        return ["计划", "读取", "字节哈希", "Manifest"]
    if "投递" in topic:
        return ["Review包", "本人确认", "提交", "私有回执"]
    return ["输入", "严格校验", "有限提交", "证据"]


def svg(day: Day, idx: int, topic: str) -> str:
    risk = risk_for(topic)
    layout = _layout(topic)
    terms = _flow_labels(topic, layout) if layout in {"flow", "state"} else _visual_terms(topic)
    colors = (
        ("#E6F1FB", "#185FA5", "#0C447C"),
        ("#EAF3DE", "#3B6D11", "#27500A"),
        ("#FAEEDA", "#BA7517", "#633806"),
        ("#EEEDFE", "#534AB7", "#3C3489"),
    )
    lines = [
        '<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">',
        f'<title>W{11 if day.n else 11} 单元{idx}：{esc(topic)}</title>',
        f'<desc>{esc(topic)}；布局={layout}；风险={esc(risk)}</desc>',
        f'<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">{esc(topic)}</text>',
    ]
    if layout in {"flow", "state"}:
        marker = f"week-unit-{day.n}-{idx}-arrow"
        lines.append(f'<defs><marker id="{marker}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>')
        xs = (40, 190, 340, 490)
        for i, label in enumerate(terms):
            fill, stroke, ink = colors[i]
            lines += [
                f'<rect x="{xs[i]}" y="54" width="130" height="68" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>',
                f'<text x="{xs[i]+65}" y="83" text-anchor="middle" font-size="12" font-weight="500" fill="{ink}">{esc(label)}</text>',
                f'<text x="{xs[i]+65}" y="105" text-anchor="middle" font-size="11" fill="{stroke}">{"状态" if layout == "state" else "步骤"} {i+1}</text>',
            ]
            if i < 3:
                lines.append(f'<line x1="{xs[i]+133}" y1="88" x2="{xs[i+1]-5}" y2="88" stroke="#888780" stroke-width="1.5" marker-end="url(#{marker})"/>')
    elif layout == "gate":
        positions = ((55, 48), (375, 48), (55, 132), (375, 132))
        for i, ((x, y), label) in enumerate(zip(positions, terms)):
            fill, stroke, ink = colors[i]
            first, second = _svg_label(label)
            lines += [f'<rect x="{x}" y="{y}" width="250" height="66" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>',
                      f'<text x="{x+125}" y="{y+25}" text-anchor="middle" font-size="12" font-weight="500" fill="{ink}">{esc(first)}</text>']
            lines.append(f'<text x="{x+125}" y="{y+47}" text-anchor="middle" font-size="11" fill="{stroke}">{esc(second or ("Gate输入" if i < 2 else "Gate结论"))}</text>')
    else:
        xs = (40, 196, 352, 508)
        widths = (140, 140, 140, 132)
        for i, label in enumerate(terms):
            fill, stroke, ink = colors[i]
            first, second = _svg_label(label)
            lines += [f'<rect x="{xs[i]}" y="48" width="{widths[i]}" height="76" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>',
                      f'<text x="{xs[i]+widths[i]/2:g}" y="72" text-anchor="middle" font-size="12" font-weight="500" fill="{ink}">{esc(first)}</text>',
                      f'<text x="{xs[i]+widths[i]/2:g}" y="97" text-anchor="middle" font-size="11" fill="{stroke}">{esc(second or ("映射项" if layout == "mapping" else "核对项"))}</text>']
    lines += [
        '<rect x="40" y="224" width="600" height="60" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>',
        f'<text x="60" y="247" font-size="12" font-weight="500" fill="#633806">❌ {esc(risk)}</text>',
        f'<text x="60" y="269" font-size="11" fill="#7A5A1E">参考={esc(day.evidence)}；真实事实仍按主体、时间与 raw 单独判级</text>',
        '</svg>',
    ]
    return "\n".join(lines)
'''
    text = text[:start] + new_svg + text[end:]
    W11.write_text(text, encoding="utf-8", newline="\n")


def fix_w13() -> None:
    text = W13.read_text(encoding="utf-8")
    replacements = {
        '"all(must_have) and authorization_known and location_allowed"':
        '"len(must_have) > 0 and all(type(value) is str and value.strip() for value in must_have) and authorization_status == \'CONFIRMED\' and location_decision == \'ALLOWED\'"',
        '"len(job_ids) == 5 and len(set(job_ids)) == 5 and all_current"':
        '"len(snapshots) == 5 and len({snapshot.snapshot_id for snapshot in snapshots}) == 5 and all(snapshot.status == \'OPEN\' and 0.0 <= age_hours(snapshot.queried_at, now) <= 72.0 and snapshot.content_ref.verify(root) == \'ok\' for snapshot in snapshots)"',
        '"job_corpus_ok and assessments_ok and evidence_hashes_ok"':
        '"job_corpus_report.status == \'PASSED\' and assessment_report.status == \'PASSED\' and job_corpus_report.hashes_valid is True"',
        '"resume_versioned and all_bullets_traced and reviewer_confirmed"':
        '"resume_report.status == \'PASSED\' and claim_report.status == \'PASSED\' and reviewer_ref.verify(root) == \'ok\'"',
        '"single_job_ok and four_part_ok and claim_trace_ok and review_ok"':
        '"cover_report.status == \'PASSED\' and claim_report.status == \'PASSED\' and human_review_ref.verify(root) == \'ok\'"',
        '"terminology_issues == 0 and materials_relinted and evidence_frozen"':
        '"terminology_report.status == \'PASSED\' and materials_report.status == \'PASSED\' and frozen_manifest.verify(root) == \'ok\'"',
        '"talk_set_passed and followups_answered and human_reviewed"':
        '"talk_set_report.status == \'PASSED\' and followup_report.status == \'PASSED\' and human_review_ref.verify(root) == \'ok\'"',
        '"confirmed_at and executed_at and receipt_at and confirmed_at <= executed_at <= receipt_at"':
        '"application.status == \'APPLIED\' and type(application.human_confirmed_at) is str and type(application.submitted_at) is str and type(application.receipt_ref) is str and parse_utc(application.created_at) <= parse_utc(application.human_confirmed_at) <= parse_utc(application.submitted_at) and receipt_evidence.verify(private_root) == \'ok\'"',
        '"snapshot.is_open and age_hours <= 72 and snapshot.job_id == application.job_id"':
        '"snapshot.status == \'OPEN\' and type(age_hours) in {int,float} and 0.0 <= age_hours <= 72.0 and parse_utc(snapshot.queried_at).tzinfo is not None and snapshot.snapshot_id == application.snapshot_id"',
        '"human_confirmation and execution_event and private_receipt"':
        '"application.status == \'APPLIED\' and confirmation_ref.verify(private_root) == \'ok\' and execution_ref.verify(private_root) == \'ok\' and receipt_ref.verify(private_root) == \'ok\'"',
        '"len(w13_items) == 7 and len(gate_c_items) == 12 and exact_names"':
        '"len(w13_items) == 7 and len({item.name for item in w13_items}) == 7 and {item.name for item in w13_items} == fixed_w13_names and all(item.status == \'PASSED\' and LEVEL_ORDER[item.evidence_level] >= LEVEL_ORDER[w13_minimums[item.name]] and all(ref.verify(root) == \'ok\' for ref in item.evidence) for item in w13_items) and len(gate_c_items) == 12 and len({item.name for item in gate_c_items}) == 12 and {item.name for item in gate_c_items} == fixed_gate_c_names and all(item.status == \'PASSED\' and LEVEL_ORDER[item.evidence_level] >= LEVEL_ORDER[gate_c_minimums[item.name]] and all(ref.verify(root) == \'ok\' for ref in item.evidence) for item in gate_c_items)"',
        '"all(a.has_confirmation and a.has_receipt for a in applications) or honest_zero"':
        '"(len(applications) == 0 and report.real_applications == 0 and report.external_actions == 0) or (len(applications) > 0 and all(validate_application(application, snapshots, private_root) == \'PASSED\' for application in applications))"',
        '"set(w13_names) == fixed_w13_names and evidence_hashes_verify"':
        '"len(w13_items) == 7 and len({item.name for item in w13_items}) == 7 and {item.name for item in w13_items} == fixed_w13_names and all(item.status == \'PASSED\' and LEVEL_ORDER[item.evidence_level] >= LEVEL_ORDER[w13_minimums[item.name]] and all(ref.verify(root) == \'ok\' for ref in item.evidence) for item in w13_items)"',
        '"set(gate_c_names) == fixed_gate_c_names and mapping_complete"':
        '"len(gate_c_items) == 12 and len({item.name for item in gate_c_items}) == 12 and {item.name for item in gate_c_items} == fixed_gate_c_names and all(item.status == \'PASSED\' and LEVEL_ORDER[item.evidence_level] >= LEVEL_ORDER[gate_c_minimums[item.name]] and all(ref.verify(root) == \'ok\' for ref in item.evidence) for item in gate_c_items)"',
        '"w13_status != \'INVALID\' and critical_failures == 0 and all_partial_owned and not privacy_leak and not auto_apply and one_first_action and stopped_on_time"':
        '"w13_report.status != \'INVALID\' and len(critical_failures) == 0 and all(gap.owner and gap.due_at for gap in partial_gaps) and privacy_issue_count == 0 and external_action_count == 0 and len(first_actions) == 1 and stopped_at <= deadline"',
        '"set(kinds) == {\'90s\',\'3m\',\'10m\'} and len(set(artifact_ids)) == 3 and all_local_hashes"':
        '"len(talks) == 3 and {talk.kind for talk in talks} == {\'90s\',\'3m\',\'10m\'} and len({talk.artifact_id for talk in talks}) == 3 and all(ref.verify(root) == \'ok\' for talk in talks for ref in talk.evidence)"',
    }
    for old, new in replacements.items():
        text = one(text, old, new)
    W13.write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    fix_w11()
    fix_w13()
    print("fixed W11 and W13 cross-review gates/visuals")
