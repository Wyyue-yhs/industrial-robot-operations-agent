from pathlib import Path
import re

path=Path("/home/yhs/study/industrial-robot-operations-agent/.w12_review/generate_w12.py")
text=path.read_text(encoding="utf-8")
R={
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
(5,4):"""def d05_u04_inspection(row):
    expected = ('schema_version','observation_id','mission_id','station_id','captured_at','label','confidence','evidence_ref','untrusted_text_detected','model_source')
    if tuple(row) != expected:
        raise ValueError('Phase4 field order drift')
    if not row['observation_id'] or not row['mission_id']:
        raise ValueError('identity missing')
    if not isinstance(row['untrusted_text_detected'], bool):
        raise TypeError('untrusted_text_detected must be bool')
    return 'VALID'""",
(5,9):"""def d05_u09_vlm_gate(assessment):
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
    evidence_fields = {'evidence_id','subject','command','exit_code','raw_sha256','verified'}
    for name in ('runtime','prompt_injection','model_conflict'):
        row = assessment[name]
        if not isinstance(row, dict) or set(row) != evidence_fields:
            reasons.append(name + '_evidence_shape')
        elif row['verified'] is not True or row['exit_code'] != 0 or len(row['raw_sha256']) != 64:
            reasons.append(name + '_evidence_unverified')
    tools = assessment['tool_names']
    if not isinstance(tools, (set, frozenset, tuple, list)) or not set(tools) <= {'describe_observation'}:
        reasons.append('authoritative_tool_present')
    return {'decision':'GO_NON_AUTHORITATIVE' if not reasons else 'NO_GO','reasons':tuple(reasons)}""",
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
(6,7):"""def d06_u07_gate_b(items, requirements, evidence_root_hashes, report):
    reasons = []
    if not isinstance(items, (tuple, list)) or len(items) != 12:
        reasons.append('item_count')
        items = ()
    names = [row.get('name') for row in items if isinstance(row, dict)]
    if len(names) != len(set(names)) or set(names) != set(requirements):
        reasons.append('item_identity')
    item_fields = {'name','status','evidence_level','evidence','detail'}
    ref_fields = {'path','sha256'}
    order = {'E0':0,'E1':1,'E2':2,'E3':3,'E4':4,'E5':5}
    for row in items:
        if set(row) != item_fields:
            reasons.append('item_shape')
            continue
        name = row['name']
        if row['status'] != 'PASSED' or not row['detail']:
            reasons.append(name + ':not_passed')
        if order.get(row['evidence_level'],-1) < order.get(requirements[name],99):
            reasons.append(name + ':level')
        if not isinstance(row['evidence'], (tuple, list)) or not row['evidence']:
            reasons.append(name + ':evidence_missing')
            continue
        for ref in row['evidence']:
            if set(ref) != ref_fields or not ref['path'] or '..' in ref['path'].split('/'):
                reasons.append(name + ':reference_shape')
            elif len(ref['sha256']) != 64 or evidence_root_hashes.get(ref['path']) != ref['sha256']:
                reasons.append(name + ':reference_unverified')
    report_fields = {'schema_version','gate','status','passed','total','items','gaps'}
    if not isinstance(report, dict) or set(report) != report_fields:
        reasons.append('report_shape')
    elif report['status'] != 'PASSED' or report['passed'] != 12 or report['total'] != 12 or report['gaps']:
        reasons.append('report_not_passed')
    elif len(report['items']) != len(items):
        reasons.append('report_items_mismatch')
    return {'status':'PASSED' if not reasons else 'INVALID_OR_PARTIAL','reasons':tuple(reasons)}""",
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
(7,8):"""def d07_u08_gate_b_review(items, requirements, evidence_root_hashes, report):
    reasons = []
    if not isinstance(items, (tuple, list)) or len(items) != 12:
        reasons.append('item_count')
        items = ()
    names = [row.get('name') for row in items if isinstance(row, dict)]
    if len(names) != len(set(names)) or set(names) != set(requirements):
        reasons.append('item_identity')
    order = {'E0':0,'E1':1,'E2':2,'E3':3,'E4':4,'E5':5}
    for row in items:
        if set(row) != {'name','status','evidence_level','evidence','detail'}:
            reasons.append('item_shape')
            continue
        name = row['name']
        if row['status'] != 'PASSED' or not row['evidence']:
            reasons.append(name + ':not_passed')
        if order.get(row['evidence_level'],-1) < order.get(requirements[name],99):
            reasons.append(name + ':level')
        for ref in row['evidence']:
            if set(ref) != {'path','sha256'} or evidence_root_hashes.get(ref['path']) != ref['sha256']:
                reasons.append(name + ':reference_unverified')
    if not isinstance(report, dict) or report.get('status') != 'PASSED' or report.get('passed') != 12 or report.get('total') != 12:
        reasons.append('report_not_passed')
    elif len(report.get('items',())) != len(items) or report.get('gaps'):
        reasons.append('report_items_mismatch')
    return {'review':'READ_ONLY','status':'PASSED' if not reasons else 'PENDING_OR_INVALID','reasons':tuple(reasons)}"""
}
for key,source in R.items():
 pattern=re.compile(r"\("+re.escape(",".join(map(str,key)))+r'\):""".*?""",',re.S)
 replacement=f'({key[0]},{key[1]}):"""{source}""",'
 text,count=pattern.subn(lambda match,replacement=replacement:replacement,text,count=1)
 if count!=1: raise RuntimeError((key,count))
path.write_text(text,encoding="utf-8")
