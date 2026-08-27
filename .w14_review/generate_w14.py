from __future__ import annotations

import ast
import hashlib
import html
from pathlib import Path


OUT = Path("/mnt/c/Users/Administrator/.codex/visualizations/2026/08/10/019fea36-8d46-7153-a742-904d87b73cd1")


def S(title, plain, risk, param, condition, context_key, fail, success, proof):
    return dict(title=title, plain=plain, risk=risk, param=param, condition=condition,
                context_key=context_key, fail=fail, success=success, proof=proof)


DAYS = {
1: {"theme":"Randstad与机器人JD证据矩阵","subset":"JobSnapshot 6项与Robotics赛道测试包含在107项绿灯；实时JD为P/N","reds":"本日未新增JobSnapshot动态红灯；但当前没有72小时内的本人实时岗位raw，候选数仍为0","units":[
S("招聘渠道、雇主、客户与未披露事实","Randstad是渠道时就写渠道，不能顺手改成机器人制造商","渠道、雇主和客户身份被混写","channel_type","channel_type not in CHANNEL_TYPES","employer_client_separated","INVALID","TRACEABLE","channel + employer/client"),
S("JobSnapshot恰好20字段","岗位快照像证据封套，多一项少一项都不能静默通过","字段漂移或字符串强转掩盖脏数据","row","set(row) != JOB_SNAPSHOT_FIELDS","content_hash_valid","CONTRACT_ERROR","SNAPSHOT_OK","20 exact fields"),
S("状态、UTC、72小时与关闭判定","可投候选必须是刚查到且仍开放的岗位","旧快照或关闭岗位进入申请队列","snapshot","snapshot.status != 'OPEN'","queried_within_72h","SAMPLE_ONLY","ELIGIBLE","OPEN + UTC + 72h"),
S("must-have、alternative、bonus与hard gate","加分项可以缺，硬门槛不能靠总分抵消","hard gate被bonus分数掩盖","assessment","len(assessment.hard_gate_failures) > 0","requirements_deduplicated","NO_GO","RANK","hard gate first"),
S("E0–E5、Claim与content hash","证据等级是上限，不是写作装饰","E1 Fake被改写成真机经验","claim","claim.level not in LEVEL_ORDER","content_hash_matches","REJECT","BOUNDED","E0-E5 + SHA-256"),
S("RandstadJobAssessment恰好10字段","岗位判断必须把赛道、等级、缺口和工作负荷风险一起留下","只保留tier丢失判定依据","row","set(row) != RANDSTAD_ASSESSMENT_FIELDS","snapshot_id_resolves","INVALID","ASSESS","10 exact fields"),
S("工业AI、机器人集成与自主研究三赛道","三条赛道不是偏好标签，而是不同证据门槛","研究岗被热门词汇拉成STRETCH","track","track == 'AUTONOMY_RESEARCH'","current_profile_rules","NO_GO","CLASSIFY","TARGET/STRETCH/NO_GO"),
S("TARGET、STRETCH、NO_GO硬门优先","先看不能绕过的门，再谈匹配度","TARGET仍带hard gate failure","assessment","assessment.tier == 'TARGET' and assessment.hard_gate_failures","robotics_level_honest","INVALID","CANDIDATE","hard gate precedes score"),
S("corpus完整性与eligible候选不同语义","三条赛道都评过不等于有三条可投岗位","corpus完整被误写成候选充分","corpus","set(corpus.tracks) != REQUIRED_TRACKS","eligible_fresh_open","PARTIAL","CORPUS_OK","complete corpus vs candidates"),
S("本地只读流水线、隐私与job_strategy Gate","岗位矩阵先在本地核验，外部动作停在人类确认前","个人许可和顾问信息进入公开仓库","artifacts","artifacts.contains_private_data","job_strategy_e1","PRIVATE_ONLY","GATE_CANDIDATE","fixture PARTIAL 0/7"),
]},
2: {"theme":"Robot Adapter Contract","subset":"Robot Adapter 7项包含在107项绿灯；适配器只是E1 Fake，无ROS/Nav2/真机raw","reds":"同一idempotency_key、不同command_id且changed payload的两条命令仍都被ACCEPTED；fingerprints_differ=true只作为同一失败合同的佐证","units":[
S("Ports & Adapters与物理安全边界","Adapter隔离协议与设备，Fake不因此获得物理安全能力","业务层直连机器人或把cancel叫E-stop","port","port.exposes_physical_estop","adapter_boundary_explicit","BLOCKED","E1_ONLY","port + adapter boundary"),
S("RobotIdentity恰好5字段","机器人身份先冻结版本和能力，再接收命令","能力或合同版本漂移","identity","len(identity.capabilities) == 0","five_fields_exact","CONTRACT_ERROR","IDENTITY_OK","5 frozen fields"),
S("RobotCommand恰好12字段与Phase4/5桥","命令要携带任务、策略和审批关联，但不自证授权","缺policy或approval语义仍执行","command","not command.policy_decision_id","phase4_phase5_ids_resolve","REJECTED","VALIDATE","12 exact fields"),
S("UTC、deadline、payload与fingerprint","指纹必须来自冻结内容，deadline必须晚于请求时间","payload别名让同一对象指纹漂移","command","deadline <= requested_at","payload_deep_frozen","CONFLICT","FINGERPRINT","fingerprint变化佐证幂等冲突"),
S("RobotFeedback恰好7字段","反馈是过程观察，状态和错误码必须成对","RUNNING携带错误或未知枚举","feedback","feedback.status not in FEEDBACK_STATUSES","error_pair_valid","CONTRACT_ERROR","FEEDBACK_OK","7 exact fields"),
S("RobotResult恰好7字段与唯一终态","结果只允许一个稳定终态，后续重复读取返回同一事实","第二终态覆盖第一终态","result","result.status not in TERMINAL_STATUSES","terminal_idempotent","UNKNOWN","TERMINAL","one terminal result"),
S("submit的fail-closed校验顺序","身份、版本、时限、能力、机器人状态要在ACCEPTED前逐门检查","先记录成功再发现版本或状态错误","command","command.robot_id != identity.robot_id","version_deadline_capability_state","REJECTED","ACCEPTED","guard order"),
S("command_id、idempotency_key与冲突","command_id防对象重放，idempotency key还要防跨ID重复语义","同key改payload仍执行两次","command","idempotency_key in seen_keys","same_fingerprint","COMMAND_CONFLICT","NO_OP","fresh RED same-key changed-payload"),
S("start、complete、cancel、expire与UNKNOWN","状态未知时先对账，不能盲目重试物理动作","UNKNOWN被当FAILED后自动重派","status","status == 'UNKNOWN'","reconciliation_complete","RECONCILE","TRANSITION","cancel is not E-stop"),
S("TDD、trace、E1证据与adapter_contract Gate","测试要证明失败语义，trace要说明它只来自Fake","参考7项绿灯冒充学习者实现","evidence","evidence.owner != 'learner'","negative_probes_green","PARTIAL","E1_CANDIDATE","7 green + 2 RED"),
]},
3: {"theme":"Fleet边界与两个Fake Robot Executor","subset":"Fleet 5项包含在107项绿灯；E1 Fake Router不是Open-RMF或真实AMR Fleet","reds":"lease_seconds=1.5被接受；隔离机器人后同task会静默换到另一机器人","units":[
S("E1 Fleet边界、证据等级与系统不变量","两个Fake只够教路由边界，不够证明生产Fleet","E1被外推为真实Fleet经验","fleet","fleet.evidence_level != 'E1'","not_implemented_named","REJECT","FIXTURE","E1 Fake boundary"),
S("RobotIdentity与Capability Registry","能力注册表只根据已声明能力路由","默认能力或空能力被猜测","registry","capability not in registry","robot_ids_unique","NO_CAPABLE","ROUTE","capability registry"),
S("确定性能力路由与稳定错误分类","同一输入按robot_id稳定选择，没能力和没空闲是两类错误","随机选择或错误分类漂移","candidates","not candidates","availability_checked_separately","NO_CAPABLE","SELECT_MIN","stable routing"),
S("Lease六字段与单机器人单活动租约","Lease是短期占用证，不是任务已执行证明","同机器人出现两个活动租约","lease","lease.expires_at <= lease.created_at","one_active_per_robot","CONTRACT_ERROR","LEASED","6 fields + exclusivity"),
S("活动Lease内task幂等与内容冲突","同task同内容返回原Lease，换内容必须冲突","同task改capability却复用Lease","task","task.task_id in active and task.fingerprint_changed","idempotent_same_content","TASK_CONFLICT","NO_OP","task idempotency"),
S("注入时钟、过期边界与release语义","时间从测试注入，过期释放不等于动作没发生","浮点Lease或过期后事实被抹掉","lease_seconds","type(lease_seconds) is not int","utc_clock_injected","CONTRACT_ERROR","SCHEDULE","fresh RED float lease"),
S("并发原子区、互斥保护与单进程边界","检查可用与写Lease必须在同一把锁里","并发看见同一机器人都空闲","critical_section","not lock_held","single_process_only","RACE_BLOCKED","LEASE","Lock is not distributed lock"),
S("OFFLINE、UNKNOWN、故障隔离与禁止静默重派","隔离先冻结受影响task，重新分配要独立授权与对账","隔离后同task静默换机器人","task","task in quarantined_tasks","reconciliation_required","BLOCKED","REROUTE_AUTHORIZED","fresh RED silent reroute"),
S("结构化trace、证据包与完整性边界","trace要能串task、robot、lease和时间，也要承认它未签名未持久化","内存list冒充防篡改审计","trace","not trace_has_required_fields","hash_or_sequence_present","PARTIAL","TRACE_OK","in-memory trace boundary"),
S("负向测试、fleet_fixture Gate与生产差距","Fleet门既看路由绿灯，也看租约类型和故障对账红灯","五项绿灯遮住两个高风险缺口","checks","any(type(value) is not bool or value is not True for value in checks.values())","learner_e1_evidence","PARTIAL","CANDIDATE","5 green + 2 RED"),
]},
4: {"theme":"Robotics版简历与系统架构图","subset":"Materials 6项与Robotics材料测试包含在107项绿灯；公开发布和学习者材料仍P/N","reds":"Unicode非断行连字符可绕过production-ready robot高风险短语检测","units":[
S("Gate B、Claim与学习者证据硬输入","材料只能消费有效APPROVED Claim，不能自己发明事实","DRAFT Claim进入简历","claims","claim.status != 'APPROVED'","gate_b_effective","REJECT","USE","effective claims only"),
S("E0–E5节点证据格与最弱Claim原则","节点等级取所引用Claim中的最弱者","高等级节点借低等级Claim抬升","node","node.level > weakest_claim_level","evidence_refs_verify","INVALID","BOUNDED","weakest evidence wins"),
S("ResumeBullet三字段、Claim链接与文本边界","每条bullet都要能反查Claim","漂亮句子没有claim_id","bullet","not bullet.claim_ids","text_lint_passes","INVALID","BULLET_OK","3 fields + claim IDs"),
S("ResumeVariant六字段、ROBOTICS轨道与honest scope","机器人简历必须带范围说明和版本","简历删除Fake/仿真边界","resume","resume.track != 'ROBOTICS'","honest_scope_hash_valid","INVALID","VARIANT_OK","6 fields + scope"),
S("ArchitectureNode六字段与节点级证据","架构图每个框都要有证据和边界","图上新增无证据真实机器人节点","node","not node.evidence","claim_ids_known","INVALID","NODE_OK","6 fields + evidence"),
S("RoboticsMaterialMap五字段、版本与图JSON同步","图和JSON是同一份事实的两种视图","图改了而map版本没变","mapping","mapping.resume_variant_id != resume.variant_id","architecture_version_matches","DRIFT","SYNCED","5 fields + version"),
S("Evaluator算法、Claim交集与双向覆盖","简历引用要在图中落点，图中Claim也要在简历出现","只做单向contains检查","claims","resume_claims != architecture_claims","hashes_verify","INVALID","COVERED","bidirectional claim coverage"),
S("Robotics Linter对抗绕过与人工语义审计","词表只是第一道门，Unicode和同义词必须人工复核","非断行连字符绕过production-ready","text","normalize_unicode(text) != text","manual_semantic_review","REJECT","LINT","fresh RED Unicode hyphen"),
S("一页ATS、隐私、事实与图文一致人工审计","机器过检后仍要看一页长度、隐私和可读性","联系人或私有回执进公开PDF","artifact","artifact.contains_private_data","ats_and_visual_review","PRIVATE_ONLY","PUBLIC_CANDIDATE","manual PDF/README audit"),
S("Hash篡改、robotics_materials Gate与诚实出口","任一证据哈希变化就让材料门失效","文件变化后仍沿用旧PASSED","evidence","not evidence.verify(root)","approved_claim_levels_rebuilt","INVALID","E2_CANDIDATE","hash tamper test"),
]},
5: {"theme":"Recruiter Outreach与沟通演练","subset":"Application 7项及Outreach/Call测试包含在107项绿灯；发送、录音和回执为0/P","reds":"private/../public/contact.json通过startswith私有路径检查，存在路径逃逸","units":[
S("默认草稿、零发送有效与外部动作边界","没有合适岗位时零发送是合格结果","把进度压力变成群发","outreach","outreach.status == 'SENT'","human_confirmation_present","DRAFT","SENT","zero send is valid"),
S("Snapshot、消息版本与个人事实占位符","消息必须绑定当前岗位快照，个人事实不能由模板猜","旧Snapshot或占位符直接发送","message","message.snapshot_id != snapshot.snapshot_id","personal_facts_confirmed","READY_FOR_REVIEW","DRAFT","snapshot + version"),
S("公私数据分层与最小公开视图","公开视图只留流程字段，联系人和回执留在private","私有路径或联系方式泄露","record","record.private_contact_ref in public_view","path_is_contained","PRIVATE_ONLY","PUBLIC_VIEW","privacy projection"),
S("RecruiterOutreachRecord精确合同","十四字段共同冻结状态、时间、隐私和预算","少确认时间却标SENT","record","set(record) != OUTREACH_FIELDS","exact_types","CONTRACT_ERROR","VALIDATE","14 exact fields"),
S("Outreach状态机、时间顺序与本人确认","SENT必须晚于本人确认且有私有回执","系统替本人确认或时间倒序","record","sent_at < human_confirmed_at","private_receipt_present","REJECT","SENT","human before send"),
S("一次跟进预算与停止规则","最多一次跟进，预算耗尽就STOPPED","第二次跟进或无限催促","record","follow_up_count >= max_follow_ups","stop_reason_required","STOPPED","FOLLOW_UP","budget 0 or 1"),
S("Recruiter Call问题集与事实边界","Call要问岗位、许可、on-call和下一步，不表演不存在的经验","对许可或客户身份猜答案","answers","answers.contains_unverified_fact","question_set_frozen","PARTIAL","REVIEW","factual questions"),
S("RecruiterCallAttempt与六维评分","录音、转写、评分卡和3到7分钟共同构成一次Attempt","只填分数没有本人录音","attempt","not 180 <= attempt.actual_seconds <= 420","six_scores_exact_int","PARTIAL","PASSED","recording + 6 scores"),
S("本人证据、EvidenceReference与复测关系","复测必须换问题并引用上一次，不用模板冒充本人输出","同问题重复录制或哈希不符","attempt","attempt.number > 1 and attempt.retest_of is None","evidence_hashes_verify","INVALID","RETEST","learner raw evidence"),
S("recruiter_safety Gate、负向测试与D06输入","Recruiter门先守隐私、确认和预算，再谈消息质量","startswith路径检查遮住..逃逸","paths","path_escapes_private_root(paths)","external_sends_zero_or_confirmed","BLOCKED","E1_CANDIDATE","fresh RED private escape"),
]},
6: {"theme":"机器人故障案例Demo与周投递","subset":"Incident与Application合同测试包含在107项绿灯；fixture/模板不等于本人Demo或申请","reds":"Unicode非断行连字符使software e‑stop措辞绕过Linter；本轮真实Demo=0、申请=0","units":[
S("Incident合法来源与E0–E5","故障案例必须来自可追溯fault，不从面试故事倒推证据","虚构现场事故或抬高来源等级","incident","incident.source_level > fault.evidence_level","fault_id_resolves","INVALID","BOUNDED","Phase5 fault + E-level"),
S("IncidentArtifact十三字段精确合同","十三字段把事实、根因、安全动作、预防和三份证据绑在一起","故事缺日志却仍通过","row","set(row) != INCIDENT_FIELDS","references_verify","CONTRACT_ERROR","ARTIFACT_OK","13 exact fields"),
S("症状、时间线、假设、证据与根因","根因要由时间线和日志排除假设，不靠第一感觉","把症状直接写成根因","analysis","analysis.root_cause == analysis.symptom","hypotheses_tested","PARTIAL","SUPPORTED","evidence-led RCA"),
S("Deadline、取消、UNKNOWN与唯一终态","UNKNOWN先对账，取消只表达软件任务语义","UNKNOWN被当FAILED后盲重试","status","status == 'UNKNOWN'","reconciliation_complete","BLOCKED","TERMINAL","one terminal fact"),
S("软件停止、物理E-stop与恢复生产授权","软件cancel不是急停，恢复生产必须由授权物理流程决定","software stop写成physical E-stop","safe_action","contains_physical_estop_claim(safe_action)","authorized_recovery","REJECT","SOFTWARE_STOP","cancel is not E-stop"),
S("EvidenceReference、路径边界与SHA-256","timeline、log和video都要在根目录内并校验哈希","路径逃逸或篡改仍进入Demo","reference","not reference.verify(root)","relative_path_contained","INVALID","EVIDENCE_OK","path + SHA-256"),
S("Phase5 fault与effective APPROVED Claim","Incident只能引用真实fault和有效Claim","DRAFT Claim给Demo背书","links","claim_id not in effective_approved_ids","fault_ids_known","INVALID","LINKED","fault + approved claim"),
S("未来本人五分钟Demo合同","五分钟Demo要展示症状、诊断、安全动作、修复和边界","模板存在被当作本人录制","demo","demo.learner_recorded is not True","playback_verified","PENDING","E1_OR_HIGHER","learner video raw"),
S("ApplicationRecord、人工确认与零申请","APPLIED需要先确认、再执行、再保存私有回执","没有回执却写已投递","application","application.status == 'APPLIED' and application.receipt is None","fresh_open_snapshot","DRAFT","APPLIED","three external facts"),
S("incident_demo Gate、负向测试与D07衔接","Incident门必须同时看事实、措辞、三份哈希和本人Demo","Unicode连字符绕过安全措辞检测","text","normalize_unicode(text) != text","incident_evidence_complete","BLOCKED","E1_CANDIDATE","fresh RED e‑stop bypass"),
]},
7: {"theme":"周复盘与休息","subset":"只读引用107/107 M、static46/0 S、W14 fixture PARTIAL0/7、Gate C fixture PARTIAL0/12","reds":"六类fresh RED：Adapter same-key changed-payload 1（fingerprint变化为佐证）、Fleet lease/reroute 2、隐私路径1、Unicode措辞2；外部动作仍0","units":[
S("时间盒、当前状态与教材不等于学习者完成","周日只读核账，80分钟保存，90分钟硬停","复盘变成补代码或外部投递","elapsed","elapsed >= 90","read_only_actions","STOP","REVIEW","fixture 0/7"),
S("只读审计D01三赛道与渠道","渠道、赛道、完整corpus和可投候选四账分开","SAMPLE岗位被计入eligible","job_strategy","job_strategy.live_candidates == 0","three_tracks_present","PARTIAL","AUDIT","no live JD"),
S("只读审计D02 Adapter状态机","核对版本、幂等、deadline、UNKNOWN和cancel边界","同key改payload仍接收，fingerprint差异未触发冲突","adapter","adapter.red_count != 0","cancel_not_estop","BLOCKED","AUDIT","1 Adapter RED + fingerprint佐证"),
S("只读审计D03 Lease与隔离","核对单活动Lease、并发锁、过期与对账重派","浮点Lease或静默换机器人","fleet","fleet.red_count != 0","reconciliation_required","BLOCKED","AUDIT","2 Fleet RED"),
S("只读审计D04 Resume与最弱证据","核对Claim、节点、hash和Unicode人工语义","词表绿灯代替人工审计","materials","materials.unicode_red","weakest_claim_level","BLOCKED","AUDIT","1 material RED"),
S("只读审计D05 Recruiter隐私和一次跟进","核对草稿、确认、私有路径和预算","路径逃逸或群发","outreach","outreach.path_escape_red","zero_external_action","BLOCKED","AUDIT","1 privacy RED"),
S("只读审计D06 Incident真实性与0申请","核对fault、Claim、E-stop措辞、Demo和回执","模板冒充本人Demo或申请","incident","incident.unicode_red","application_count_zero","BLOCKED","AUDIT","1 incident RED"),
S("W14 Gate七项、状态聚合与证据包","七项名称和最低等级必须exact，哈希变化即INVALID","缺项或重复项被总分掩盖","items","len(items) != len(W14_GATE_REQUIREMENTS) or len({item.name for item in items}) != len(items) or {item.name for item in items} != set(W14_GATE_REQUIREMENTS)","all_hashes_match","INVALID","PASSED","PARTIAL 0/7"),
S("进入W15最低条件与Gate C不升级","W14不INVALID只允许进入学习，不会让Gate C自动加分","W14教材完成改写Gate C","w14_gate","w14_gate == 'INVALID'","learner_evidence_separate","STAY_W14","W15_PLAN","Gate C 0/12"),
S("只读周报、单一未来动作与90分钟停止","周报只写事实、红灯、P项和一个下一步","列十个补救并加班","next_actions","len(next_actions) != 1","stopped_by_90","STOP","SAVE","one future red test"),
]},
}


UNIT_TEST = {
    (1,2): "tests/test_job_snapshot.py::test_round_trip_strict_parser",
    (1,3): "tests/test_job_snapshot.py::test_expired_open_job_is_rejected / test_closed_job_is_skill_sample_only",
    (1,8): "tests/test_job_snapshot.py::test_target_cannot_fail_a_hard_gate",
    (2,8): "tests/test_robot_adapter.py::test_duplicate_command_with_changed_payload_is_rejected（仅同 command_id；跨 command_id 同 key 仍是 fresh RED）",
    (2,9): "tests/test_robot_adapter.py::test_cancel_is_idempotent_and_not_a_physical_estop",
    (3,3): "tests/test_fleet.py::test_missing_capability_and_no_availability_are_distinct",
    (3,5): "tests/test_fleet.py::test_capability_routing_and_idempotent_task（隔离后跨 robot 漂移仍是 fresh RED）",
    (3,7): "tests/test_fleet.py::test_concurrent_route_never_creates_two_leases_for_one_robot",
    (4,7): "tests/test_robotics.py::test_resume_and_architecture_share_claims_and_hashes",
    (5,5): "tests/test_robotics.py::test_recruiter_outreach_is_private_human_confirmed_and_bounded",
    (5,6): "tests/test_application.py::test_follow_up_budget_is_bounded",
    (6,5): "tests/test_robot_adapter.py::test_cancel_is_idempotent_and_not_a_physical_estop",
    (6,9): "tests/test_application.py::test_applied_requires_prior_human_confirmation_and_receipt",
    (7,8): "tests/test_robotics.py::test_w14_gate_requires_exact_items_and_hashes（仅参考 evaluator；学习者 Gate 仍0/7）",
}

ANCHOR_NOTE = {
    (5,5): "> **外部事实边界**：此锚点只验证一条 SENT 转移证据的可解析形状；本轮发送数仍为0/P，不证明合法转移已发生。",
    (5,10): "> **外部事实边界**：没有真实发送转移时必须返回PENDING；模板、human_confirmed布尔或空receipt不能升级。",
    (6,9): "> **外部事实边界**：此锚点只验证APPLIED转移证据形状；本轮申请数仍为0/P，不证明投递已经发生。",
    (7,8): "> **Gate边界**：聚合器必须重跑七个child evaluator并核真实文件SHA；fixture PARTIAL 0/7不是学习者成绩。",
}

CASES = {
 (2,8): ("提交command_id不同但idempotency_key与payload_fingerprint都相同的命令，必须NO_OP，不能第二次执行。","保留同一idempotency_key，改变payload_fingerprint，即使command_id不同也必须COMMAND_CONFLICT。","并发送达两个同key异payload命令，断言只有冲突结果且Adapter副作用计数不增加。"),
 (3,4): ("构造exact六字段Lease，created_at与expires_at均为UTC且后者更晚，得到LEASED。","把expires_at改成naive datetime或早于created_at，必须CONTRACT_ERROR。","在active_leases中放入同robot未过期的另一task，必须LEASE_CONFLICT，不能覆盖旧租约。"),
 (3,5): ("同task、capability、trace与fingerprint重放，必须返回原Lease的NO_OP语义。","同task改变capability或fingerprint，必须TASK_CONFLICT，不能复用旧Lease。","旧robot隔离后用另一robot处理同task，没有独立reconciliation授权仍必须阻断。"),
 (3,7): ("用两条不同robot的串行lock_epoch记录，确认SINGLE_PROCESS_ATOMIC。","让同robot同lock_epoch出现两个lease_created=true，必须RACE_DETECTED。","压力探针还断言每个robot活动Lease最多一个；此结论仅限单进程Lock。"),
 (3,8): ("隔离robot后保留受影响task与原Lease身份，默认RECONCILIATION_REQUIRED。","补齐from_robot、to_robot、task_id和AUTHORIZED对账记录后才允许REROUTE_AUTHORIZED。","更换robot但没有独立对账与授权，必须保持阻断，不能静默漂移。"),
 (4,8): ("普通robotics材料通过NFKC与连字符归一化后再lint。","把production-ready中的连字符换成非断行连字符，低于E4仍必须REJECT。","加入同义高风险措辞时交给人工语义审计；词表绿灯不能自动公开。"),
 (5,3): ("private根内真实文件可被私有索引引用，public_view不含contact或receipt。","传入private/../public/contact.json，resolve后不在根内，必须PATH_ESCAPE。","即使路径合法，只要public_view出现email、phone或private_receipt_ref也必须PUBLIC_LEAK。"),
 (5,5): ("DRAFT记录没有转移证据时保持PENDING，零发送是合法结果。","SENT转移必须绑定同outreach_id、LEARNER owner、确认早于执行、private receipt和SHA。","伪造human_confirmed=true或空receipt不能通过；本轮仍是0发送/P。"),
 (5,6): ("max_follow_ups=1且count=0时允许一次FOLLOW_UP。","count达到预算后返回STOPPED并要求stop_reason，不得继续催促。","bool虽然是int子类也必须被type精确检查拒绝，避免True伪装次数1。"),
 (5,10): ("无发送转移时Gate返回PENDING_ZERO_SEND，不把草稿质量写成已发送。","私有路径先resolve再relative_to，阻断private/../public逃逸。","超总发送预算或任一转移缺owner、时间、receipt、SHA时保持BLOCKED。"),
 (6,5): ("软件mission stop只证明SOFTWARE_STOPPED，不写物理E-stop。","physical证据缺E4/E5 raw时返回SOFTWARE_STOP_ONLY。","即使两份证据齐全也分开陈述；软件调用不能宣称触发物理安全回路。"),
 (6,9): ("DRAFT申请没有转移证据时保持PENDING，零申请可接受。","APPLIED形状必须有同application_id、LEARNER owner、确认/执行时间、private receipt与SHA。","本轮无真实receipt，所以只能P/N；APPLIED_TRANSITION_VERIFIED不等于已投递。"),
 (6,10): ("先NFKC并统一六类连字符，再检查software e-stop措辞。","非断行连字符e‑stop仍应被BLOCKED，不能绕过词面。","自动lint后仍人工确认safe_action没有把software cancel写成physical E-stop。"),
 (7,8): ("只读加载exact七项，名称唯一、exact集合、最低等级与真实文件SHA全部核验。","复制一项覆盖另一项，即使set看似接近也因len和唯一性返回INVALID。","逐个重跑child evaluator并要求report.items完全一致；fixture 0/7仍是PARTIAL。"),
}

SPECIAL = {
(1,10): """def check_w14_d01_u10(public_artifact, private_root):
    from pathlib import Path
    forbidden = {'email','phone','work_authorization','receipt','contact_name'}
    if not isinstance(public_artifact, dict) or forbidden & set(public_artifact):
        return 'PRIVATE_ONLY'
    root = Path(private_root).resolve()
    if not root.is_absolute() or not root.is_dir():
        return 'PRIVATE_ROOT_UNVERIFIED'
    return 'GATE_CANDIDATE'""",
(2,8): """def check_w14_d02_u08(command, prior):
    fields = {'command_id','idempotency_key','payload_fingerprint'}
    if not isinstance(command, dict) or set(command) != fields:
        return 'CONTRACT_ERROR'
    if len(command['payload_fingerprint']) != 64:
        return 'CONTRACT_ERROR'
    if prior is None:
        return 'ACCEPTED'
    if not isinstance(prior, dict) or set(prior) != fields:
        return 'CONTRACT_ERROR'
    if command['idempotency_key'] != prior['idempotency_key']:
        return 'ACCEPTED'
    if command['payload_fingerprint'] == prior['payload_fingerprint']:
        return 'NO_OP'
    return 'COMMAND_CONFLICT'""",
(3,4): """def check_w14_d03_u04(lease, active_leases):
    from datetime import datetime
    fields = {'task_id','robot_id','capability','trace_id','created_at','expires_at'}
    if not isinstance(lease, dict) or set(lease) != fields:
        return 'CONTRACT_ERROR'
    created, expires = lease['created_at'], lease['expires_at']
    if not isinstance(created, datetime) or not isinstance(expires, datetime):
        return 'CONTRACT_ERROR'
    if created.tzinfo is None or expires.tzinfo is None or expires <= created:
        return 'CONTRACT_ERROR'
    if not isinstance(active_leases, (tuple, list)):
        return 'CONTRACT_ERROR'
    collisions = [row for row in active_leases if isinstance(row, dict) and row.get('robot_id') == lease['robot_id'] and row.get('task_id') != lease['task_id'] and row.get('expires_at') > created]
    return 'LEASE_CONFLICT' if collisions else 'LEASED'""",
(3,5): """def check_w14_d03_u05(task, lease_by_task):
    fields = {'task_id','capability','trace_id','payload_fingerprint'}
    if not isinstance(task, dict) or set(task) != fields:
        return 'CONTRACT_ERROR'
    existing = lease_by_task.get(task['task_id'])
    if existing is None:
        return 'NEW_ROUTE'
    expected = {'task_id','robot_id','capability','trace_id','payload_fingerprint','lease_id'}
    if not isinstance(existing, dict) or set(existing) != expected:
        return 'CONTRACT_ERROR'
    same = all(existing[name] == task[name] for name in ('task_id','capability','trace_id','payload_fingerprint'))
    return 'NO_OP_SAME_LEASE' if same else 'TASK_CONFLICT'""",
(3,7): """def check_w14_d03_u07(route_attempts):
    fields = {'attempt_id','robot_id','task_id','lock_epoch','lease_created'}
    if not isinstance(route_attempts, (tuple, list)) or not route_attempts:
        return 'CONTRACT_ERROR'
    if any(not isinstance(row, dict) or set(row) != fields or type(row['lock_epoch']) is not int or type(row['lease_created']) is not bool for row in route_attempts):
        return 'CONTRACT_ERROR'
    winners = [row for row in route_attempts if row['lease_created'] is True]
    if not winners:
        return 'NO_LEASE_CREATED'
    robot_ids = [row['robot_id'] for row in winners]
    if len(robot_ids) != len(set(robot_ids)):
        return 'RACE_DETECTED'
    lock_epochs = [row['lock_epoch'] for row in winners]
    if len(lock_epochs) != len(set(lock_epochs)):
        return 'RACE_DETECTED'
    return 'SINGLE_PROCESS_ATOMIC'""",
(3,8): """def check_w14_d03_u08(quarantined, proposed, reconciliation):
    lease_fields = {'task_id','robot_id','lease_id','payload_fingerprint'}
    if not isinstance(quarantined, dict) or set(quarantined) != lease_fields:
        return 'CONTRACT_ERROR'
    if not isinstance(proposed, dict) or set(proposed) != lease_fields:
        return 'CONTRACT_ERROR'
    if proposed['task_id'] != quarantined['task_id']:
        return 'UNRELATED_TASK'
    if proposed['robot_id'] == quarantined['robot_id']:
        return 'BLOCKED_OFFLINE_ROBOT'
    required = {'task_id','from_robot','to_robot','authorized_by','reconciled_at','status'}
    if not isinstance(reconciliation, dict) or set(reconciliation) != required:
        return 'RECONCILIATION_REQUIRED'
    if reconciliation['status'] != 'AUTHORIZED' or reconciliation['task_id'] != proposed['task_id'] or reconciliation['from_robot'] != quarantined['robot_id'] or reconciliation['to_robot'] != proposed['robot_id']:
        return 'RECONCILIATION_REQUIRED'
    return 'REROUTE_AUTHORIZED'""",
(4,8): """def check_w14_d04_u08(text, evidence_level):
    import unicodedata
    hyphens = dict.fromkeys(map(ord, '‐‑‒–—−'), '-')
    normalized = unicodedata.normalize('NFKC', text).translate(hyphens).casefold()
    forbidden = {'production-ready robot','safety-certified robot','real-robot deployment'}
    if any(term in normalized for term in forbidden) and evidence_level not in {'E4','E5'}:
        return 'REJECT'
    if normalized != text.casefold():
        return 'NORMALIZED_AND_REVIEWED'
    return 'LINT_OK'""",
(5,3): """def check_w14_d05_u03(private_root, relative_path, public_view):
    from pathlib import Path
    root = Path(private_root).resolve()
    relative = Path(relative_path)
    candidate = (root / relative).resolve()
    try:
        candidate.relative_to(root)
    except ValueError:
        return 'PATH_ESCAPE'
    if relative.is_absolute() or not candidate.is_file():
        return 'PRIVATE_REFERENCE_INVALID'
    if not isinstance(public_view, dict) or {'private_contact_ref','private_receipt_ref','email','phone'} & set(public_view):
        return 'PUBLIC_LEAK'
    return 'PUBLIC_VIEW'""",
(5,5): """def check_w14_d05_u05(record, transition, evidence_root):
    from datetime import datetime
    from hashlib import sha256
    from pathlib import Path
    fields = {'outreach_id','status','created_at','privacy_reviewed'}
    if not isinstance(record, dict) or set(record) != fields or record['status'] not in {'DRAFT_REQUIRES_HUMAN','READY_FOR_REVIEW'}:
        return 'REJECT'
    required = {'outreach_id','from_status','to_status','owner','confirmed_at','executed_at','receipt_ref','receipt_sha256'}
    if not isinstance(transition, dict) or set(transition) != required:
        return 'PENDING'
    if transition['outreach_id'] != record['outreach_id'] or transition['from_status'] != record['status'] or transition['to_status'] != 'SENT' or transition['owner'] != 'LEARNER':
        return 'REJECT'
    try:
        created = datetime.fromisoformat(record['created_at'].replace('Z','+00:00'))
        confirmed = datetime.fromisoformat(transition['confirmed_at'].replace('Z','+00:00'))
        executed = datetime.fromisoformat(transition['executed_at'].replace('Z','+00:00'))
    except (AttributeError, TypeError, ValueError):
        return 'REJECT'
    if created.tzinfo is None or confirmed.tzinfo is None or executed.tzinfo is None or confirmed < created or executed < confirmed:
        return 'REJECT'
    root = Path(evidence_root).resolve()
    private_root = (root / 'private').resolve()
    receipt = (root / transition['receipt_ref']).resolve()
    try:
        receipt.relative_to(private_root)
    except ValueError:
        return 'REJECT'
    if record['privacy_reviewed'] is not True or not receipt.is_file():
        return 'REJECT'
    if len(transition['receipt_sha256']) != 64 or sha256(receipt.read_bytes()).hexdigest() != transition['receipt_sha256']:
        return 'REJECT'
    return 'SENT_TRANSITION_VERIFIED'""",(5,6): """def check_w14_d05_u06(status, follow_up_count, max_follow_ups, stop_reason):
    if type(follow_up_count) is not int or type(max_follow_ups) is not int:
        return 'CONTRACT_ERROR'
    if max_follow_ups not in {0,1} or follow_up_count < 0 or follow_up_count > max_follow_ups:
        return 'BUDGET_EXHAUSTED'
    if status == 'STOPPED' and not isinstance(stop_reason, str):
        return 'CONTRACT_ERROR'
    if follow_up_count == max_follow_ups:
        return 'STOPPED'
    return 'FOLLOW_UP_ALLOWED'""",
(5,10): """def check_w14_d05_u10(evidence_root, paths, send_transitions, max_total_sends):
    from datetime import datetime
    from hashlib import sha256
    from pathlib import Path
    root = Path(evidence_root).resolve()
    private_root = (root / 'private').resolve()
    if type(max_total_sends) is not int or max_total_sends < 0 or not private_root.is_dir():
        return 'BLOCKED'
    for value in paths:
        candidate = (root / Path(value)).resolve()
        try:
            candidate.relative_to(private_root)
        except ValueError:
            return 'BLOCKED_PATH_ESCAPE'
        if not candidate.is_file():
            return 'BLOCKED_PRIVATE_REFERENCE'
    if len(send_transitions) > max_total_sends:
        return 'BLOCKED_BUDGET'
    if not send_transitions:
        return 'PENDING_ZERO_SEND'
    required = {'outreach_id','from_status','to_status','owner','confirmed_at','executed_at','receipt_ref','receipt_sha256'}
    ids = [row.get('outreach_id') for row in send_transitions if isinstance(row,dict)]
    if len(ids) != len(send_transitions) or len(ids) != len(set(ids)):
        return 'BLOCKED_TRANSITION'
    for row in send_transitions:
        if set(row) != required or row['owner'] != 'LEARNER' or row['from_status'] not in {'DRAFT_REQUIRES_HUMAN','READY_FOR_REVIEW'} or row['to_status'] != 'SENT':
            return 'BLOCKED_TRANSITION'
        receipt = (root / Path(row['receipt_ref'])).resolve()
        try:
            receipt.relative_to(private_root)
        except ValueError:
            return 'BLOCKED_TRANSITION'
        if not receipt.is_file() or len(row['receipt_sha256']) != 64 or sha256(receipt.read_bytes()).hexdigest() != row['receipt_sha256']:
            return 'BLOCKED_TRANSITION'
        try:
            confirmed = datetime.fromisoformat(row['confirmed_at'].replace('Z','+00:00'))
            executed = datetime.fromisoformat(row['executed_at'].replace('Z','+00:00'))
        except (AttributeError, TypeError, ValueError):
            return 'BLOCKED_TRANSITION'
        if confirmed.tzinfo is None or executed.tzinfo is None or executed < confirmed:
            return 'BLOCKED_TRANSITION'
    return 'E1_CANDIDATE'""",(6,5): """def check_w14_d06_u05(stop_record, physical_estop_evidence):
    software_fields = {'mission_id','status','stopped_at','reason'}
    if not isinstance(stop_record, dict) or set(stop_record) != software_fields or stop_record['status'] != 'SOFTWARE_STOPPED':
        return 'SOFTWARE_STOP_UNVERIFIED'
    physical_fields = {'subject','evidence_level','path','sha256','verified'}
    if not isinstance(physical_estop_evidence, dict) or set(physical_estop_evidence) != physical_fields:
        return 'SOFTWARE_STOP_ONLY'
    if physical_estop_evidence['subject'] != 'PHYSICAL_ESTOP' or physical_estop_evidence['evidence_level'] not in {'E4','E5'} or physical_estop_evidence['verified'] is not True:
        return 'SOFTWARE_STOP_ONLY'
    return 'SEPARATE_EVIDENCE_REQUIRED'""",
(6,6): """def check_w14_d06_u06(evidence_root, reference):
    from hashlib import sha256
    from pathlib import Path
    if not isinstance(reference, dict) or set(reference) != {'path','sha256'}:
        return 'INVALID'
    root = Path(evidence_root).resolve()
    relative = Path(reference['path'])
    candidate = (root / relative).resolve()
    try:
        candidate.relative_to(root)
    except ValueError:
        return 'PATH_ESCAPE'
    if relative.is_absolute() or not candidate.is_file():
        return 'MISSING'
    return 'EVIDENCE_OK' if sha256(candidate.read_bytes()).hexdigest() == reference['sha256'] else 'HASH_MISMATCH'""",
(6,9): """def check_w14_d06_u09(record, transition, evidence_root):
    from datetime import datetime
    from hashlib import sha256
    from pathlib import Path
    fields = {'application_id','snapshot_id','material_version','status','created_at'}
    if not isinstance(record, dict) or set(record) != fields or record['status'] not in {'DRAFT_REQUIRES_HUMAN','READY_FOR_REVIEW'}:
        return 'REJECT'
    required = {'application_id','from_status','to_status','owner','confirmed_at','executed_at','receipt_ref','receipt_sha256'}
    if not isinstance(transition, dict) or set(transition) != required:
        return 'PENDING'
    if transition['application_id'] != record['application_id'] or transition['from_status'] != record['status'] or transition['to_status'] != 'APPLIED' or transition['owner'] != 'LEARNER':
        return 'REJECT'
    try:
        created = datetime.fromisoformat(record['created_at'].replace('Z','+00:00'))
        confirmed = datetime.fromisoformat(transition['confirmed_at'].replace('Z','+00:00'))
        executed = datetime.fromisoformat(transition['executed_at'].replace('Z','+00:00'))
    except (AttributeError, TypeError, ValueError):
        return 'REJECT'
    if created.tzinfo is None or confirmed.tzinfo is None or executed.tzinfo is None or confirmed < created or executed < confirmed:
        return 'REJECT'
    root = Path(evidence_root).resolve()
    private_root = (root / 'private').resolve()
    receipt = (root / transition['receipt_ref']).resolve()
    try:
        receipt.relative_to(private_root)
    except ValueError:
        return 'REJECT'
    if not receipt.is_file() or len(transition['receipt_sha256']) != 64 or sha256(receipt.read_bytes()).hexdigest() != transition['receipt_sha256']:
        return 'REJECT'
    return 'APPLIED_TRANSITION_VERIFIED'""",(6,10): """def check_w14_d06_u10(text):
    import unicodedata
    normalized = unicodedata.normalize('NFKC', text).translate(dict.fromkeys(map(ord, '‐‑‒–—−'), '-')).casefold()
    forbidden = {'software e-stop','software emergency stop','physical e-stop activated by software'}
    return 'BLOCKED' if any(term in normalized for term in forbidden) else 'E1_CANDIDATE'""",
(7,8): """def check_w14_d07_u08(items, evidence_root, child_evaluators, report):
    from hashlib import sha256
    from pathlib import Path
    requirements = {'job_strategy':'E1','adapter_contract':'E1','fleet_fixture':'E1','robotics_materials':'E2','recruiter_safety':'E1','incident_demo':'E1','honest_scope':'E2'}
    order = {'E0':0,'E1':1,'E2':2,'E3':3,'E4':4,'E5':5}
    reasons = []
    if not isinstance(items, (tuple,list)) or len(items) != 7:
        return {'status':'INVALID','reasons':('item_count',)}
    names = [row.get('name') for row in items if isinstance(row,dict)]
    if len(names) != len(set(names)) or set(names) != set(requirements):
        return {'status':'INVALID','reasons':('item_identity',)}
    recomputed = []
    for row in items:
        name = row['name']
        if set(row) != {'name','status','evidence_level','evidence','detail'} or row['status'] != 'PASSED' or not row['detail']:
            reasons.append(name + ':item_contract')
            continue
        if order.get(row['evidence_level'],-1) < order[requirements[name]]:
            reasons.append(name + ':level')
        if not isinstance(row['evidence'], (tuple,list)) or not row['evidence']:
            reasons.append(name + ':evidence_missing')
            continue
        if name not in child_evaluators:
            reasons.append(name + ':child_missing')
            continue
        for ref in row['evidence']:
            if not isinstance(ref,dict) or set(ref) != {'path','sha256'}:
                reasons.append(name + ':reference_shape')
                continue
            root = Path(evidence_root).resolve()
            relative = Path(ref['path'])
            candidate = (root / relative).resolve()
            try:
                candidate.relative_to(root)
            except ValueError:
                reasons.append(name + ':path_escape')
                continue
            if relative.is_absolute() or not candidate.is_file() or sha256(candidate.read_bytes()).hexdigest() != ref['sha256']:
                reasons.append(name + ':reference_unverified')
        child = child_evaluators[name](row, Path(evidence_root))
        if not isinstance(child,dict) or set(child) != {'name','status','evidence_level','detail','evidence_results'} or child['name'] != name:
            reasons.append(name + ':child_report')
        else:
            recomputed.append(child)
    report_fields = {'schema_version','gate','status','passed','total','items','gaps'}
    if not isinstance(report,dict) or set(report) != report_fields or report['status'] != 'PASSED' or report['passed'] != 7 or report['total'] != 7 or report['gaps'] or report['items'] != recomputed:
        reasons.append('report_mismatch')
    return {'status':'PASSED' if not reasons else 'INVALID_OR_PARTIAL','reasons':tuple(reasons)}""",
}

def esc(value): return html.escape(str(value), quote=True)


def two_lines(value: str, limit: int = 14) -> tuple[str, str]:
    if len(value) <= limit: return value, ""
    tokens = value.split("_")
    if len(tokens) == 1: return value, ""
    pairs = [("_".join(tokens[:i]), "_".join(tokens[i:])) for i in range(1, len(tokens))]
    return min(pairs, key=lambda pair: max(len(pair[0]), len(pair[1])))


def code_for(day, unit, m):
    if (day, unit) in SPECIAL:
        return SPECIAL[(day, unit)].splitlines()
    tree = ast.parse(m['condition'], mode='eval')
    loaded = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load)}
    bound = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del))}
    builtins_used = {'len','set','type','any','all','isinstance','bool','int','str','min','max','sorted'}
    params = sorted(loaded - bound - builtins_used)
    if not params:
        params = ['value']
    signature = ", ".join(params + ['proof_evidence'])
    return [
        f"def check_w14_d{day:02d}_u{unit:02d}({signature}):",
        f"    if {m['condition']}:",
        f"        return '{m['fail']}'",
        "    fields = {'subject','status','path','sha256'}",
        "    if not isinstance(proof_evidence, dict) or set(proof_evidence) != fields:",
        "        return 'EVIDENCE_PENDING'",
        f"    if proof_evidence['subject'] != '{m['context_key']}' or proof_evidence['status'] != 'VERIFIED':",
        "        return 'EVIDENCE_PENDING'",
        "    digest = proof_evidence['sha256']",
        "    if len(digest) != 64 or any(ch not in '0123456789abcdef' for ch in digest):",
        "        return 'EVIDENCE_PENDING'",
        f"    return '{m['success']}'",
    ]


def explain(line, m):
    s=line.strip()
    if s.startswith("def "): return (f"把{m['title']}所需事实全部放进参数，函数不偷读全局状态。", f"隐式依赖会让{m['risk']}难复现。")
    if s.startswith("from ") or s.startswith("import "): return ("局部引入标准库只服务本锚点，代码块可独立编译。", "缺失会让路径、时间或Unicode核验变成未定义调用。")
    if "fields =" in s or "required =" in s or "requirements =" in s: return (f"冻结{m['proof']}的精确字段或精确项。", "宽松contains会吞掉缺项、重复和未知字段。")
    if s.startswith("if ") or s.startswith("try:") or s.startswith("except "): return (f"前置守卫阻断“{m['risk']}”，失败发生在副作用之前。", "删除或后移会把非法输入推进状态机。")
    if "sha256" in s or "relative_to" in s or "resolve()" in s: return ("路径必须留在根目录，SHA必须由真实文件复算。", "只看字符串前缀或自报hash会放过路径逃逸与篡改。")
    if s.startswith("return "): return ("返回稳定、可断言的领域状态，不用裸布尔吞原因。", "改成True会把P/N、拒绝和有限放行混成成功。")
    return (f"保存{m['title']}的中间事实，让失败原因可追踪。", f"删掉会丢失诊断，或掩盖{m['risk']}。")

def svg(day, unit, m):
    mode=unit%3
    lines=['<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">',f'<title>{esc(m["title"])}</title>',f'<desc>{esc(m["plain"]+"；风险："+m["risk"])}</desc>',f'<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">{esc(m["title"])}</text>']
    if mode==0:
        marker=f'w14-{day}-{unit}-flow'
        lines.append(f'<defs><marker id="{marker}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5"/></marker></defs>')
        nodes=[('输入事实',m['param'],'#E6F1FB','#185FA5'),('精确守卫',m['proof'],'#EAF3DE','#3B6D11'),('稳定裁决',m['success'],'#EEEDFE','#534AB7')]
        for index,(head,body,bg,stroke) in enumerate(nodes):
            x=40+210*index
            lines += [f'<rect x="{x}" y="52" width="170" height="70" rx="10" fill="{bg}" stroke="{stroke}" stroke-width="0.5"/>',f'<text x="{x+85}" y="77" text-anchor="middle" font-size="12" font-weight="500" fill="{stroke}">{esc(head)}</text>',f'<text x="{x+85}" y="101" text-anchor="middle" font-size="10.5" fill="{stroke}">{esc(body)}</text>']
            if index<2: lines.append(f'<line x1="{x+174}" y1="87" x2="{x+204}" y2="87" stroke="#888780" stroke-width="1.5" marker-end="url(#{marker})"/>')
        lines += ['<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>',f'<text x="60" y="171" font-size="12" font-weight="500" fill="#633806">拒绝路径：{esc(m["fail"])}</text>',f'<text x="60" y="191" font-size="11" fill="#7A5A1E">触发原因：{esc(m["risk"])}</text>']
    elif mode==1:
        values=[('输入',m['param']),('证据',m['context_key']),('失败',m['fail']),('有限成功',m['success'])]
        colors=[('#E6F1FB','#185FA5'),('#EAF3DE','#3B6D11'),('#FAEEDA','#BA7517'),('#EEEDFE','#534AB7')]
        for index,((head,body),(bg,stroke)) in enumerate(zip(values,colors)):
            x=[40,196,352,508][index]; width=[140,140,140,132][index]
            first,second=two_lines(body,12)
            lines += [f'<rect x="{x}" y="48" width="{width}" height="76" rx="10" fill="{bg}" stroke="{stroke}" stroke-width="0.5"/>',f'<text x="{x+width/2:g}" y="69" text-anchor="middle" font-size="11" font-weight="500" fill="{stroke}">{esc(head)}</text>',f'<text x="{x+width/2:g}" y="89" text-anchor="middle" font-size="10.5" fill="{stroke}">{esc(first)}</text>']
            if second: lines.append(f'<text x="{x+width/2:g}" y="106" text-anchor="middle" font-size="10.5" fill="{stroke}">{esc(second)}</text>')
        lines += ['<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>','<text x="60" y="171" font-size="12" font-weight="500" fill="#633806">四栏分别核验，不用一个总分或布尔吞掉失败原因</text>',f'<text x="60" y="191" font-size="11" fill="#7A5A1E">本单元证据锚点：{esc(m["proof"])}</text>']
    else:
        marker=f'w14-{day}-{unit}-branch'
        lines.append(f'<defs><marker id="{marker}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5"/></marker></defs>')
        lines += ['<rect x="245" y="45" width="190" height="60" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>',f'<text x="340" y="69" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">核验 {esc(m["param"])}</text>','<text x="340" y="90" text-anchor="middle" font-size="11" fill="#185FA5">合同与证据都满足？</text>',f'<line x1="300" y1="108" x2="190" y2="146" stroke="#888780" stroke-width="1.5" marker-end="url(#{marker})"/>',f'<line x1="380" y1="108" x2="490" y2="146" stroke="#888780" stroke-width="1.5" marker-end="url(#{marker})"/>','<rect x="75" y="150" width="210" height="54" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>',f'<text x="180" y="176" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">{esc(m["fail"])}</text>','<text x="180" y="195" text-anchor="middle" font-size="11" fill="#7A5A1E">状态不前进</text>','<rect x="395" y="150" width="210" height="54" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>',f'<text x="500" y="176" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">{esc(m["success"])}</text>','<text x="500" y="195" text-anchor="middle" font-size="11" fill="#3B6D11">只在声明边界内成立</text>']
    lines += ['<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>',f'<text x="60" y="251" font-size="12" font-weight="500" fill="#3C3489">证据结论：{esc(m["proof"])}</text>','<text x="60" y="271" font-size="11" fill="#534AB7">参考Fake或fixture不升级为真机、公开、发送或申请事实</text>','</svg>']
    return "\n".join(lines)

def header(day, info):
    return f'''# W14_D{day:02d} 导师逐单元指导版（Java工程背景 × 大白话 × 实测对账）

> **配套文档**：W14_D{day:02d}题面、三向迁移教程、英语卡、R4补强、W14终审、Phase6参考资产、W09_D07导师版  
> **指导方式**：证据先行；风险倒推；逐行解释；故障教学；Java迁移；专属SVG摘要  
> **学员画像**：Java/Python系统工程背景，正在把Agent工程能力翻译为工业AI与机器人集成证据  
> **硬性规则**：E1 Fake不冒充真实Fleet/AMR；cancel不叫物理E-stop；零发送与零申请合法；外部动作必须本人确认  
> **今日主题**：{info['theme']}

## 0. 本机实测情况说明（诚实声明，先看这里）

```text
主体：多Agent团队对Phase6参考资产的环境对账，不是学习者成绩
环境：Ubuntu 24.04 WSL / Python 3.12.3
日期：2026-08-11（Asia/Shanghai）
```

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_static.py
python3 w14_fixture_demo.py --output-dir /tmp/w14-fixture
python3 gate_c_fixture_demo.py --output-dir /tmp/gate-c-fixture
python3 .w14_review/probe_w14_gaps.py <Phase6-reference-root>
```

- fresh完整回归：107/107，failure/error/skip=0，1.217s，exit0，记M。
- static：python_files=46、static_errors=0，记S。
- W14 fixture：`PARTIAL; passed=0/7`；Gate C fixture：`PARTIAL; passed=0/12`。命令实跑记M，但内容只是E0/PARTIAL模板，不是学习者成绩。
- fresh负探针六类RED/M：同key changed-payload冲突未拒绝（fingerprint变化只是佐证）、浮点lease TTL、同task跨robot漂移、private路径逃逸、Unicode production-ready绕Linter、Unicode software e-stop绕Linter。
- 真实机器人/ROS运行、实时JD、Recruiter发送、本人录音、公开发布和申请均P/N；外部动作=0。

| 项目 | 结果 | 等级 | 当前结论 |
|---|---|---|---|
| Phase6参考回归 | 107/107 | M | 冻结主线可运行 |
| Phase6 static | 46文件、0错误 | S | 仅源码观察面 |
| 本日子集 | {info['subset']} | M/S/P | 不外推真实系统 |
| 本日风险探针 | {info['reds']} | RED/M或P | 必须单独记账 |
| W14学习者Gate | fixture PARTIAL 0/7 | E0/PARTIAL | 不冒充学习者完成 |
| Gate C | fixture PARTIAL 0/12 | E0/PARTIAL | W14不自动升级Gate C |

> 当前诚实结论：参考工程107 M、static46 S；W14学习者Gate仍PARTIAL 0/7，六类fresh红灯未关闭，外部事实保持P/N。

---
'''


def unit_md(day, unit, m, info):
    code=code_for(day,unit,m); rows=[]; named=UNIT_TEST.get((day,unit),"无独立命名测试直接覆盖本教学锚点；107项全量M不得外推。"); note=ANCHOR_NOTE.get((day,unit),"")
    default_cases=(f"构造{m['title']}的最小合法输入，只断言{m['proof']}范围内的{m['success']}。",f"加入{m['context_key']}对应的具名证据；缺字段、错主体或假SHA保持EVIDENCE_PENDING。",f"注入{m['risk']}，必须先返回{m['fail']}，旧状态不变、外部动作计数为0。")
    case_simple,case_medium,case_hard=CASES.get((day,unit),default_cases)
    experiments=("1. **正常/边界实验：** （只读核对） 只读打开具名测试、既有raw和fixture报告，记录主体、命令、exit code、路径与SHA；不编辑、不安装、不补测。"+chr(10)+"2. **破坏实验：** （纸面故障演练） 在纸面制造重复项、路径逃逸或低等级，写出预期稳定失败；90分钟硬停。" if day==7 else f"1. **正常/边界实验：** 只运行上面的具名测试；若没有具名映射，先写红测，不能拿107/107替代。保存命令、exit code、raw与证据等级。"+chr(10)+f"2. **破坏实验：** 仅在临时副本制造“{m['risk']}”；预计先出现{m['fail']}且外部动作仍为0。恢复后用git diff --exit-code确认原资产不变。")
    for n,line in enumerate(code,1):
        why,bad=explain(line,m); rows.append(f"| {n} | <code>{esc(line).replace('|','&#124;')}</code> | {why} | {bad} |")
    return f'''# 知识单元 {unit}：{m['title']}——“{m['plain']}”

## {unit}.0 运行验证（本机实测输出）

**实际发生了什么：** {info['subset']}。风险对账：{info['reds']}。

**具名测试映射：** {named}

**证明了什么：** 只有上面的具名测试断言可记M；未列具名测试的教学锚点记N。static46/0只证明扫描器实际检查的结构为S，不能外推本单元动态边界；fresh RED只证明缺口存在，不证明已修复。

**没有证明什么：** 不证明学习者独立完成、真实ROS/机器人/Fleet、当前JD、Recruiter发送、本人Demo、公开发布或申请；也不证明风险“{m['risk']}”已经关闭。

## {unit}.1 开篇点题

**本单元教什么：** 从“{m['risk']}”倒推{m['title']}的守卫、失败语义和证据。

**递进：** 最小合同 → 加入身份/时间/哈希协作 → 注入“{m['risk']}”并确认失败关闭。

**一句总结：** {m['plain']}。

{note}

{svg(day,unit,m)}

> 这张图想钉住：输入、边界、失败和证据是四张不同的卡；E1或模板绿灯不能升级为真实机器人与外部事实。

## {unit}.2 逐行拆解

#### 本单元代码锚点

说明：教学核心片段，与参考合同“{m['proof']}”语义一致；不是完整生产实现。

```python
{chr(10).join(code)}
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
{chr(10).join(rows)}

### 简单案例

{case_simple}

> **这一段想教会我什么**：先把最小合同写成断言，不用口号代替证据。

### 中等案例

{case_medium}

> **这一段想教会我什么**：协作对象一加入，顺序与证据主体必须显式。

### 困难案例

{case_hard}

> **这一段想教会我什么**：困难场景的标准是失败后仍守住状态、权限与证据边界。

## {unit}.3 知识点总结

- {m['plain']}。
- 守卫在状态变更与外部动作之前，失败使用稳定分类。
- 107项绿灯只证明已有断言，不覆盖尚未写入套件的负向风险。
- E0设计、E1 Fake、E2回放、E3仿真、E4传感器、E5真机不得互相升级。
- 模板、fixture与参考代码都不是学习者本人证据。

## {unit}.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 冻结合同 | frozen dataclass + exact parser | record + 显式validator |
| 状态/处置 | 字符串集合 + guard clause | enum + sealed result |
| 并发与幂等 | Lock、dict、稳定fingerprint | synchronized/Lock + idempotency store |
| 不等价 | 类型注解和Fake不证明真机 | 静态类型也不证明外部动作发生 |

## {unit}.5 动手实验

{experiments}
'''


def quick(day, info):
    command_heading = '历史证据命令（D07仅核对既存raw，今天不运行）' if day == 7 else '关键命令'
    return f'''# 速查卡：W14_D{day:02d} {info['theme']}

## 1. 最诚实状态

```text
Phase6 reference=107/107 M
static=46 files / 0 errors S
W14 fixture=PARTIAL 0/7
Gate C fixture=PARTIAL 0/12
fresh red behaviors=6
learner evidence=not executed
external actions=0
```

## 2. 七项W14 Gate

| 项 | 最低级别 |
|---|---|
| job_strategy | E1 |
| adapter_contract | E1 |
| fleet_fixture | E1 |
| robotics_materials | E2 |
| recruiter_safety | E1 |
| incident_demo | E1 |
| honest_scope | E2 |

## 3. 铁律

1. Randstad是渠道时不冒充客户或机器人制造商。
2. E1 Fake Adapter/Fleet不等于ROS、AMR、Open-RMF或真机经验。
3. UNKNOWN必须对账；cancel/mission stop不等于物理E-stop。
4. SENT/APPLIED必须有人确认、真实时间与私有回执。
5. Claim、架构、简历、Incident和Gate都绑定真实SHA-256。

## 4. 六类fresh红灯

同key changed-payload冲突未拒绝（`fingerprints_differ=true`为佐证）、浮点lease TTL、同task跨robot漂移、private路径逃逸、Unicode production-ready绕Linter、Unicode software e-stop绕Linter。

## 5. {command_heading}

```bash
python3 -m unittest discover -s tests -v
python3 scripts/validate_static.py
python3 w14_fixture_demo.py --output-dir <new-empty-dir>
python3 gate_c_fixture_demo.py --output-dir <new-empty-dir>
git diff --exit-code
```

## 6. 导师追问

1. E1、E3和E5分别能支持什么Claim？
2. 为什么UNKNOWN不能直接重派？
3. 为什么软件cancel不是物理E-stop？
4. 哪三个事实才允许写SENT或APPLIED？
5. W14 PARTIAL为什么不能升级Gate C？

## 7. 尚未证明

学习者独立实现、真实ROS/Nav2/机器人/Fleet、实时JD、Recruiter本人发送、本人录音或Demo、公开发布、正式申请、回执和任何Offer/许可结果。
'''


def main():
    for day,info in DAYS.items():
        parts=[header(day,info)]
        for unit,m in enumerate(info['units'],1): parts += [unit_md(day,unit,m,info),"\n---\n"]
        parts.append(quick(day,info)); text="\n".join(parts).rstrip()+"\n"
        path=OUT/f"W14_D{day:02d}_agent_draft.md"; path.write_text(text,encoding="utf-8",newline="\n")
        print(path.name,len(text.encode()),hashlib.sha256(path.read_bytes()).hexdigest())


if __name__ == "__main__": main()
