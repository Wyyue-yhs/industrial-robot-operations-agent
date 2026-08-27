from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import ast
import html
import re


OUT_ROOT = Path(
    "/mnt/c/Users/Administrator/.codex/visualizations/2026/08/10/"
    "019fea36-8d46-7153-a742-904d87b73cd1"
)


@dataclass(frozen=True)
class Day:
    n: int
    theme: str
    topics: tuple[str, ...]
    module: str
    test_fact: str
    evidence: str
    boundary: str


DAYS = (
    Day(1, "设备选择、采集方案与数据治理", (
        "冻结单一任务与系统安全边界", "Source Type 与 Evidence Level 正交建模",
        "设备候选、接口与预算边界", "标签政策、排除条件与人工复核",
        "采集计划、Session 与采样协议", "来源登记、许可和数据血缘",
        "隐私、安全与公开仓库边界", "采样偏差、类别覆盖与泄漏预防",
        "原始数据不可变、路径边界与版本身份", "TDD、双 Gate、风险登记与日终证据",
    ), "phase5_reference/contracts.py", "tests.test_contracts：10/10，exit 0", "M",
       "仅证明冻结数据合同可由 Fake/标准库测试执行；未证明设备已经购买、连接或完成真实采集。"),
    Day(2, "真实摄像头或等价原始数据采集", (
        "采集链路与不可信输入状态机", "安全 Session ID 与不可变采集目录",
        "UTC 时间、帧序号与未来时间拒绝", "RawSampleRecord 精确 11 字段与枚举",
        "真实字节 SHA、路径复核与 Sample ID", "RAII、资源释放与有限读取预算",
        "坏帧、空帧、断线与 Capture Attempt Ledger", "严格 JSONL、原子发布与拒绝覆盖",
        "ROS 2、rosbag2、MQTT 与证据等级", "标注模板、三会话交接与 D03 停止线",
    ), "phase5_reference/data_pipeline.py", "tests.test_data_pipeline：8/8，exit 0", "M",
       "只验证临时文件/Fake 数据上的 manifest 合同；没有真实摄像头或等价 raw 会话，设备事实保持 P。"),
    Day(3, "清洗、标注、划分与 Dataset Card", (
        "冻结 RawSampleRecord 与不可变原始层", "严格路径、UTC 与真实字节 SHA-256",
        "Annotation CSV、标签质量状态机与 quarantine", "按采集会话确定性划分并封存 test",
        "同会话、同 SHA 与 dHash 三层泄漏防线", "类别覆盖、分布、偏差与 test 封存",
        "稳定数据集指纹与版本身份", "原子发布 clean、quarantine、manifest 与 Dataset Card",
        "完整 Dataset Card、来源许可与已知偏差", "5A Gate、失败实验与向 D04 的只读交接",
    ), "phase5_reference/data_lifecycle.py + data_pipeline.py", "对应测试 22/22，exit 0", "M",
       "只证明参考 bundle 的严格解析、隔离、分组划分和指纹合同；没有学习者真实数据集或人工标注 raw。"),
    Day(4, "轻量模型基线训练", (
        "冻结二分类任务与模型安全边界", "冻结 ImagePreprocessSpec 与版本派生",
        "唯一图像预处理实现、形状和值域", "只读数据身份与 test 零接触",
        "轻量 CNN、shape 演算与 CrossEntropy", "TrainConfig 严格类型、范围与停止条件",
        "随机种子、确定性设置与可复现性边界", "训练循环、validation 选优与过拟合诊断",
        "Checkpoint 身份链、失败原子性与资源证据", "ModelManifest 交界、阈值锁定与 ONNX 证据边界",
    ), "phase5_reference/preprocessing.py + optional_runtime/train_image_classifier.py", "预处理合同 3/3，exit 0；torch 未安装", "M+P",
       "预处理合同为 M；真实 PyTorch 训练、指标、checkpoint、GPU/CPU 资源曲线均未运行，保持 P。"),
    Day(5, "验证、测试与失败实验", (
        "评测边界与测试集封存", "异常类混淆矩阵", "Precision、Recall、F1 与数值健壮性",
        "UNCERTAIN、abstained 与 coverage", "ScoredObservation 严格合同",
        "只用 validation 选择阈值", "ThresholdPolicy 十二字段", "锁定后的 TestEvaluationReport",
        "错误分析与失败实验资产", "证据、Phase 4 安全与日终门",
    ), "phase5_reference/metrics.py + model_evaluation.py", "对应测试 10/10，exit 0", "M",
       "只证明合成预测行上的指标与单向评测合同；不是学习者模型的真实泛化结果，也没有权威 test raw。"),
    Day(6, "边缘数据链路、离线与资源记录", (
        "边缘数据链路与 IT / Edge / OT 边界", "Durable Outbox 与四态状态机",
        "event_id、canonical payload 与幂等冲突", "租约、崩溃恢复与旧 Worker 风险",
        "Ack、Nack、重试延迟与 Dead Letter", "断网、重连和 UNKNOWN 终态",
        "Backpressure、容量与资源报告", "Phase 4 请求、HTTP 回执与审计后置",
        "边缘容器硬化、Health 与 Python 版本漂移", "R3 证据门、真实链路与 Fallback 边界",
    ), "phase5_reference/edge_queue.py + deploy/edge/", "tests.test_edge_queue：7/7，exit 0", "M+P",
       "SQLite/Fake 队列合同为 M；真实断网、真实容器、相机→Agent、Edge 硬件和资源遥测均无 raw，保持 P。"),
    Day(7, "周复盘与休息", (
        "把周日定义成只读审计状态", "区分数据来源、设备事实与证据等级",
        "审计 RawSampleRecord 与原始字节追溯", "审计标注、隔离、划分和三层泄漏",
        "审计统一预处理、训练身份和 test 封存", "审计指标、拒识、阈值策略和失败实验",
        "审计离线队列、回执、容器和资源证据", "审计 Phase 4 安全不变量与 Gate A/B",
        "按安全影响分类失败并冻结一个补救", "形成英文周报并冻结 W12 唯一入口",
    ), "W11 全周主题、迁移教程、英语卡与 Phase5 参考工程", "W11 对应测试汇总 52/52，exit 0", "M+S+P",
       "指导者对参考实现的回归不能冒充学习者复盘；真实设备、数据、训练、边缘运行、英语口述与休息均待本人 raw。"),
)


# 每项给出一个与主题直接对应、可独立审查的 fail-closed 判断。
SPECS = {
1: (
('freeze_task','plan.task in {"normal","anomaly"}','task_not_binary','plan.task'),
('classify_evidence','source != "REAL" or level != "R"','evidence_upgrade','level'),
('check_device','device.cost <= budget and device.read_only','device_out_of_boundary','device.id'),
('accept_label','label in {"normal","anomaly"} and reviewed','label_not_reviewed','label'),
('check_session','plan.sessions >= 3 and plan.interval_s > 0','sampling_plan_invalid','plan.sessions'),
('check_lineage','source.license and source.origin','lineage_incomplete','source.origin'),
('public_safe','not asset.contains_face and not asset.contains_secret','privacy_boundary','asset.path'),
('coverage_gate','min(class_counts.values()) > 0 and not leaked','coverage_or_leakage','class_counts'),
('raw_identity','path.is_relative_to(raw_root) and sha256','raw_identity_invalid','sha256'),
('day_gate','technical_report.status == "PASSED" and evidence_report.status == "PASSED" and risk_report.open_blockers == 0 and evidence_report.hashes_valid is True','day_gate_blocked','"PASS"'),
),
2: (
('capture_transition','state == "READY" and frame_bytes','capture_not_ready','"CAPTURED"'),
('safe_session','SESSION_RE.fullmatch(session_id) is not None','unsafe_session_id','session_id'),
('check_clock','captured_at.tzinfo and captured_at <= now','timestamp_invalid','captured_at'),
('raw_contract','len(record.to_dict()) == 11 and record.source_type','raw_shape_invalid','record'),
('bind_sample','file_sha == sha256_bytes(frame_bytes)','byte_hash_mismatch','sample_id'),
('read_budget','0 < bytes_read <= max_bytes','read_budget_exceeded','bytes_read'),
('record_attempt','status in {"CAPTURED","EMPTY","BROKEN","TIMEOUT"}','attempt_status_invalid','status'),
('publish_jsonl','target.suffix == ".jsonl" and not target.exists()','manifest_overwrite','target'),
('transport_claim','transport in {"FILE","ROSBAG2","MQTT"} and raw_ref','transport_unproven','transport'),
('handoff_d03','sessions >= 3 and template_exists and raw_frozen','handoff_blocked','"READY_D03"'),
),
3: (
('freeze_raw','record.layer == "raw" and record.immutable','raw_was_mutated','record.sample_id'),
('verify_raw','path.is_relative_to(raw_root) and file_sha == record.sha256','raw_integrity_failed','file_sha'),
('accept_annotation','quality in {"GOOD","QUARANTINE"} and label in labels','annotation_invalid','quality'),
('split_session','len(session_ids) >= 3 and test_frozen','split_contract_failed','split_name'),
('leakage_gate','not same_session and not same_sha and not near_duplicate','cross_split_leakage','True'),
('class_gate','all(counts[s][c] > 0 for s in splits for c in labels)','class_missing','counts'),
('dataset_identity','fingerprint == canonical_hash(manifest)','dataset_drift','fingerprint'),
('publish_bundle','len(temp_files) == len(required_names) and len({p.name for p in temp_files}) == len(required_names) and {p.name for p in temp_files} == required_names and all(p.exists() and p.parent == staging_dir for p in temp_files) and observed_hashes == expected_hashes and not output.exists() and publish_report.success_status == \"PASSED\" and publish_report.failure_status == \"ROLLED_BACK\" and publish_raw_ref.verify(root) == \"ok\" and failure_raw_ref.verify(root) == \"ok\"','bundle_not_atomic','output'),
('card_complete','license_text and limitations and class_distribution','dataset_card_incomplete','card'),
('gate_5a','len(items) == 5 and len({item.name for item in items}) == 5 and {item.name for item in items} == required_names and all(item.status == \"PASSED\" and item.evidence_level == required_levels[item.name] and len(item.evidence) > 0 and all(ref.verify(root) == \"ok\" for ref in item.evidence) for item in items)','five_a_blocked','"PASS"'),
),
4: (
('freeze_binary','labels == ("normal","anomaly") and no_robot_dispatch','unsafe_model_scope','labels'),
('preprocess_version','spec.version == derive_version(spec.operations)','preprocess_drift','spec.version'),
('check_tensor','tensor.shape == (3,64,64) and 0.0 <= tensor.min() <= tensor.max() <= 1.0','tensor_contract','tensor.shape'),
('protect_test','split in {"train","validation"} and dataset_hash == frozen_hash','test_was_touched','split'),
('check_logits','logits.shape[-1] == 2 and loss_name == "CrossEntropyLoss"','model_shape_invalid','logits'),
('train_config','type(epochs) is int and 1 <= epochs <= 100 and lr > 0','train_config_invalid','epochs'),
('seed_contract','seed >= 0 and deterministic_requested','seed_contract_invalid','seed'),
('select_checkpoint','val_loss < best_loss and epoch <= max_epochs','checkpoint_not_better','val_loss'),
('publish_checkpoint','dataset_hash and preprocess_version and not target.exists()','checkpoint_identity','target'),
('model_manifest','input_shape == (1,3,64,64) and threshold_source == "validation"','manifest_boundary','model_version'),
),
5: (
('seal_test','policy_locked and split == "test" and not selectable','test_boundary','split'),
('confusion','all(type(v) is int and v >= 0 for v in (tp,fp,tn,fn))','confusion_invalid','(tp,fp,tn,fn)'),
('safe_divide','denominator > 0 and numerator >= 0','metric_undefined','numerator / denominator'),
('coverage','total > 0 and 0 <= abstained <= total','coverage_invalid','1 - abstained / total'),
('score_contract','0.0 <= row.score <= 1.0 and row.split in {"validation","test"}','score_invalid','row'),
('select_threshold','all(r.split == "validation" for r in rows)','test_selected_threshold','best_threshold'),
('lock_policy','len(policy.to_dict()) == 12 and policy.locked','policy_not_locked','policy'),
('test_report','report.policy_hash == policy_hash and report.dataset_hash == test_hash','report_identity','report'),
('failure_asset','sample_id and failure_kind and red_test and remediation','failure_not_actionable','sample_id'),
('evaluation_gate','policy_locked and report_read_only and not robot_dispatch','evaluation_gate_blocked','"PASS"'),
),
6: (
('edge_boundary','direction == "edge_to_it" and not ot_write','forbidden_ot_path','direction'),
('outbox_transition','state in {"PENDING","LEASED","ACKED","DEAD"}','outbox_state_invalid','state'),
('event_identity','stored_payload == canonical_json(payload)','idempotency_conflict','event_id'),
('lease_owner','lease.owner == worker_id and lease.until > now','stale_worker','lease.owner'),
('ack_event','state == "LEASED" and attempts <= max_attempts','ack_without_lease','"ACKED"'),
('reconnect_policy','remote_state in {"ACKED","ABSENT","UNKNOWN"}','remote_state_invalid','remote_state'),
('capacity_gate','queue_depth <= max_depth and disk_free_mb >= reserve_mb','backpressure_required','queue_depth'),
('receipt_gate','receipt.event_id == event_id and receipt.payload_hash == payload_hash','receipt_mismatch','receipt'),
('health_gate','type(non_root) is bool and non_root is True and type(read_only_fs) is bool and read_only_fs is True and python_version == pinned_version and health_raw.exit_code == 0 and health_raw.status == "healthy"','container_not_hardened','"HEALTHY"'),
('r3_gate','len(items) == 5 and len({item.name for item in items}) == 5 and {item.name for item in items} == required_names and all(item.status == \"PASSED\" and item.evidence_level == required_levels[item.name] and len(item.evidence) > 0 and all(ref.verify(root) == \"ok\" for ref in item.evidence) for item in items)','r3_incomplete','"PASS"'),
),
7: (
('sunday_read_only','elapsed_min < 90 and action in {"READ","RECORD_GAP"}','sunday_scope','action'),
('evidence_type','claim.required_level == evidence.level and evidence.subject','evidence_mismatch','evidence.level'),
('audit_raw','file_sha == record.sha256 and path.is_relative_to(raw_root)','raw_audit_failed','record.sample_id'),
('audit_dataset','quarantine_kept and group_split_ok and leakage_reds == 0','dataset_audit_failed','dataset_hash'),
('audit_training','preprocess_hash and checkpoint_dataset_hash == dataset_hash and test_untouched','training_identity','checkpoint_hash'),
('audit_evaluation','policy_locked and failure_assets and test_once','evaluation_audit_failed','report_hash'),
('audit_edge','queue_report.status == "PASSED" and receipt_ref.verify(root) == "ok" and container_ref.verify(root) == "ok" and resource_ref.verify(root) == "ok"','edge_evidence_incomplete','"PASS"'),
('gate_ab','gate_a_report.status == "PASSED" and gate_b_report.status == "PASSED" and dispatch_count == 0 and gate_a_report.hashes_valid is True and gate_b_report.hashes_valid is True','weekly_gate_blocked','"PASS"'),
('freeze_remedy','len(p0_items) == 1 and p0_items[0].red_test','remedy_not_minimal','p0_items[0]'),
('w12_entry','weekly_report_ref.verify(root) == "ok" and stopped_at is not None and stopped_at <= deadline and gate_report.status == "PASSED" and gate_report.hashes_valid is True','w12_entry_blocked','"READY_W12"'),
),
}


RISK_HINTS = {
    "数据": "数据身份、来源或划分一旦漂移，后续漂亮指标也失去可解释性",
    "Session": "会话边界不稳定会把相邻帧泄漏到不同 split",
    "SHA": "若哈希不绑定真实字节，manifest 只能证明文本自洽",
    "标签": "未经复核的标签会把人工不确定性伪装成真值",
    "test": "测试集参与选择会把泛化评测变成调参反馈",
    "阈值": "用 test 选择阈值会泄漏最终答案",
    "队列": "重试、租约和回执不绑定身份会造成重复副作用",
    "证据": "不同主体或环境的证据不能相互升级",
    "边缘": "网络恢复不等于远端状态已知，自动重发可能重复动作",
    "默认": "失败必须保持可观察并 fail closed，不能用默认成功吞掉缺口",
}


def risk_for(topic: str) -> str:
    for key, value in RISK_HINTS.items():
        if key != "默认" and key.lower() in topic.lower():
            return value
    return RISK_HINTS["默认"]


def esc(value: str) -> str:
    return html.escape(value, quote=False)


def _svg_label(value: str, limit: int = 14) -> tuple[str, str]:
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



# 语义布局覆盖：按单元关系选择布局；只有真实时序/状态迁移使用箭头。
def _layout(topic: str) -> str:
    if any(word in topic for word in (
        "状态机", "Outbox", "终态", "UNKNOWN", "状态、人工确认",
        "DRAFT、APPROVED、BLOCKED", "OPEN 与 72", "READY",
    )):
        return "state"
    if any(word in topic for word in (
        "采集链路", "训练循环", "原子发布", "投递", "逐句追溯", "回执",
        "阅读路径", "四层写法", "四段价值链", "problem 到工程 decision",
        "九段因果", "复测", "历史保留", "逐 Claim", "第一动作",
    )):
        return "flow"
    if any(word in topic for word in (
        "Gate", "门", "审计", "TDD", "证据审计", "hard gates",
        "PARTIAL / INVALID", "失败实验", "阻断",
    )):
        return "gate"
    if any(word in topic for word in (
        "映射", "血缘", "关联", "链接", "版本一致", "证据链", "EvidenceReference",
        "集合一致", "Job ID", "Claim →", "bullet →", "产品事实与个人证据",
        "组织类型", "来源许可", "身份链",
    )):
        return "mapping"
    return "compare"


def _flow_labels(topic: str, layout: str) -> list[str]:
    if layout == "state":
        if "Application" in topic or "投递" in topic or "人工确认" in topic:
            return ["DRAFT", "人工确认", "执行提交", "私有回执"]
        if "DRAFT" in topic or "APPROVED" in topic or "BLOCKED" in topic:
            return ["DRAFT", "人工复核", "APPROVED/BLOCKED", "Effective"]
        if "OPEN" in topic or "岗位状态" in topic:
            return ["OPEN", "当前性检查", "CLOSED/STALE", "投递阻断"]
        if "Outbox" in topic or "队列" in topic:
            return ["PENDING", "LEASED", "ACK/DEAD", "审计"]
        if "采集" in topic:
            return ["READY", "CAPTURED", "FAIL", "Ledger"]
        return ["输入", "VALID", "UNKNOWN", "唯一终态"]
    if "Cover" in topic or "problem" in topic or "四段" in topic:
        return ["JD Problem", "Decision", "Evidence", "Boundary"]
    if "逐句" in topic or "Claim" in topic or "证据链" in topic:
        return ["对外句子", "Claim ID", "Evidence Ref", "哈希复核"]
    if "阅读路径" in topic:
        return ["Summary", "Skills", "Experience", "Projects"]
    if "四层写法" in topic:
        return ["Context", "Decision", "Evidence", "Boundary"]
    if "发布" in topic:
        return ["临时目录", "校验哈希", "原子替换", "拒绝覆盖"]
    if "训练" in topic:
        return ["Train", "Validation", "Checkpoint", "Test封存"]
    if "Talk" in topic or "讲解" in topic or "九段" in topic or "复测" in topic:
        return ["脚本", "本人录音", "评分", "复测"]
    if "采集" in topic:
        return ["计划", "读取", "字节哈希", "Manifest"]
    if "投递" in topic:
        return ["Review包", "本人确认", "提交", "私有回执"]
    if "审计" in topic:
        return ["逐项读取", "复核状态", "验证哈希", "冻结结论"]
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

def _explicit_inputs(condition: str) -> tuple[str, ...]:
    tree = ast.parse(condition, mode="eval")
    bound: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.comprehension, ast.Lambda)):
            targets = [node.target] if isinstance(node, ast.comprehension) else list(node.args.args)
            for target in targets:
                for child in ast.walk(target):
                    if isinstance(child, ast.Name):
                        bound.add(child.id)
    builtins = {"all", "any", "bool", "dict", "float", "int", "len", "list", "max", "min", "set", "str", "sum", "tuple", "type"}
    loaded = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load)}
    return tuple(sorted(loaded - bound - builtins - {"record"}))


def code_rows(day: Day, idx: int):
    fn, condition, error, _result = SPECS[day.n][idx-1]
    inputs = _explicit_inputs(condition)
    signature = "record" if not inputs else "record, *, " + ", ".join(inputs)
    return (
        (f"def {fn}({signature}):", "把 record 与规则依赖全部列成显式入参；片段可独立编译，调用者不能依赖隐藏全局量。", "漏列依赖会在生产路径才触发 NameError，也无法构造确定性测试。"),
        (f"    if not ({condition}):", "只读取签名中声明的输入并执行本单元强制条件，失败时默认关闭。", "删掉、反转或改序会让非法、泄漏或越级证据进入后续阶段。"),
        (f"        raise ValueError(\"{error}\")", "失败成为明确事件，测试可以断言错误类型与发生位置。", "若返回默认成功，失败会被伪装成合法样本、材料或 Gate 状态。"),
        ("    return record", "只有全部条件通过才返回原记录；record 参数被真实使用，函数本身不制造副作用。", "若先写文件、投递或发布再校验，会留下半提交且无法回滚。"),
    )
def unit(day: Day, idx: int, topic: str) -> str:
    risk = risk_for(topic)
    fn, condition, error, _result = SPECS[day.n][idx-1]
    rows = code_rows(day, idx)
    code = "\n".join(r[0] for r in rows)
    table = ["| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |", "|---|---|---|---|"]
    for n,(line,why,wrong) in enumerate(rows,1):
        table.append(f"| {n} | `{line.replace('|', r'\|')}` | {why} | {wrong} |")
    java = [
        "| 概念 | Python | Java |",
        "|---|---|---|",
        f"| {topic} 的不可变输入 | frozen dataclass / tuple | record / final fields |",
        "| 强制校验 | 显式函数 + ValueError | compact constructor / validator + exception |",
        "| 失败观测 | unittest assertRaises | JUnit assertThrows |",
        "| 不等价边界 | 类型注解不会自动做运行时校验 | 泛型擦除和反序列化同样需要显式校验 |",
    ]
    return "\n".join([
        f"# 知识单元 {idx}：{topic}——把规则写成能失败、能复核的合同", "",
        f"## {idx}.0 运行验证（本机实测输出）", "",
        f"**实际发生了什么：** 指导者在 Ubuntu 24.04 WSL、Python 3.12.3 的共享参考副本中运行 W11 对应回归；本日证据为 `{day.test_fact}`，本单元引用 `{day.module}`。", "",
        f"**证明了什么：** `{day.module}` 中已经被测试覆盖的 fail-closed 模式可在 Fake、临时文件或标准库环境执行；它为“{topic}”提供可审查的教学锚点。`{day.test_fact}` 是本日模块证据，不单独证明本单元全部现实子结论。", "",
        f"**没有证明什么：** {day.boundary}", "",
        f"## {idx}.1 开篇点题", "",
        f"**本单元教什么：** 把“{topic}”从口头约定改成可验证、失败时不继续副作用的工程合同。", "",
        f"**递进：** 简单案例先认出合法最小输入；中等案例加入身份、边界或协作者；困难案例故意触发“{risk}”并要求保持原状态。", "",
        f"**一句总结：** {topic}不是文件或字段清单，而是后续结论能够被相信的入口门。", "",
        svg(day,idx,topic), "",
        f"> 这张图想钉住：先核输入事实，再执行合同；失败必须可见，`{day.evidence}` 不能升级成没有 raw 的真实世界结论。", "",
        f"## {idx}.2 逐行拆解", "",
        "#### 本单元代码锚点", "",
        f"下面是教学核心片段，语义锚定 `{day.module}`；它强调本单元的 fail-closed 边界，不冒充完整生产文件。", "",
        "```python", code, "```", "",
        "#### 逐行代码讲解", "", *table, "",
        "### 简单案例", "",
        f"为 `{fn}` 的显式入参准备最小值，使条件 `{condition}` 为 True；断言返回的仍是同一个 record，并保存输入与输出。", "",
        f"> **这一段想教会我什么**： 我能先建立“{topic}”的最小合法骨架，而不是先追求复杂工具。", "",
        "### 中等案例", "",
        f"保持 record 不变，只更改条件 `{condition}` 涉及的一个具名入参，使它刚好跨过边界；预期错误码为 `{error}`，且校验前不写文件、不发送、不发布。", "",
        f"> **这一段想教会我什么**： 我能解释规则为什么放在边界层，以及顺序交换为什么会留下副作用。", "",
        "### 困难案例", "",
        f"让 `{condition}` 明确为 False，断言 `ValueError('{error}')`；随后比较 record、输出目录、队列和状态快照均未变化。它直接覆盖风险：“{risk}”。", "",
        f"> **这一段想教会我什么**： 我能用失败语义证明安全边界，而不是用成功样例数量制造信心。", "",
        f"## {idx}.3 知识点总结", "",
        f"- {topic}必须先冻结身份、边界与失败语义，再允许副作用。",
        f"- 最高风险是：{risk}。",
        "- 回归通过只说明参考合同在记录环境可运行；真实设备与真实数据需要另一类 raw。",
        "- 任何默认成功、隐式类型转换或先写后验都可能把失败隐藏起来。",
        "- 最有价值的测试是能在规则被删掉时可靠变红，并在恢复后由 diff 证明边界复原。", "",
        f"## {idx}.4 Java 对照表", "", *java, "",
        f"## {idx}.5 动手实验", "",
        (f"- **正常/边界实验：** 只读定位 `{condition}` 对应的既有测试、命令、exit code 与 raw 哈希；不编辑、不复跑、不生成报告。把缺失项记为 P/N，并写 owner/date/next_action。" if day.n == 7 else f"- **正常/边界实验：** 在自己的独立实现中构造满足 `{condition}` 的合法输入和一个边界输入，运行定向测试；记录环境、命令、exit code、failure/error/skip、raw 哈希与结论。"),
        (f"- **破坏实验：** 只做纸面故障推演：若删除 `{condition}`，预计错误 `{error}` 不再出现；记录应变红的测试和不可允许的副作用。今天不改代码、不运行命令，未来动作最多一项。" if day.n == 7 else f"- **破坏实验：** 临时删除第 2 行条件 `{condition}` 或反转 `not`，预计困难案例以 `{error}` 变红且不产生副作用；恢复后用 `git diff` 确认，再复跑。"),
    ])


def header(day: Day) -> str:
    return f"""# W11_D{day.n:02d} 导师逐单元指导版（Java 工程背景 × 大白话 × 实测对账）

> **配套文档**：W11_D{day.n:02d} 主题文档、C++/Java/Python 三向迁移版详细教程、YouTube 双轨英语任务卡、W11 终审报告、Phase5 阶段集成参考工程、W09_D07 导师版对照  
> **指导方式**：证据先行；风险倒推；简单→中等→困难；逐行解释；故障教学；Java 迁移；真实设备结论不越级  
> **学员画像**：熟悉 Java 工程，需要把数据、模型和 Edge 链路变成可追溯、可拒绝、可复现的证据  
> **硬性规则**：参考回归不能冒充学员成绩；Fake/临时文件记 M；静态检查记 S；真实摄像头、真实数据、训练、ROS/Edge 与资源 raw 缺失时保持 P/N  
> **今日主题**：{day.theme}

## 0. 本机实测情况说明（诚实声明，先看这里）

### 0.1 证据主体与环境

```text
主体：指导者对共享 Phase5 参考实现副本的环境对账
环境：Ubuntu 24.04 WSL / Python 3.12.3
日期：2026-08-11（Asia/Shanghai）
参考目录：w10_w16_inputs/Phase5_参考代码_阶段集成
```

该证据不属于学习者独立实现。它只证明参考副本在记录环境中的行为，不证明课程实际日期当天已经获得相机、数据、训练或 Edge 硬件结果。

### 0.2 fresh 命令与结果

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v tests.test_contracts tests.test_data_pipeline tests.test_data_lifecycle tests.test_preprocessing tests.test_metrics tests.test_model_evaluation tests.test_model_evaluation_cli tests.test_edge_queue
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_static.py
PYTHONPYCACHEPREFIX=/tmp/w11_compileall python3 -m compileall -q phase5_reference optional_runtime tests
PYTHONDONTWRITEBYTECODE=1 python3 demo.py
```

- W11 定向回归：52/52，failure/error/skip=0，exit 0，记 M。
- 本日定向事实：`{day.test_fact}`。
- 静态检查：python_files=74、inspection_fields=10、approval_fields=9、static_errors=0，compileall exit 0，记 S。
- 离线 Demo：`evidence_boundary=E1 FakeSession only`、`dispatched_robot_command=false`，记 M；不是相机、ONNX、ROS 2 或 Edge 硬件实跑。
- 指导者在原始完整课程根 fresh 运行 Phase5 全套：135/135，failure/error/skip=0，exit 0，记 M。
- 本子任务在隔离共享副本复跑时为 134 项通过、1 项路径环境错误：`test_payload_matches_actual_phase4_parser` 找不到隔离目录外的 `Phase4_*` 同级目录。这是 staging 路径限制，既不推翻原始根 135/135，也不得伪装成隔离副本全绿。
- 依赖探测：cv2/Pillow 可导入；torch/onnxruntime 不可导入。工具存在不等于真实采集或训练完成。

### 0.3 本日证据边界

| 项目 | 结果 | 等级 | 能否升级 |
|---|---|---|---|
| W11 定向参考测试 | 52/52 | M | 不能升级为真实设备/数据 |
| 本日模块 | {day.test_fact} | {day.evidence} | 只支持参考合同 |
| 静态检查 | 74 files，errors=0 | S | 不等于动态或硬件验证 |
| FakeSession Demo | 未派发机器人命令 | M/E1 | 不等于真实模型链 |
| 真实相机/等价 raw | 无学习者 raw | P | 不得写已采集 |
| 真实训练/ONNX | torch 与 onnxruntime 未安装 | P | 不得写已训练/导出 |
| 真实 ROS/Edge/资源 | 无目标 raw | P | 不得写已部署 |
| 英语口述与时间盒 | 无学习者 raw | N/P | 不得冒充完成 |

> 当前诚实结论：参考 W11 合同具备 M/S 证据；{day.boundary}
"""


def quick(day: Day) -> str:
    command_heading = '历史证据命令（D07仅核对既存raw，今天不运行）' if day.n == 7 else '关键命令'
    return f"""# 速查卡：W11-D{day.n:02d} {day.theme}

## 1. 最诚实证据状态

`W11 定向 52/52 M`；`static_errors=0 S`；本日 `{day.test_fact}`；真实相机/数据/训练/ROS/Edge/资源证据仍为 P，学习者独立实施为 N。

## 2. 五条工程铁律

1. raw 先保存，任何移动、清洗、标注、训练或发布都在它之后。
2. 数据来源与证据等级正交；REAL/SYNTHETIC 不自动等于 R/M。
3. test 只在策略锁定后评一次，不能参与阈值或 checkpoint 选择。
4. 失败必须拒绝、隔离或进入 DEAD/UNKNOWN，不能默认成功。
5. 模型观察只记录 InspectionResult，不直接派发机器人、PLC 或任意 Pose。

## 3. 常见错误

- 把 52/52 参考回归写成学习者已经完成。
- 有 cv2 就声称相机采集成功；有 Docker 就声称 Edge 部署成功。
- 用同一 session 或重复字节横跨 train/validation/test。
- 用 test 指标挑阈值，再把它称为最终泛化指标。
- 网络恢复后把 UNKNOWN 当 ABSENT，自动重复发送。

## 4. {command_heading}

```bash
python3 -m unittest -v
python3 scripts/validate_static.py
python3 -m compileall -q phase5_reference optional_runtime tests
git diff --check
```

## 5. 导师最后追问

1. 今天哪条结论是 M，哪条仍是 P？
2. 哪个失败测试能证明最危险边界没有被删掉？
3. 如果顺序交换，最早出现的不可逆副作用是什么？
4. Java 的 record 能保证什么，又不能替你保证什么？
5. 哪份 raw 能把当前 P 升级为真实设备或真实训练证据？

## 6. 尚未证明

{day.boundary} 学习者需要亲自执行、保存原始输出、exit code、版本、哈希、资源和限制，才能改变证据等级。
"""


def render(day: Day) -> str:
    parts = [header(day)]
    for idx, topic in enumerate(day.topics, 1):
        parts += ["\n---\n", unit(day, idx, topic)]
    parts += ["\n---\n", quick(day)]
    return "\n".join(parts).rstrip()+"\n"


def main() -> None:
    for day in DAYS:
        content = render(day)
        out = OUT_ROOT / f"W11_D{day.n:02d}_agent_draft.md"
        out.write_text(content, encoding="utf-8", newline="\n")
        print(f"{out.name} bytes={out.stat().st_size} lines={len(content.splitlines())} sha256={sha256(content.encode()).hexdigest()}")


if __name__ == "__main__":
    main()
