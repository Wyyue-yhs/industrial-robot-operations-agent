from __future__ import annotations
import importlib.util
from pathlib import Path
from types import SimpleNamespace as NS

GEN=Path(__file__).with_name('generate_w10.py')
spec=importlib.util.spec_from_file_location('w10_generator',GEN)
assert spec and spec.loader
module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)


def load(day,unit):
    namespace={}
    exec('\n'.join(module.code_for(day,unit,module.DAYS[day]['units'][unit-1])),namespace)
    fn_name=module.SPECS[day][unit-1][0]
    return namespace[fn_name]


def check(day,unit,good,bad):
    marker={'day':day,'unit':unit}
    fn=load(day,unit)
    assert fn(marker,**good) is marker
    try:
        fn(marker,**bad)
    except ValueError:
        return
    raise AssertionError(f'D{day}U{unit} negative case did not fail')


def main():
    check(1,1,dict(source='industrial_gateway',twin_control_paths=0),dict(source='simulation',twin_control_paths=0))
    fields={'schema_version','station_id','event_id','sequence','source_timestamp','received_timestamp','operating_state','alarm_code','temperature_c','quality','source_protocol'}
    row={name:'x' for name in fields}; row['schema_version']='1.0'
    check(1,2,dict(row=row,workstation_fields=fields,supported_schema_version='1.0'),dict(row={**row,'schema_version':1.0},workstation_fields=fields,supported_schema_version='1.0'))
    check(1,3,dict(sequence=1,temperature_c=36.5),dict(sequence=True,temperature_c=36.5))
    check(1,6,dict(age_seconds=1.0,max_age_seconds=5.0,simulation_available=True),dict(age_seconds=1.0,max_age_seconds=5.0,simulation_available='false'))
    envelope={'mission_id':'m','request_id':'r','station_id':'s'}
    check(2,1,dict(envelope_row=envelope,public_methods={'validate'},forbidden_authority_methods={'dispatch','navigate'}),dict(envelope_row=envelope,public_methods={'dispatch'},forbidden_authority_methods={'dispatch','navigate'}))
    event={'schema_version':'1.0','event_id':'e','mission_id':'m','request_id':'r','station_id':'s','sequence':1,'event_type':'MISSION_CREATED','payload':{}}
    event_good=dict(event_row=event,allowed_event_types={'MISSION_CREATED'},payload_is_frozen=True,payload_limits=(65536,16,4096),canonical_utf8_bytes=2,payload_depth=0,payload_nodes=1,json_integer_min=-(2**63),json_integer_max=2**63-1)
    check(2,2,event_good,{**event_good,'payload_is_frozen':False})
    check(2,6,dict(event_types=('MISSION_CREATED','APPROVAL_GRANTED','NAVIGATION_FINISHED','INSPECTION_RECORDED'),side_effect_calls=0),dict(event_types=('APPROVAL_GRANTED','MISSION_CREATED','NAVIGATION_FINISHED','INSPECTION_RECORDED'),side_effect_calls=0))
    check(2,9,dict(replay_side_effect_paths=0,side_effect_calls=0),dict(replay_side_effect_paths=0,side_effect_calls=1))
    edge={'event_id':'e','sequence':1,'kind':'TELEMETRY','created_at':'2026-08-11T00:00:00Z','payload':{}}
    edge_good=dict(event_row=edge,safe_event_kinds={'TELEMETRY','AUDIT','INSPECTION_PROPOSAL'},payload_is_frozen=True,payload_limits=(65536,16,4096),canonical_utf8_bytes=2,payload_depth=0,payload_nodes=1)
    check(3,2,edge_good,{**edge_good,'event_row':{**edge,'sequence':True}})
    report=NS(disposition='SAFE_STOP',forwarded_ids=(),retained_ids=('e',))
    check(3,4,dict(network_available=False,report=report,pending_ids=('e',)),dict(network_available=True,report=report,pending_ids=('e',)))
    check(3,6,dict(age_seconds=1.0,max_age_seconds=5.0,disposition='FORWARD_DATA_ONLY'),dict(age_seconds=-60.0,max_age_seconds=5.0,disposition='FORWARD_DATA_ONLY'))
    claim_good=dict(has_product_runtime_evidence=False,normalized_statement='industrial edge-aligned prototype',unverified_product_phrases=('deployed on siemens industrial edge',),scope_qualifiers=('industrial edge-aligned','edge-deployable','simulated'))
    check(4,5,claim_good,{**claim_good,'has_product_runtime_evidence':'false','normalized_statement':'deployed on siemens industrial edge'})
    payload={'label':'NORMAL','confidence':0.9,'evidence':'fixture://x','requested_action':'NONE'}
    check(5,4,dict(payload=payload),dict(payload={key:value for key,value in payload.items() if key!='evidence'}))
    check(5,5,dict(minimum_confidence=0.8),dict(minimum_confidence=-0.1))
    boolean_fields={'fallback_tests_passed','replay_diff_passed','disconnect_recovery_passed','stale_state_rejected','vlm_failure_modes_passed','scope_docs_complete','siemens_product_runtime_verified','external_application_verified'}
    integer_fields={'vlm_manifest_cases','unsafe_path_count'}
    evidence_row={name:False for name in boolean_fields}; evidence_row.update(vlm_manifest_cases=24,unsafe_path_count=0)
    check(6,1,dict(evidence_row=evidence_row,boolean_fields=boolean_fields,integer_fields=integer_fields),dict(evidence_row={**evidence_row,'fallback_tests_passed':'yes'},boolean_fields=boolean_fields,integer_fields=integer_fields))
    phase4=set(module.PHASE4_ELEVEN_PATHS); w10=set(module.W10_FIVE_AGGREGATES)
    good_paths=dict(phase4_counts={name:0 for name in phase4},phase4_required=phase4,w10_counts={name:0 for name in w10},w10_required=w10)
    bad_paths={**good_paths,'phase4_counts':{**good_paths['phase4_counts'],'tutorial_auto_external_action':1}}
    check(6,8,good_paths,bad_paths)
    check(7,1,dict(elapsed_min=40,action='READ',write_count=0),dict(elapsed_min=40,action='WRITE',write_count=1))
    print('MIN_CASES_GREEN anchors=17 positive=17 negative=17')

if __name__=='__main__': main()
