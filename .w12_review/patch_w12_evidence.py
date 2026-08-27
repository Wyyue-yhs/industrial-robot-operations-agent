from pathlib import Path
import re
path=Path("/home/yhs/study/industrial-robot-operations-agent/.w12_review/generate_w12.py")
text=path.read_text(encoding="utf-8")
R={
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
    return {'review':'READ_ONLY','status':'REVIEWED' if not reasons else 'P','reasons':tuple(reasons)}"""
}
for key,source in R.items():
 pattern=re.compile(r"\("+re.escape(",".join(map(str,key)))+r'\):""".*?""",',re.S)
 replacement=f'({key[0]},{key[1]}):"""{source}""",'
 text,count=pattern.subn(lambda m,replacement=replacement:replacement,text,count=1)
 if count!=1: raise RuntimeError((key,count))
path.write_text(text,encoding="utf-8")
