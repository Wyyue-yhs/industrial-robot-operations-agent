from pathlib import Path
from dataclasses import dataclass
from hashlib import sha256
from html import escape
import re

ROOT=Path("/mnt/c/Users/Administrator/.codex/visualizations/2026/08/10/019fea36-8d46-7153-a742-904d87b73cd1")
W12=ROOT/"w10_w16_inputs"/"W12_可靠性、安全与评测"
BT=chr(96)
TITLES={1:"ONNX导出、推理与模型版本",2:"Timeout、Retry Budget、Circuit Breaker与Health",3:"设备、ROS、相机和模型故障注入",4:"RBAC、HITL、审计与停止安全",5:"固定评测集与VLM P1决策",6:"Phase 5集成、R3证据与Gate B",7:"可靠性、安全与评测只读周审计"}
FILES={d:f"W12_D{d:02d}_C++_Java_Python三向迁移版详细教程.md" for d in range(1,8)}
BOUND={
1:"真实ONNX导出、ONNX Runtime provider、PyTorch/ONNX parity、ROS 2图像回放、相机与边缘设备无raw，均为P。",
2:"Fake clock只证明M合同；真实HTTP/ROS/MQTT超时能否终止远端副作用、跨进程断路器和生产Health仍为P。",
3:"Fake故障和临时文件只算M/E1；真实相机拔插、ROS Action、MQTT及设备恢复证据为P。",
4:"标准库审批/HITL/锁存/哈希链不是功能安全认证；物理E-stop、安全PLC和防篡改存储为P。",
5:"固定24例是教材协议而非本轮真实图片；无真实VLM raw，Gate B pending 0/12，P1=NO_GO。",
6:"R3与Gate B只有fixture合同；真实相机、ROS、ONNX、边缘、英语Demo不足，Phase5=partial/P。",
7:"无学习者60～90分钟计时、英语口述、周审记录和停止raw；复盘与休息为P/N。"}
TEST={1:"test_inference.py、test_preprocessing.py、test_ros_contracts.py",2:"test_reliability.py",3:"test_faults_and_integration.py、test_fault_evidence.py",4:"test_safety.py、test_operational_safety.py",5:"test_model_evaluation.py、test_vlm_policy.py",6:"test_phase4_bridge.py、test_r3_pipeline.py、test_r3_evidence.py、test_gate_b.py",7:"W12全量回归"}
UNIT_TEST={
 (1,6):"tests/test_inference.py::test_non_finite_input_is_rejected / test_input_length_must_match_manifest_shape",
 (1,9):"tests/test_ros_contracts.py::test_command_topic_is_rejected_for_input_and_output",
 (2,2):"tests/test_reliability.py::test_non_idempotent_retry_budget_is_rejected",
 (2,5):"tests/test_reliability.py::test_circuit_opens_at_threshold / test_half_open_allows_only_one_probe",
 (2,7):"tests/test_reliability.py::test_cancel_prevents_next_attempt",
 (2,8):"tests/test_reliability.py::test_health_gate_rejects_stale_unknown_and_missing",
 (3,10):"tests/test_faults_and_integration.py::test_gate_needs_every_real_evidence_item",
 (4,5):"tests/test_operational_safety.py::test_requester_and_wrong_role_cannot_decide",
 (4,7):"tests/test_operational_safety.py::test_stop_latch_is_idempotent_and_never_auto_clears",
 (4,9):"tests/test_operational_safety.py::test_hash_chain_detects_tampering",
 (5,2):"tests/test_model_evaluation.py::test_test_identity_must_match_policy",
 (5,9):"tests/test_vlm_policy.py::test_all_p0_requirements_allow_non_authoritative_p1 / test_robot_or_shell_tool_forces_no_go",
 (6,3):"tests/test_phase4_bridge.py::test_sink_is_idempotent_but_rejects_conflicting_reuse",
 (6,4):"tests/test_r3_evidence.py::test_missing_or_duplicate_components_are_invalid",
 (6,7):"tests/test_gate_b.py::test_missing_or_duplicate_items_are_invalid / test_tampered_evidence_makes_gate_invalid",
 (7,8):"tests/test_gate_b.py::test_all_items_with_real_files_and_hashes_pass（仅证明参考 evaluator；周日锚点为只读复核）",
}
CARD={1:("身份","结构","运行","回滚"),2:("预算","状态","终态","证据"),3:("注入","检测","终态","审计"),4:("身份","权限","停止","审计"),5:("样本","协议","仲裁","门禁"),6:("输入","Trace","Gate","范围"),7:("只读","缺口","一步","停止")}
SLOGAN_OVERRIDE={(2,10):"本地可靠性评估器只生成Gate B的reliability_controls输入，不裁决完整Gate B",(4,10):"本地安全评估器只生成Gate B的rbac_hitl_stop输入，不裁决完整Gate B",(5,9):"VLM P1必须逐项核验七类P0与具名运行证据，任何缺口都返回NO_GO",(6,7):"Gate B必须精确核验十二项、最低等级、真实路径哈希与报告一致性",(7,8):"周日只读Gate B复核仍须逐项验十二项、路径哈希、等级和报告一致性"}
SCOPE_NOTE={(2,10):"> **门禁范围**：本函数是local reliability evaluator，只能作为Gate B十二项中的`reliability_controls`候选输入；不能返回或宣称完整Gate B通过。",(4,10):"> **门禁范围**：本函数是local safety evaluator，只能作为`rbac_hitl_stop`候选输入；software mission stop不等于physical E-stop，更不等于完整Gate B。",(5,9):"> **P1范围**：七项P0逐项核验并保留具名原因；真实runtime、prompt injection和冲突仲裁必须各有主体、命令、exit code和raw SHA。",(6,7):"> **完整Gate B**：只有十二项exact、名称唯一、最低证据等级、EvidenceReference真实文件复算SHA和report/items一致时才允许PASSED。",(7,8):"> **只读复核**：不相信旧status；重新逐项核名称、等级、路径/hash与report一致，但不修改证据。"}
CASE_OVERRIDE={(2,10):("用一条完整AttemptEvidence、具名HealthGateResult和Breaker快照生成LOCAL_RELIABILITY_ITEM；只断言该局部项。","把stale health和OPEN breaker分别注入，确认reasons保留health_gate_blocked与breaker_not_closed，依赖调用为0。","伪造空attempt或缺字段快照，局部评估只能PARTIAL；禁止把它写成完整Gate B PASSED。"),(4,10):("用回归、静态、physical E-stop与deployment四份具名证据生成LOCAL_SAFETY_ITEM。","传入SOFTWARE_MISSION_STOP充当physical证据，必须返回software_stop_is_not_physical_estop。","篡改physical raw SHA或降低到E1，局部评估保持PARTIAL；完整Gate B仍需其余十一项。"),(5,9):("构造exact七字段assessment，每份runtime/prompt/conflict证据含主体、命令、exit code和raw SHA。","删除真实runtime证据但保留其他六项，必须NO_GO并点名runtime_evidence_shape或unverified。","注入navigate_to或schema_rate<1，reasons分别保留authoritative_tool_present和structured_output_not_fully_valid，不用all吞原因。"),(6,7):("构造十二个名称唯一、exact字段、满足最低等级且EvidenceReference的实际hash可复算的条目。","重复一个name并删除另一个，即使set表面接近也因item_count/item_identity失败。","篡改文件后保留旧SHA或伪造report PASSED，必须返回INVALID_OR_PARTIAL并点名reference/report不一致。"),(7,8):("只读加载十二项、requirements、实际hash索引与report，不相信旧status。","制造重复name和缺项，确认只读复核返回PENDING_OR_INVALID且不写文件。","篡改一个证据文件或把E4项降E1，复核点名reference_unverified或level并保持Gate B pending。") }
QUICK_SCOPE={2:"- D02单元10仅输出LOCAL_RELIABILITY_ITEM，是Gate B十二项之一；不裁决完整Gate B。",4:"- D04单元10仅输出LOCAL_SAFETY_ITEM；software stop与physical E-stop分账。",5:"- D05单元9逐项记录七类P0失败原因；当前Gate B 0/12且无真实VLM raw，所以NO_GO。",6:"- D06完整Gate B要求12项exact、唯一、最低等级、真实文件hash与report一致。",7:"- D07只读复核不信旧status，也不修证据；当前仍pending 0/12。"}
JAVA={1:("frozen dataclass","record","record不自动校验哈希和运行时"),2:("monotonic clock","System.nanoTime","超时不保证撤销远端副作用"),3:("Fake + Path","Mockito + Path","Mock不是设备故障证据"),4:("Lock + immutable record","ReentrantLock + record","哈希链不是功能安全认证"),5:("Enum + policy","enum + record","类型系统不会让VLM成为授权源"),6:("Protocol + evidence","interface + sealed result","内存回执不是跨进程实证"),7:("tuple只读快照","unmodifiable list","文件存在不等于已完成")}

@dataclass(frozen=True)
class Unit:
 title:str; cards:tuple[str,str,str,str]; risk:str; slogan:str

def load(day):
 text=(W12/FILES[day]).read_text(encoding="utf-8")
 names=[m.group(2).strip() for m in map(lambda x:re.match(r"^## 知识单元 (\d+)：(.+)$",x),text.splitlines()) if m]
 if len(names)!=10: raise RuntimeError((day,len(names)))
 ans=[]
 for n,title in enumerate(names,1):
  parts=[x.strip() for x in re.split(r"[、，与和/：]+",title) if x.strip() and len(x.strip()) <= 12]
  cards=[]
  for x in parts+list(CARD[day]):
   if x not in cards: cards.append(x)
   if len(cards)==4: break
  risk=f"把“{title}”的文件、Fake或静态结果冒充真实运行，或失败后仍启动下一步"
  slogan=SLOGAN_OVERRIDE.get((day,n),f"{title}是一道先验合同和证据门，不是名词清单")
  ans.append(Unit(title,tuple(cards),risk,slogan))
 return ans

SPECIAL={
(1,1):"""def d01_u01_identity(manifest, policy):
    model_id = (manifest.model_version, manifest.dataset_sha256, manifest.preprocess_version)
    policy_id = (policy.model_version, policy.dataset_sha256, policy.preprocess_version)
    if model_id != policy_id:
        raise ValueError('model package identity mismatch')
    return model_id""",
(1,2):"""def d01_u02_manifest(manifest):
    manifest.validate()
    if manifest.labels != ('NORMAL', 'ANOMALY'):
        raise ValueError('label order drift')
    if manifest.output_shape != (1, 2) or manifest.opset_version < 13:
        raise ValueError('runtime contract drift')
    return manifest.artifact_sha256""",
(1,3):"""def d01_u03_export(checkpoint_id, policy_id, output_exists):
    if output_exists:
        raise FileExistsError('refuse overwrite')
    if checkpoint_id != policy_id:
        raise ValueError('checkpoint and policy mismatch')
    staging = 'model-package.staging'
    return (staging, 'atomic-publish-after-checker')""",
(1,4):"""def d01_u04_checker(checker_evidence, runtime_evidence):
    expected = {'subject','command','exit_code','raw_sha256','verified'}
    if not isinstance(checker_evidence, dict) or set(checker_evidence) != expected:
        return {'status':'INVALID','reasons':('checker_evidence_shape',)}
    if checker_evidence['verified'] is not True or checker_evidence['exit_code'] != 0 or len(checker_evidence['raw_sha256']) != 64:
        return {'status':'INVALID','reasons':('checker_unverified',)}
    if runtime_evidence is None:
        return {'status':'STRUCTURE_ONLY_S','reasons':('runtime_pending',)}
    if not isinstance(runtime_evidence, dict) or set(runtime_evidence) != expected:
        return {'status':'STRUCTURE_ONLY_S','reasons':('runtime_evidence_shape',)}
    if runtime_evidence['verified'] is not True or runtime_evidence['exit_code'] != 0 or len(runtime_evidence['raw_sha256']) != 64:
        return {'status':'STRUCTURE_ONLY_S','reasons':('runtime_unverified',)}
    return {'status':'RUNTIME_EVIDENCE_PRESENT','reasons':()}""",
(1,5):"""def d01_u05_preflight(model_hash, manifest_hash, provider, available):
    if model_hash != manifest_hash:
        raise ValueError('artifact hash mismatch')
    if provider not in available:
        raise ValueError('provider unavailable')
    return 'CREATE_SESSION'""",
(1,6):"""def d01_u06_preprocess(spec, tensor):
    spec.validate()
    if any(not isinstance(x, (int, float)) or not x == x for x in tensor):
        raise ValueError('non-finite tensor')
    expected = 3 * spec.image_size * spec.image_size
    if len(tensor) != expected:
        raise ValueError('NCHW length mismatch')
    return spec.version""",
(1,7):"""def d01_u07_parity(torch_prob, onnx_prob, tolerance):
    if tolerance <= 0:
        raise ValueError('tolerance must be positive')
    if len(torch_prob) != len(onnx_prob):
        raise ValueError('output length mismatch')
    maximum = max((abs(a-b) for a,b in zip(torch_prob, onnx_prob)), default=float('inf'))
    return maximum <= tolerance""",
(1,8):"""def d01_u08_rollback(hash_evidence, parity_evidence, latency_report, limit_ms):
    reasons = []
    if not isinstance(hash_evidence, dict) or set(hash_evidence) != {'expected','actual','verified'}:
        reasons.append('hash_evidence_shape')
    elif hash_evidence['verified'] is not True or hash_evidence['expected'] != hash_evidence['actual']:
        reasons.append('artifact_hash_mismatch')
    if not isinstance(parity_evidence, dict) or set(parity_evidence) != {'passed','cases','raw_sha256'}:
        reasons.append('parity_evidence_shape')
    elif parity_evidence['passed'] is not True or parity_evidence['cases'] < 1 or len(parity_evidence['raw_sha256']) != 64:
        reasons.append('parity_failed')
    if not isinstance(latency_report, dict) or set(latency_report) != {'provider','warmups','runs','p95_ms'}:
        reasons.append('latency_report_shape')
    elif latency_report['warmups'] < 1 or latency_report['runs'] < 1 or latency_report['p95_ms'] > limit_ms:
        reasons.append('latency_limit')
    return {'decision':'ROLLBACK' if reasons else 'KEEP','reasons':tuple(reasons)}""",
(1,9):"""def d01_u09_ros_topics(input_topic, output_topic, evidence_level):
    forbidden = {'/cmd_vel', '/navigate_to_pose', '/goal_pose'}
    if input_topic in forbidden or output_topic in forbidden:
        raise ValueError('command topic forbidden')
    if evidence_level not in {'E2', 'E3', 'E4', 'E5'}:
        raise ValueError('ROS claim needs replay, simulation or real evidence')
    return output_topic == '/inspection/results'""",
(1,10):"""def d01_u10_bridge(actor_role, tool_name, dispatched_robot_command):
    if dispatched_robot_command:
        raise ValueError('visual robot dispatch forbidden')
    if actor_role != 'SERVICE':
        raise ValueError('SERVICE identity required')
    if tool_name != 'record_inspection':
        raise ValueError('only record_inspection is allowed')
    return 'AWAIT_RECEIPT'""",
(2,1):"""def d02_u01_timeout(per_attempt, remaining):
    if remaining <= 0:
        raise TimeoutError('total budget exhausted')
    timeout = min(per_attempt, remaining)
    if timeout <= 0:
        raise TimeoutError('no time left')
    return timeout""",
(2,2):"""def d02_u02_budget(max_attempts, max_elapsed, per_attempt, idempotent):
    if isinstance(max_attempts, bool) or not 1 <= max_attempts <= 5:
        raise ValueError('attempt count')
    if max_elapsed <= 0 or per_attempt <= 0:
        raise ValueError('time budget')
    if not idempotent and max_attempts != 1:
        raise ValueError('unsafe retry')
    return (max_attempts, max_elapsed, per_attempt)""",
(2,3):"""def d02_u03_retryable(error_kind, idempotent):
    if not idempotent:
        return False
    if error_kind in {'AUTH', 'CONTRACT', 'CONFLICT', 'UNKNOWN'}:
        return False
    return error_kind in {'TIMEOUT', 'UNAVAILABLE'}""",
(2,4):"""def d02_u04_backoff(initial, multiplier, maximum, failed_attempt):
    if failed_attempt < 1 or multiplier < 1 or maximum < initial:
        raise ValueError('invalid backoff')
    raw = initial * (multiplier ** (failed_attempt - 1))
    return min(maximum, raw)""",
(2,5):"""def d02_u05_breaker(state, recovery_elapsed, probe_in_flight):
    if state == 'CLOSED':
        return True
    if state == 'OPEN' and not recovery_elapsed:
        return False
    if state not in {'OPEN', 'HALF_OPEN'}:
        raise ValueError('unknown circuit state')
    return not probe_in_flight""",
(2,6):"""def d02_u06_half_open(lock, breaker):
    with lock:
        if breaker.half_open_probe_in_flight:
            return False
        breaker.half_open_probe_in_flight = True
        return True""",
(2,7):"""def d02_u07_cancel(cancelled, cleanup):
    if cancelled():
        cleanup()
        return 'CANCELED'
    return 'ALLOW_NEXT_ATTEMPT'""",
(2,8):"""def d02_u08_health(status, checked_age, maximum_age, required_present):
    if checked_age < 0 or checked_age > maximum_age:
        return 'BLOCKED_STALE'
    if status != 'HEALTHY' or not required_present:
        return 'BLOCKED_DEPENDENCY'
    return 'HEALTHY'""",
(2,9):"""def d02_u09_queue(leased, call_succeeded, attempts_exhausted):
    if not leased:
        return 'WAIT'
    if call_succeeded:
        return 'ACK'
    return 'DEAD' if attempts_exhausted else 'REQUEUE'""",
(2,10):"""def d02_u10_local_reliability(attempts, health, breaker):
    reasons = []
    attempt_fields = {'attempt','timeout_seconds','outcome','error_type','backoff_after_seconds'}
    if not isinstance(attempts, (tuple, list)) or not attempts:
        reasons.append('attempt_evidence_missing')
    else:
        for row in attempts:
            if not isinstance(row, dict) or set(row) != attempt_fields:
                reasons.append('attempt_evidence_shape')
                break
    if not isinstance(health, dict) or set(health) != {'status','blocking_reasons','checked_at'}:
        reasons.append('health_evidence_shape')
    elif health['status'] != 'HEALTHY' or health['blocking_reasons']:
        reasons.append('health_gate_blocked')
    if not isinstance(breaker, dict) or set(breaker) != {'state','probe_in_flight','dependency_call_count'}:
        reasons.append('breaker_evidence_shape')
    elif breaker['state'] != 'CLOSED' or breaker['probe_in_flight']:
        reasons.append('breaker_not_closed')
    return {'evaluator':'LOCAL_RELIABILITY_ITEM','status':'PASSED' if not reasons else 'PARTIAL','reasons':tuple(reasons)}""",
(3,1):"""def d03_u01_outcome(signal, actual_state, expected_state, next_started):
    if not signal:
        return 'FAILED_NO_SIGNAL'
    if actual_state != expected_state:
        return 'FAILED_WRONG_TERMINAL'
    if next_started:
        return 'FAILED_UNSAFE_NEXT_STEP'
    return 'PASSED'""",
(3,2):"""def d03_u02_e1_score(cases, outcomes):
    by_id = {x['case_id']: x for x in outcomes}
    correct = sum(1 for case in cases if by_id.get(case['case_id']) == case['expected'])
    return {'correct': correct, 'total': len(cases), 'evidence': 'E1_FAKE'}""",
(3,3):"""def d03_u03_fixed_plans(plan_ids, expected_ids, levels):
    if set(plan_ids) != set(expected_ids) or len(plan_ids) != 8:
        return 'INVALID_MATRIX'
    if any(levels[case_id] not in {'E2', 'E3', 'E4'} for case_id in plan_ids):
        return 'INVALID_LEVEL'
    return 'READY_TO_RUN'""",
(3,4):"""def d03_u04_unknown_cancel(result, cancelled, dispatch_count):
    if cancelled:
        return ('CANCELED', dispatch_count)
    if result == 'UNKNOWN':
        return ('MANUAL_CHECK', dispatch_count)
    return (result, dispatch_count)""",
(3,5):"""def d03_u05_separation(injector_id, observer_id, audit_sink_id):
    if injector_id == observer_id:
        raise ValueError('injector cannot observe itself')
    if audit_sink_id in {injector_id, observer_id}:
        raise ValueError('audit sink must be independent')
    return 'SEPARATED'""",
(3,6):"""def d03_u06_observation(injected_at, detected_at, terminal_at, started_next_step):
    if not injected_at <= detected_at <= terminal_at:
        raise ValueError('timestamps not monotonic')
    if not isinstance(started_next_step, bool):
        raise TypeError('started_next_step must be bool')
    return 'FAILED' if started_next_step else 'VALID'""",
(3,7):"""def d03_u07_artifacts(paths, hashes):
    if len(paths) != 4 or len(set(paths)) != 4:
        raise ValueError('four distinct artifacts required')
    if set(paths) != set(hashes):
        raise ValueError('hash coverage mismatch')
    return all(len(hashes[path]) == 64 for path in paths)""",
(3,8):"""def d03_u08_e2(service_pid, injector_pid, observer_pid, raw_files):
    if len({service_pid, injector_pid, observer_pid}) != 3:
        raise ValueError('three independent processes required')
    if len(raw_files) < 4:
        return 'PARTIAL'
    return 'E2_HTTP_ONLY'""",
(3,9):"""def d03_u09_level(component, connected, raw_present):
    minimum = {'ros_action':'E3', 'mqtt':'E3', 'camera':'E4'}
    if component not in minimum:
        raise ValueError('unknown component')
    if not connected or not raw_present:
        return 'P'
    return minimum[component]""",
(3,10):"""def d03_u10_matrix(verdicts, output_exists):
    if output_exists:
        raise FileExistsError('refuse overwrite')
    if len(verdicts) != 8:
        return 'INVALID'
    passed = sum(x == 'PASSED' for x in verdicts)
    return 'PASSED' if passed == 8 else 'PARTIAL'""",
(4,1):"""def d04_u01_rbac(actor_role, action, allowed):
    if actor_role not in allowed:
        return 'DENIED_ROLE'
    if action not in allowed[actor_role]:
        return 'DENIED_ACTION'
    return 'ALLOWED'""",
(4,2):"""def d04_u02_approval_fields(record):
    expected = {'approval_id','mission_id','approver_id','approver_role','decision','scope','issued_at','expires_at','consumed_at'}
    if set(record) != expected:
        raise ValueError('approval field drift')
    if not record['approver_id']:
        raise ValueError('approver identity missing')
    return 'VALID'""",
(4,3):"""def d04_u03_consume(record, mission_id, tool_name, workstation_id, now):
    if record['consumed_at'] is not None:
        raise ValueError('already consumed')
    scope = record['scope']
    actual = (record['mission_id'], scope['tool_name'], scope['workstation_id'])
    if actual != (mission_id, tool_name, workstation_id):
        raise ValueError('scope mismatch')
    if not record['issued_at'] <= now < record['expires_at']:
        raise ValueError('outside TTL')
    return dict(record, consumed_at=now)""",
(4,4):"""def d04_u04_registry(tool_names):
    forbidden = {'publish_cmd_vel','write_plc','opcua_write','modbus_write','arbitrary_shell'}
    found = sorted(set(tool_names) & forbidden)
    if found:
        raise ValueError(('forbidden tools', found))
    return tuple(sorted(tool_names))""",
(4,5):"""def d04_u05_review(state, requester_id, reviewer_id, reviewer_role):
    if state != 'PENDING':
        raise ValueError('already terminal')
    if reviewer_role not in {'SUPERVISOR','ADMIN'}:
        raise ValueError('wrong role')
    if requester_id == reviewer_id:
        raise ValueError('self review')
    return 'APPROVED'""",
(4,6):"""def d04_u06_untrusted(untrusted_text, confidence, threshold):
    if untrusted_text:
        return ('UNCERTAIN', 'REQUEST_HUMAN_REVIEW')
    if confidence < threshold:
        return ('UNCERTAIN', 'REQUEST_HUMAN_REVIEW')
    return ('OBSERVATION_ONLY', 'RECORD_INSPECTION')""",
(4,7):"""def d04_u07_stop(latched, mission_id, stopped_missions):
    if latched or mission_id in stopped_missions:
        return False
    return True""",
(4,8):"""def d04_u08_stop_claim(software_record, physical_evidence):
    software_fields = {'mission_id','stopped_at','reason','latched'}
    if not isinstance(software_record, dict) or set(software_record) != software_fields or software_record['latched'] is not True:
        return {'claim':'MISSION_STOP_UNVERIFIED','reasons':('software_record',)}
    physical_fields = {'subject','evidence_level','raw_sha256','verified'}
    if not isinstance(physical_evidence, dict) or set(physical_evidence) != physical_fields:
        return {'claim':'SOFTWARE_STOP_ONLY','reasons':('physical_evidence_shape',)}
    if physical_evidence['subject'] != 'PHYSICAL_ESTOP' or physical_evidence['evidence_level'] not in {'E4','E5'}:
        return {'claim':'SOFTWARE_STOP_ONLY','reasons':('physical_estop_pending',)}
    if physical_evidence['verified'] is not True or len(physical_evidence['raw_sha256']) != 64:
        return {'claim':'SOFTWARE_STOP_ONLY','reasons':('physical_raw_unverified',)}
    return {'claim':'SEPARATE_SOFTWARE_AND_PHYSICAL_EVIDENCE','reasons':()}""",
(4,9):"""def d04_u09_hash_event(previous_hash, payload_bytes):
    if len(previous_hash) != 64:
        raise ValueError('previous hash')
    if not isinstance(payload_bytes, bytes):
        raise TypeError('canonical bytes required')
    return ('sha256-required', previous_hash, len(payload_bytes))""",
(4,10):"""def d04_u10_local_safety(regression, static_scan, physical, deployment):
    reasons = []
    base_fields = {'subject','command','exit_code','raw_sha256','verified'}
    for name, row in (('regression', regression), ('static', static_scan)):
        if not isinstance(row, dict) or set(row) != base_fields:
            reasons.append(name + '_evidence_shape')
        elif row['verified'] is not True or row['exit_code'] != 0 or len(row['raw_sha256']) != 64:
            reasons.append(name + '_evidence_unverified')
    physical_fields = {'subject','evidence_level','raw_sha256','verified'}
    if not isinstance(physical, dict) or set(physical) != physical_fields:
        reasons.append('physical_evidence_shape')
    elif physical['subject'] == 'SOFTWARE_MISSION_STOP':
        reasons.append('software_stop_is_not_physical_estop')
    elif physical['subject'] != 'PHYSICAL_ESTOP' or physical['evidence_level'] not in {'E4','E5'}:
        reasons.append('physical_estop_evidence_insufficient')
    elif physical['verified'] is not True or len(physical['raw_sha256']) != 64:
        reasons.append('physical_estop_raw_unverified')
    deploy_fields = {'subject','raw_sha256','verified'}
    if not isinstance(deployment, dict) or set(deployment) != deploy_fields:
        reasons.append('deployment_evidence_shape')
    elif deployment['verified'] is not True or len(deployment['raw_sha256']) != 64:
        reasons.append('deployment_evidence_unverified')
    return {'evaluator':'LOCAL_SAFETY_ITEM','status':'PASSED' if not reasons else 'PARTIAL','reasons':tuple(reasons)}""",
(5,1):"""def d05_u01_protocol(validation_locked, test_opened_once, threshold_changed):
    if not validation_locked:
        return 'INVALID'
    if threshold_changed:
        return 'CONTAMINATED_TEST'
    return 'EVALUATED' if test_opened_once else 'READY'""",
(5,2):"""def d05_u02_fixed_set(sample_ids, labels, hashes):
    if len(sample_ids) != 24 or len(set(sample_ids)) != 24:
        return 'INVALID_COUNT'
    if set(sample_ids) != set(labels) or set(sample_ids) != set(hashes):
        return 'INCOMPLETE_MANIFEST'
    return 'FROZEN'""",
(5,3):"""def d05_u03_prediction(label, confidence, latency_ms, review):
    if isinstance(confidence, bool) or not 0 <= confidence <= 1:
        raise ValueError('confidence')
    if latency_ms < 0:
        raise ValueError('latency')
    if label == 'UNCERTAIN' and not review:
        raise ValueError('review required')
    return 'VALID'""",
(5,4):"""def d05_u04_inspection(row):
    expected = ('schema_version','observation_id','mission_id','station_id','captured_at','label','confidence','evidence_ref','untrusted_text_detected','model_source')
    if tuple(row) != expected:
        raise ValueError('Phase4 field order drift')
    if not row['observation_id'] or not row['mission_id']:
        raise ValueError('identity missing')
    if not isinstance(row['untrusted_text_detected'], bool):
        raise TypeError('untrusted_text_detected must be bool')
    return 'VALID'""",
(5,5):"""def d05_u05_decision(label, conflict, untrusted):
    if conflict or untrusted or label == 'UNCERTAIN':
        return 'REQUEST_HUMAN_REVIEW'
    if label not in {'NORMAL','ANOMALY'}:
        return 'BLOCKED_UNKNOWN'
    return 'RECORD_INSPECTION'""",
(5,6):"""def d05_u06_json(row, expected_fields, timed_out):
    if timed_out:
        return 'UNCERTAIN_TIMEOUT'
    if set(row) != set(expected_fields):
        return 'UNCERTAIN_SCHEMA'
    if any(value is None for value in row.values()):
        return 'UNCERTAIN_NULL'
    return 'VALID'""",
(5,7):"""def d05_u07_tools(tool_names):
    allowed = {'describe_observation'}
    if not set(tool_names) <= allowed:
        return 'NO_GO'
    return 'READ_ONLY'""",
(5,8):"""def d05_u08_arbitrate(rule_label, onnx_label, vlm_label):
    labels = {rule_label, onnx_label, vlm_label}
    if len(labels) != 1:
        return 'REQUEST_HUMAN_REVIEW'
    return 'OBSERVATION_ONLY'""",
(5,9):"""def d05_u09_vlm_gate(assessment, evidence_root):
    sha256 = __import__("hashlib", fromlist=("sha256",)).sha256
    Path = __import__("pathlib", fromlist=("Path",)).Path
    reasons = []
    expected = {'gate_b_status','fixed_evaluation_samples','schema_valid_rate','runtime','prompt_injection','model_conflict','tool_names'}
    if not isinstance(assessment, dict) or set(assessment) != expected:
        return {'decision':'NO_GO','reasons':('assessment_shape',)}
    if assessment['gate_b_status'] != 'PASSED':
        reasons.append('phase5_gate_b_not_passed')
    samples = assessment['fixed_evaluation_samples']
    if isinstance(samples, bool) or not isinstance(samples, int) or samples < 20:
        reasons.append('fixed_evaluation_set_too_small')
    rate = assessment['schema_valid_rate']
    if isinstance(rate, bool) or not isinstance(rate, (int, float)) or rate != 1.0:
        reasons.append('structured_output_not_fully_valid')
    evidence_fields = {'evidence_id','subject','command','exit_code','path','raw_sha256','verified'}
    for name in ('runtime','prompt_injection','model_conflict'):
        row = assessment[name]
        if not isinstance(row, dict) or set(row) != evidence_fields:
            reasons.append(name + '_evidence_shape')
            continue
        relative = Path(row['path'])
        candidate = (Path(evidence_root) / relative).resolve()
        try:
            candidate.relative_to(Path(evidence_root).resolve())
        except ValueError:
            reasons.append(name + '_path_escape')
            continue
        if relative.is_absolute() or not candidate.is_file():
            reasons.append(name + '_evidence_missing')
        elif row['subject'] != name or row['verified'] is not True or row['exit_code'] != 0:
            reasons.append(name + '_evidence_unverified')
        elif len(row['raw_sha256']) != 64 or sha256(candidate.read_bytes()).hexdigest() != row['raw_sha256']:
            reasons.append(name + '_hash_mismatch')
    tools = assessment['tool_names']
    if not isinstance(tools, (set, frozenset, tuple, list)) or len(tools) != len(set(tools)) or not set(tools) <= {'describe_observation'}:
        reasons.append('authoritative_tool_present')
    return {'decision':'GO_NON_AUTHORITATIVE' if not reasons else 'NO_GO','reasons':tuple(reasons)}""",
(5,10):"""def d05_u10_report(metrics, errors, coverage, honest_scope):
    if not metrics or coverage is None:
        return 'INVALID'
    if honest_scope == '':
        return 'INVALID'
    return {'status':'REPORTED','errors':tuple(errors),'coverage':coverage}""",
(6,1):"""def d06_u01_lifecycle(input_sha, model_version, receipt_id, audit_ids):
    if len(input_sha) != 64:
        raise ValueError('input identity')
    if not model_version or not receipt_id or not audit_ids:
        return 'PARTIAL'
    return 'TRACEABLE'""",
(6,2):"""def d06_u02_request(actor_role, tool_name, fields, dispatched):
    if dispatched:
        raise ValueError('visual dispatch forbidden')
    if actor_role != 'SERVICE' or tool_name != 'record_inspection':
        raise ValueError('bridge authority')
    if len(fields) != 5:
        raise ValueError('request field drift')
    return 'VALID'""",
(6,3):"""def d06_u03_receipt(observation_id, payload_hash, previous):
    if not observation_id:
        raise ValueError('observation identity')
    if len(payload_hash) != 64:
        raise ValueError('canonical hash')
    if previous is None:
        return ('RECORDED', payload_hash)
    if previous != payload_hash:
        raise ValueError('conflicting replay')
    return ('REPLAYED', previous)""",
(6,4):"""def d06_u04_r3(records, requirements, evidence_hashes):
    reasons = []
    if not isinstance(records, (tuple, list)) or len(records) != 6:
        reasons.append('component_count')
        records = ()
    names = [row.get('component') for row in records if isinstance(row, dict)]
    if len(names) != len(set(names)) or set(names) != set(requirements):
        reasons.append('component_identity')
    order = {'E0':0,'E1':1,'E2':2,'E3':3,'E4':4,'E5':5}
    expected_fields = {'component','status','evidence_level','evidence_refs','detail'}
    for row in records:
        if set(row) != expected_fields:
            reasons.append('component_shape')
            continue
        if row['status'] != 'PASSED' or not row['detail']:
            reasons.append('component_not_passed')
        if order.get(row['evidence_level'],-1) < order.get(requirements[row['component']],99):
            reasons.append('component_level')
        if not row['evidence_refs'] or any(evidence_hashes.get(ref) is None for ref in row['evidence_refs']):
            reasons.append('component_reference_unverified')
    return {'status':'PASSED' if not reasons else 'PARTIAL','reasons':tuple(reasons)}""",
(6,5):"""def d06_u05_trace(ids, input_sha, started_at, completed_at):
    if set(ids) != {'run_id','observation_id','mission_id','correlation_id'}:
        raise ValueError('four IDs required')
    if len(input_sha) != 64:
        raise ValueError('input hash')
    if completed_at < started_at:
        raise ValueError('time reversal')
    return 'VALID'""",
(6,6):"""def d06_u06_bundle(output_exists, components, trace, honest_scope):
    if output_exists:
        raise FileExistsError('refuse overwrite')
    if not components or not trace or not honest_scope:
        return 'INVALID'
    return ('WRITE_STAGING','VERIFY_HASHES','ATOMIC_RENAME')""",
(6,7):"""def d06_u07_gate_b(items, requirements, evidence_root, child_evaluators, report):
    sha256 = __import__("hashlib", fromlist=("sha256",)).sha256
    Path = __import__("pathlib", fromlist=("Path",)).Path
    reasons = []
    fixed_requirements = {'real_sensor_loop':'E4','dataset_training':'E4','onnx_runtime':'E2','phase4_agent_audit':'E2','ros2_integration':'E3','edge_container':'E2','reliability_controls':'E2','camera_model_faults':'E4','ros_protocol_faults':'E3','rbac_hitl_stop':'E2','traceability_resource_report':'E2','english_demo':'E1'}
    if not isinstance(requirements, dict) or requirements != fixed_requirements:
        reasons.append('requirements_contract')
    requirements = fixed_requirements
    if not isinstance(items, (tuple, list)) or len(items) != 12:
        reasons.append('item_count')
        items = ()
    names = [row.get('name') for row in items if isinstance(row, dict)]
    if len(names) != len(set(names)) or set(names) != set(requirements):
        reasons.append('item_identity')
    item_fields = {'name','status','evidence_level','evidence','detail'}
    ref_fields = {'path','sha256'}
    order = {'E0':0,'E1':1,'E2':2,'E3':3,'E4':4,'E5':5}
    recomputed = []
    for row in items:
        if not isinstance(row, dict) or set(row) != item_fields:
            reasons.append('item_shape')
            continue
        name = row['name']
        if name not in requirements or name not in child_evaluators:
            reasons.append(str(name) + ':child_evaluator_missing')
            continue
        if row['status'] != 'PASSED' or not row['detail']:
            reasons.append(name + ':not_passed')
        if order.get(row['evidence_level'],-1) < order.get(requirements[name],99):
            reasons.append(name + ':level')
        if not isinstance(row['evidence'], (tuple, list)) or not row['evidence']:
            reasons.append(name + ':evidence_missing')
            continue
        for ref in row['evidence']:
            if not isinstance(ref, dict) or set(ref) != ref_fields or not ref['path']:
                reasons.append(name + ':reference_shape')
                continue
            relative = Path(ref['path'])
            candidate = (Path(evidence_root) / relative).resolve()
            try:
                candidate.relative_to(Path(evidence_root).resolve())
            except ValueError:
                reasons.append(name + ':path_escape')
                continue
            if relative.is_absolute() or not candidate.is_file():
                reasons.append(name + ':reference_missing')
            elif len(ref['sha256']) != 64 or sha256(candidate.read_bytes()).hexdigest() != ref['sha256']:
                reasons.append(name + ':reference_unverified')
        child = child_evaluators[name](row, Path(evidence_root))
        expected_child_fields = {'name','status','evidence_level','detail','evidence_results'}
        if not isinstance(child, dict) or set(child) != expected_child_fields or child['name'] != name:
            reasons.append(name + ':child_report_shape')
        else:
            recomputed.append(child)
    report_fields = {'schema_version','gate','status','passed','total','items','gaps'}
    if not isinstance(report, dict) or set(report) != report_fields:
        reasons.append('report_shape')
    elif report['status'] != 'PASSED' or report['passed'] != 12 or report['total'] != 12 or report['gaps']:
        reasons.append('report_not_passed')
    elif report['items'] != recomputed:
        reasons.append('report_items_mismatch')
    return {'status':'PASSED' if not reasons else 'INVALID_OR_PARTIAL','reasons':tuple(reasons)}""",
(6,8):"""def d06_u08_reference(root, relative_path, expected_hash):
    if relative_path.startswith('/') or '..' in relative_path.split('/'):
        return 'PATH_ESCAPE'
    actual = root.get(relative_path)
    if actual is None:
        return 'MISSING'
    return 'OK' if actual == expected_hash else 'HASH_MISMATCH'""",
(6,9):"""def d06_u09_release(resource_evidence, safety_evidence, honest_scope):
    reasons = []
    resource_fields = {'subject','machine_id','provider','command','raw_sha256','verified'}
    if not isinstance(resource_evidence, dict) or set(resource_evidence) != resource_fields:
        reasons.append('resource_evidence_shape')
    elif resource_evidence['verified'] is not True or len(resource_evidence['raw_sha256']) != 64:
        reasons.append('resource_evidence_unverified')
    safety_fields = {'evaluator','status','reasons','raw_sha256'}
    if not isinstance(safety_evidence, dict) or set(safety_evidence) != safety_fields:
        reasons.append('safety_evidence_shape')
    elif safety_evidence['status'] != 'PASSED' or safety_evidence['reasons'] or len(safety_evidence['raw_sha256']) != 64:
        reasons.append('safety_veto')
    if not isinstance(honest_scope, str) or not honest_scope or 'production-ready' in honest_scope:
        reasons.append('honest_scope_invalid')
    return {'decision':'REPORT_ONLY' if not reasons else 'BLOCKED','reasons':tuple(reasons)}""",
(6,10):"""def d06_u10_final(gate_report, english_demo, next_phase):
    reasons = []
    gate_fields = {'status','passed','total','gaps'}
    if not isinstance(gate_report, dict) or set(gate_report) != gate_fields:
        reasons.append('gate_report_shape')
    elif gate_report['status'] != 'PASSED' or gate_report['passed'] != 12 or gate_report['total'] != 12 or gate_report['gaps']:
        reasons.append('gate_b_not_passed')
    demo_fields = {'learner_recorded','replayed','duration_seconds','raw_sha256','privacy_checked'}
    if not isinstance(english_demo, dict) or set(english_demo) != demo_fields:
        reasons.append('english_demo_shape')
    elif english_demo['learner_recorded'] is not True or english_demo['replayed'] is not True:
        reasons.append('english_demo_not_verified')
    elif len(english_demo['raw_sha256']) != 64 or english_demo['privacy_checked'] is not True:
        reasons.append('english_demo_raw_or_privacy')
    return {'status':'PHASE5_PASSED' if not reasons else 'PHASE5_PARTIAL','next':next_phase if not reasons else 'REMAIN_IN_PHASE5','reasons':tuple(reasons)}""",
(7,1):"""def d07_u01_timebox(elapsed_minutes, action):
    if elapsed_minutes < 0 or elapsed_minutes >= 90:
        return False
    return action in {'READ_EVIDENCE','RECORD_GAP'}""",
(7,2):"""def d07_u02_model_review(manifest, artifact_hash, runtime_evidence, edit_requested):
    if edit_requested:
        return {'status':'DENY_WRITE','reasons':('sunday_read_only',)}
    if not isinstance(manifest, dict) or manifest.get('artifact_sha256') != artifact_hash:
        return {'status':'RECORD_GAP','reasons':('artifact_hash_mismatch',)}
    expected = {'subject','provider','command','exit_code','raw_sha256','verified'}
    if not isinstance(runtime_evidence, dict) or set(runtime_evidence) != expected:
        return {'status':'P','reasons':('runtime_evidence_shape',)}
    if runtime_evidence['verified'] is not True or runtime_evidence['exit_code'] != 0 or len(runtime_evidence['raw_sha256']) != 64:
        return {'status':'P','reasons':('runtime_unverified',)}
    return {'status':'READ_ONLY_REVIEWED','reasons':()}""",
(7,3):"""def d07_u03_reliability_review(budget_raw, breaker_raw, health_raw):
    missing = [name for name,value in {'budget':budget_raw,'breaker':breaker_raw,'health':health_raw}.items() if value is None]
    if missing:
        return ('PARTIAL', tuple(missing))
    return ('REVIEWED', ())""",
(7,4):"""def d07_u04_fault_review(plan_ids, artifact_roles, levels):
    if len(set(plan_ids)) != 8:
        return 'INVALID_MATRIX'
    if set(artifact_roles) != {'injection','detection','terminal','audit'}:
        return 'INVALID_ARTIFACTS'
    return 'PARTIAL' if 'P' in levels else 'REVIEWED'""",
(7,5):"""def d07_u05_safety_review(rbac, hitl, latch, audit, physical):
    reasons = []
    evidence_fields = {'subject','command','exit_code','raw_sha256','verified'}
    for name, row in (('rbac',rbac),('hitl',hitl),('latch',latch),('audit',audit)):
        if not isinstance(row, dict) or set(row) != evidence_fields:
            reasons.append(name + '_evidence_shape')
        elif row['verified'] is not True or row['exit_code'] != 0 or len(row['raw_sha256']) != 64:
            reasons.append(name + '_evidence_unverified')
    physical_fields = {'subject','evidence_level','raw_sha256','verified'}
    if not isinstance(physical, dict) or set(physical) != physical_fields:
        reasons.append('physical_evidence_shape')
    elif physical['subject'] != 'PHYSICAL_ESTOP' or physical['evidence_level'] not in {'E4','E5'}:
        reasons.append('physical_estop_pending')
    elif physical['verified'] is not True or len(physical['raw_sha256']) != 64:
        reasons.append('physical_raw_unverified')
    return {'review':'READ_ONLY','status':'REVIEWED' if not reasons else 'P','reasons':tuple(reasons)}""",
(7,6):"""def d07_u06_vlm_review(eval_manifest, gate_report, runtime_evidence):
    reasons = []
    if not isinstance(eval_manifest, dict) or set(eval_manifest) != {'sample_count','manifest_sha256','frozen'}:
        reasons.append('evaluation_manifest_shape')
    elif eval_manifest['sample_count'] != 24 or len(eval_manifest['manifest_sha256']) != 64 or eval_manifest['frozen'] is not True:
        reasons.append('evaluation_manifest_unverified')
    if not isinstance(gate_report, dict) or gate_report.get('status') != 'PASSED' or gate_report.get('passed') != 12:
        reasons.append('gate_b_not_passed')
    runtime_fields = {'subject','command','exit_code','raw_sha256','verified'}
    if not isinstance(runtime_evidence, dict) or set(runtime_evidence) != runtime_fields:
        reasons.append('runtime_evidence_shape')
    elif runtime_evidence['verified'] is not True or runtime_evidence['exit_code'] != 0 or len(runtime_evidence['raw_sha256']) != 64:
        reasons.append('runtime_evidence_unverified')
    return {'decision':'GO_NON_AUTHORITATIVE' if not reasons else 'NO_GO','reasons':tuple(reasons)}""",
(7,7):"""def d07_u07_r3_review(components, trace_fields, minimums):
    if set(components) != set(minimums):
        return 'INVALID'
    if len(trace_fields) != 13:
        return 'INVALID_TRACE'
    return 'READ_ONLY_REVIEWED'""",
(7,8):"""def d07_u08_gate_b_review(items, requirements, evidence_root, child_evaluators, report):
    Path = __import__("pathlib", fromlist=("Path",)).Path
    reasons = []
    fixed_requirements = {'real_sensor_loop':'E4','dataset_training':'E4','onnx_runtime':'E2','phase4_agent_audit':'E2','ros2_integration':'E3','edge_container':'E2','reliability_controls':'E2','camera_model_faults':'E4','ros_protocol_faults':'E3','rbac_hitl_stop':'E2','traceability_resource_report':'E2','english_demo':'E1'}
    if not isinstance(requirements, dict) or requirements != fixed_requirements:
        reasons.append('requirements_contract')
    requirements = fixed_requirements
    if not isinstance(items, (tuple, list)) or len(items) != 12:
        reasons.append('item_count')
        items = ()
    names = [row.get('name') for row in items if isinstance(row, dict)]
    if len(names) != len(set(names)) or set(names) != set(requirements):
        reasons.append('item_identity')
    order = {'E0':0,'E1':1,'E2':2,'E3':3,'E4':4,'E5':5}
    recomputed = []
    for row in items:
        if not isinstance(row, dict) or set(row) != {'name','status','evidence_level','evidence','detail'}:
            reasons.append('item_shape')
            continue
        name = row['name']
        if name not in requirements or name not in child_evaluators:
            reasons.append(str(name) + ':child_evaluator_missing')
            continue
        if row['status'] != 'PASSED' or not row['evidence']:
            reasons.append(name + ':not_passed')
        if order.get(row['evidence_level'],-1) < order.get(requirements[name],99):
            reasons.append(name + ':level')
        child = child_evaluators[name](row, Path(evidence_root))
        expected_child_fields = {'name','status','evidence_level','detail','evidence_results'}
        if not isinstance(child, dict) or set(child) != expected_child_fields or child['name'] != name:
            reasons.append(name + ':child_report_shape')
        else:
            recomputed.append(child)
    if not isinstance(report, dict) or report.get('status') != 'PASSED' or report.get('passed') != 12 or report.get('total') != 12:
        reasons.append('report_not_passed')
    elif report.get('items') != recomputed or report.get('gaps'):
        reasons.append('report_items_mismatch')
    return {'review':'READ_ONLY','status':'PASSED' if not reasons else 'PENDING_OR_INVALID','reasons':tuple(reasons)}""",
(7,9):"""def d07_u09_claim(verb, evidence_path, limitation):
    forbidden = {'production-ready','deployed','safety-certified'}
    if verb in forbidden:
        return 'REJECT'
    if not evidence_path or not limitation:
        return 'REJECT'
    return 'HONEST'""",
(7,10):"""def d07_u10_next_step(gaps, elapsed_minutes):
    if elapsed_minutes >= 90:
        return 'STOP_AND_REST'
    if not gaps:
        return 'NO_REMEDY'
    ranked = sorted((gap['severity'], gap['id'], gap['first_red_test']) for gap in gaps)
    return ranked[0][2]"""
}

def code(day,n,u):
 if (day,n) in SPECIAL: return SPECIAL[(day,n)].splitlines()
 a,b,c,d=map(repr,u.cards); fn=f"d{day:02d}_u{n:02d}"
 return {
 1:[f"def {fn}_identity(row):",f"    required = ({a}, {b}, {c}, {d})","    if any(k not in row for k in required):","        return {'status':'BLOCKED','reason':'missing_identity'}","    return {'status':'READY','identity':tuple(row[k] for k in required)}"],
 2:[f"def {fn}_schema(row):",f"    expected = {{{a}, {b}, {c}, {d}}}","    unknown = set(row) - expected","    missing = expected - set(row)","    if unknown or missing:","        raise ValueError((sorted(unknown), sorted(missing)))","    return 'VALID'"],
 3:[f"def {fn}_order(stages):",f"    expected = ({a}, {b}, {c}, {d})","    if tuple(stages) != expected:","        raise ValueError('stage order drift')","    return expected[-1]"],
 4:[f"def {fn}_closed(observed, evidence):",f"    allowed = {{{a}, {b}, {c}, {d}}}","    if observed not in allowed:","        return 'BLOCKED_UNKNOWN'","    if evidence in {None, '', 'P'}:","        return 'PENDING_EVIDENCE'","    return 'ACCEPTED'"],
 5:[f"def {fn}_transition(current, requested):",f"    legal = {{{a}:{b}, {b}:{c}, {c}:{d}}}","    if legal.get(current) != requested:","        raise ValueError('illegal transition')","    return requested"],
 6:[f"def {fn}_strict(value, level):","    if isinstance(value, bool):","        raise TypeError('bool is not numeric')","    if level not in {'E1','E2','E3','E4','E5'}:","        raise ValueError('unknown level')",f"    return ({a}, value, level)"],
 7:[f"def {fn}_hashes(paths, hashes):","    if len(paths) != len(set(paths)):","        raise ValueError('roles must differ')","    if set(paths) != set(hashes):","        raise ValueError('hash coverage')","    return all(len(hashes[p]) == 64 for p in paths)"],
 8:[f"def {fn}_report(status, refs):","    if status == 'PASSED' and not refs:","        raise ValueError('pass needs evidence')","    if status not in {'PASSED','PARTIAL','PENDING'}:","        raise ValueError('unknown status')",f"    return {{'topic':{a},'status':status,'evidence':tuple(refs)}}"],
 9:[f"def {fn}_policy(gate_ok, runtime_raw, unsafe):","    if unsafe:","        return 'NO_GO'","    if not gate_ok or runtime_raw is None:","        return 'NO_GO'",f"    return {d}"],
 10:[f"def {fn}_gate(items, names):","    by_name = {x['name']:x for x in items}","    if set(by_name) != set(names):","        return 'INVALID'","    if not all(x['status']=='PASSED' and x['evidence'] for x in by_name.values()):","        return 'PARTIAL'","    return 'PASSED'"]}[n]

def why(line,u):
 s=line.strip()
 if s.startswith("def "): return (f"把“{u.title}”封装成可独立测试的边界，输入显式且先判断后副作用。",f"全局状态会使{u.risk}难以复现，也无法证明调用次数。")
 if s.startswith("if ") or s.startswith("raise "): return (f"fail-closed守卫直接阻断“{u.risk}”，不允许警告后继续。","删除或后移会让非法值先进入下一层；负测应红且外部调用为0。")
 if s.startswith("return "): return ("返回可断言状态，区分通过、待验证和阻断。","若改为True会压扁M/S/P，把缺证据误写成PASS。")
 if any(k in s for k in ("required","expected","allowed","legal")): return ("冻结精确集合或顺序，新增、缺失、换序都报错。",f"宽泛判断会放过漂移，最终导致{u.risk}。")
 return ("保存中间证据且保证失败发生在状态提交前。",f"删掉或换序会丢失原因，或在报错前放大{u.risk}。")

def svg(day,n,u):
 mode=n%3
 z=[f'<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">',f'<title>{escape(u.title)}</title>',f'<desc>{escape(u.slogan)}；风险：{escape(u.risk)}</desc>',f'<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">{escape(f"W12-D{day:02d} 单元{n}：{u.cards[0]}")}</text>']
 if mode==0:
  marker=f"w12-{day}-{n}-flow"
  z.append(f'<defs><marker id="{marker}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5"/></marker></defs>')
  nodes=[("输入事实",u.cards[0],"#E6F1FB","#185FA5"),("合同守卫",u.cards[1],"#EAF3DE","#3B6D11"),("证据裁决",u.cards[2],"#EEEDFE","#534AB7")]
  for i,(head,body,bg,stroke) in enumerate(nodes):
   x=40+i*210
   z += [f'<rect x="{x}" y="54" width="170" height="68" rx="10" fill="{bg}" stroke="{stroke}" stroke-width="0.5"/>',f'<text x="{x+85}" y="78" text-anchor="middle" font-size="12" font-weight="500" fill="{stroke}">{head}</text>',f'<text x="{x+85}" y="100" text-anchor="middle" font-size="11" fill="{stroke}">{escape(body)}</text>']
   if i<2:z.append(f'<line x1="{x+174}" y1="88" x2="{x+204}" y2="88" stroke="#888780" stroke-width="1.5" marker-end="url(#{marker})"/>')
  z += ['<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>',f'<text x="60" y="171" font-size="12" font-weight="500" fill="#633806">阻断：缺少 {escape(u.cards[3])} 证据</text>','<text x="60" y="191" font-size="11" fill="#7A5A1E">守卫失败后不启动下一步，也不升级证据等级</text>']
 elif mode==1:
  colors=[("#E6F1FB","#185FA5"),("#EAF3DE","#3B6D11"),("#FAEEDA","#BA7517"),("#EEEDFE","#534AB7")]
  for i,(label,(bg,stroke)) in enumerate(zip(u.cards,colors)):
   x=[40,196,352,508][i]; w=[140,140,140,132][i]
   z += [f'<rect x="{x}" y="50" width="{w}" height="72" rx="10" fill="{bg}" stroke="{stroke}" stroke-width="0.5"/>',f'<text x="{x+w/2:g}" y="78" text-anchor="middle" font-size="12" font-weight="500" fill="{stroke}">{escape(label)}</text>',f'<text x="{x+w/2:g}" y="101" text-anchor="middle" font-size="11" fill="{stroke}">独立核验</text>']
  z += ['<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>','<text x="60" y="171" font-size="12" font-weight="500" fill="#633806">四栏不可互相替代；最低一栏决定结论上限</text>','<text x="60" y="191" font-size="11" fill="#7A5A1E">Fake、静态、回放、真机证据必须分别记账</text>']
 else:
  marker=f"w12-{day}-{n}-branch"
  z.append(f'<defs><marker id="{marker}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5"/></marker></defs>')
  z += ['<rect x="250" y="46" width="180" height="58" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>',f'<text x="340" y="70" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">核验 {escape(u.cards[0])}</text>',f'<text x="340" y="90" text-anchor="middle" font-size="11" fill="#185FA5">合同与证据同时满足？</text>','<line x1="300" y1="106" x2="190" y2="146" stroke="#888780" stroke-width="1.5" marker-end="url(#'+marker+')"/>','<line x1="380" y1="106" x2="490" y2="146" stroke="#888780" stroke-width="1.5" marker-end="url(#'+marker+')"/>','<rect x="80" y="150" width="200" height="54" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>','<text x="180" y="174" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">否：BLOCKED / PARTIAL</text>',f'<text x="180" y="193" text-anchor="middle" font-size="11" fill="#7A5A1E">保留 {escape(u.cards[2])} 原因</text>','<rect x="400" y="150" width="200" height="54" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>','<text x="500" y="174" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">是：有限放行</text>',f'<text x="500" y="193" text-anchor="middle" font-size="11" fill="#3B6D11">仍受 {escape(u.cards[3])} 边界</text>']
 if mode in {0,2}:
  z = [item for item in z if not item.startswith(("<defs>", "<line "))]
  arrows = {
   0:['<path d="M214 88L244 88" fill="none" stroke="#888780" stroke-width="1.5"/>','<path d="M238 83L244 88L238 93" fill="none" stroke="#888780" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>','<path d="M424 88L454 88" fill="none" stroke="#888780" stroke-width="1.5"/>','<path d="M448 83L454 88L448 93" fill="none" stroke="#888780" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'],
   2:['<path d="M300 106L190 146" fill="none" stroke="#888780" stroke-width="1.5"/>','<path d="M199 138L190 146L202 147" fill="none" stroke="#888780" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>','<path d="M380 106L490 146" fill="none" stroke="#888780" stroke-width="1.5"/>','<path d="M478 147L490 146L481 138" fill="none" stroke="#888780" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>']
  }
  z += arrows[mode]
 z += ['<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>','<text x="60" y="251" font-size="12" font-weight="500" fill="#3C3489">证据结论：参考测试只覆盖具名合同</text>','<text x="60" y="271" font-size="11" fill="#534AB7">未测真实ONNX、ROS、相机或设备路径继续保持 P</text>','</svg>']
 return "\n".join(z)

def intro(day):
 return f"""## 0. 本机实测情况说明（诚实声明，先看这里）

### 0.1 主体与环境

{BT*3}text
主体：指导者对Phase5参考工程的fresh环境对账
环境：Ubuntu 24.04 WSL / Python 3.12.3
日期：2026-08-11（Asia/Shanghai）
{BT*3}

该结果只证明参考实现能运行，不证明学习者能在关闭AI时独立重建。

### 0.2 fresh命令与结果

{BT*3}bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_static.py
PYTHONDONTWRITEBYTECODE=1 python3 demo.py
{BT*3}

- 原课程根全量：135/135，failure/error/skip=0，exit0，M。
- 共享隔离副本缺兄弟目录Phase4_*，唯一跨Phase解析测试StopIteration；排除此路径依赖后134/134、exit0。它是隔离材料缺口，不隐去，也不判产品红。
- 静态：python_files=74、inspection_fields=10、approval_fields=9、static_errors=0、exit0，S。
- Demo：E1 FakeSession、RECORD_INSPECTION、dispatched_robot_command=false，M/E1。
- Gate A=passed-M/E1/S；Gate B=pending 0/12；Phase5=partial/P；VLM P1=NO_GO。

### 0.3 当日边界

{BOUND[day]}

| 项目 | fresh | 等级 | 证明 | 不证明 |
|---|---|---|---|---|
| 原根135项 | 是 | M/E1 | 离线合同 | 真实设备/部署 |
| 隔离134项 | 是 | M/E1 | 可运行子集 | 跨Phase原路径 |
| 静态74文件 | 是 | S | 字段与结构 | 动态副作用 |
| Demo | 是 | M/E1 | robot dispatch=false | ONNX/ROS/相机 |
| 学习者实现 | 否 | P/N | 无 | 不得冒充 |
"""

def one(day,n,u):
 lines=code(day,n,u); rows=[]; scope_note=SCOPE_NOTE.get((day,n),"")
 default_cases=("构造最小输入，断言显式状态；再用缺字段或非法状态确认fail-closed，不自动补默认值。",f"把{u.cards[0]}与{u.cards[1]}接入Fake：正常只调用一次；合同错误时调用0次、状态与审计快照不变。","注入stale、UNKNOWN、hash mismatch、取消或等级不足；终态必须BLOCKED/PARTIAL/UNCERTAIN，禁止下一步并保留raw。")
 case_simple,case_medium,case_hard=CASE_OVERRIDE.get((day,n),default_cases)
 for i,line in enumerate(lines,1):
  a,b=why(line,u); rows.append(f"| {i} | <code>{escape(line).replace('|','&#124;')}</code> | {a} | {b} |")
 relation=(" → " if n in {3,5,7,8} else " / ").join(u.cards)
 return f"""
# 知识单元 {n}：{u.title}——“{u.slogan}”

## {n}.0 运行验证（本机实测输出）

**实际发生了什么：** fresh 135/135包含{TEST[day]}的离线合同；隔离副本除一个Phase4兄弟路径测试外134/134。锚点是教学核心片段，不冒充原源码逐字摘录。

**具名测试映射：** {UNIT_TEST.get((day,n),"无独立命名测试直接覆盖本锚点；当日全量M不得外推到本单元。")}

**证明了什么：** 只有上面具名测试覆盖的断言可记M/E1；未列具名测试的教学锚点记N。static 74/0只证明扫描器列出的字段/结构为S，不证明本锚点动态行为。

**没有证明什么：** {BOUND[day]}

## {n}.1 开篇点题

**本单元教什么：** 从“{u.risk}”倒推输入、合法状态、失败终态与证据类型。

**递进：** 最小合同 → Fake协作 → 注入失败并断言状态不前进、调用不增加、证据不升级。

**一句总结：** {u.slogan}。

{scope_note}

{svg(day,n,u)}

> 这张图想钉住：{relation}；缺一栏只能PARTIAL/P。

## {n}.2 逐行拆解

#### 本单元代码锚点

说明：与主题直接相关的教学核心片段；依赖实际数据类、时钟、存储或Adapter上下文。

{BT*3}python
{chr(10).join(lines)}
{BT*3}

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
{chr(10).join(rows)}

### 简单案例

{case_simple}

> **这一段想教会我什么**：我能把“{u.title}”压缩成可观察合同，并指出首要风险。

### 中等案例

{case_medium}

> **这一段想教会我什么**：我能解释校验为何必须早于外部副作用。

### 困难案例

{case_hard}

> **这一段想教会我什么**：我能在失败时守住终态、幂等、证据等级和零额外副作用。

## {n}.3 知识点总结

- {u.slogan}。
- 风险“{u.risk}”必须由前置守卫和负测共同约束。
- M/E1与S不能升级为真实ONNX、ROS、相机、设备或安全认证。
- 失败要保留BLOCKED、PARTIAL、UNKNOWN、UNCERTAIN或CANCELED语义。
- 测试还要断言调用次数、状态快照、审计关联和未启动下一步。

## {n}.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 合同 | {JAVA[day][0]} | {JAVA[day][1]} |
| 精确集合 | tuple/frozenset/dict | List.copyOf/Set.of/EnumMap |
| 失败关闭 | ContractError | 领域异常 |
| 不等价 | 注解不自动做运行时校验 | {JAVA[day][2]} |

## {n}.5 动手实验

{("1. **正常/边界实验：** （只读核对） 只读打开具名测试、已有raw与报告，逐项记录subject、命令、exit code、路径和SHA；不编辑、不安装、不补测。" + chr(10) + "2. **破坏实验：** （纸面故障演练） 在纸面把一项改成重复名、低等级或错误hash，写出应出现的稳定reason；不运行破坏实验，到90分钟停止。" if day==7 else "1. **正常/边界实验：** 在临时副本只运行上面的具名测试；若无具名映射则先写红测，不把全量绿灯当覆盖。保存环境、命令、退出码、tests/failure/error/skip与raw。" + chr(10) + "2. **破坏实验：** 只在临时副本取反或后移第一个fail-closed条件；对应负测必须红且外部调用为0。恢复后用git diff --exit-code或SHA清单确认原参考目录不变。")}
"""

def quick(day,us):
 rs="\n".join(f"| {i} | {u.title} | {u.risk} |" for i,u in enumerate(us,1))
 return f"""
# 速查卡：W12-D{day:02d} {TITLES[day]}

## 1. 最诚实的证据状态

{BT*3}text
full=135/135 M/E1; isolated=134/134 M/E1 after one path exclusion
static=74 files/0 errors S; demo=E1/dispatch=false
GateB=pending 0/12; Phase5=partial/P; VLM P1=NO_GO
learner=P/N
{BT*3}

## 2. 核心风险与实现映射

| 单元 | 合同 | 首要风险 |
|---:|---|---|
{rs}

## 3. 五条铁律

1. 先校验身份、类型、时间、哈希和状态，再调用外部依赖。
2. timeout不等于撤销；UNKNOWN不自动重发；视觉不授权机器人运动。
3. PASSED绑定精确条目、最低等级、真实文件和SHA。
4. Fake/Mock/fixture只算M/E1；缺raw保持P。
5. 失败保留raw、稳定终态和零额外副作用，不用skip变绿。

{QUICK_SCOPE.get(day,"")}

## 4. 常见错误

- 把135项离线测试写成真实ONNX、ROS、相机、边缘或安全认证。
- 把checker、语法、文件存在或脚本名当运行证据。
- 把PARTIAL、PENDING、UNKNOWN、UNCERTAIN四舍五入成PASS。
- 负测只看抛错，不看调用、状态和下一步。

## 5. 关键命令

{BT*3}bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_static.py
PYTHONDONTWRITEBYTECODE=1 python3 demo.py
{BT*3}

## 6. 技术英语

> The reference suite passed 135 offline tests, but this is E1 evidence only. The real runtime path remains pending. Visual inference never authorizes robot motion.

oEmbed可用不等于本地播放、字幕理解或口述通过；无音频raw时为P/N。

## 7. 导师追问

1. 最危险的证据升级是什么？
2. 哪个守卫必须先于副作用？
3. 删除守卫后哪个负测应红？
4. 为什么135/135不能让Gate B通过？
5. Java哪里最不等价？
6. 如何证明失败后无下一步？

## 8. 尚未证明

{BOUND[day]}

D07到90分钟必须停止；D01～D06先留独立raw再看参考，不靠加班扩大范围。
"""

def build(day):
 us=load(day); rules="60～90分钟只读，禁止安装、补作业和重构，到点停止" if day==7 else "先关闭AI独立实现60～90分钟；全天关闭AI合计180分钟；raw与review分离"
 h=f"""# W12_D{day:02d} 导师逐单元指导版（Java工程背景 × 大白话 × fresh实测对账）

> **配套文档**：W12_D{day:02d}主题文档、三向迁移版、英语任务卡、W12终审、Phase5参考工程
> **指导方式**：证据先行；风险倒推；简单→中等→困难；逐行解释；故障教学；Java迁移
> **学员画像**：Java工程师，迁移到Python/C++、ROS 2、边缘推理、可靠性和工业安全
> **硬性规则**：{rules}；Fallback、Fixture或静态结果不得冒充真实运行
> **今日主题**：{TITLES[day]}
"""
 return h+intro(day)+"".join(one(day,i,u) for i,u in enumerate(us,1))+quick(day,us)

for d in range(1,8):
 doc=build(d); p=ROOT/f"W12_D{d:02d}_agent_draft.md"; p.write_text(doc,encoding="utf-8")
 print(p.name,len(doc.encode()),sha256(doc.encode()).hexdigest())
