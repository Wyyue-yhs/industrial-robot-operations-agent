from __future__ import annotations
from hashlib import sha256
import importlib.util
from pathlib import Path
import sys
BASE_PATH=Path(__file__).parents[1]/".w11_review"/"generate_w11.py"
SPEC=importlib.util.spec_from_file_location("mentor_base_w16",BASE_PATH)
assert SPEC and SPEC.loader
base=importlib.util.module_from_spec(SPEC); sys.modules[SPEC.name]=base; SPEC.loader.exec_module(base)
OUT_ROOT=Path("/mnt/c/Users/Administrator/.codex/visualizations/2026/08/10/019fea36-8d46-7153-a742-904d87b73cd1")
Day=base.Day
DAYS=(
 Day(1,"高频反馈归类与 P0 修复",(
  "FeedbackSignal exact-11 与可观察反馈","证据引用、哈希真实性与去重边界","确定性评分、有限数与布尔陷阱","稳定排序、同分裁决与同口径","最多三个 P0、deferred 与范围否决","FixArtifact exact-10 与状态语义","Before/After 同口径比较与因果边界","回滚、回归副作用与恢复验证","Selected P0 与 Fix 的一一覆盖","D01 日 Gate、诚实状态与 D02 输入"),
  "closure_r6.py: FeedbackSignal/FixArtifact","Phase6 107/107；Feedback/Fix 参考合同 M","M+P","参考合同可拒绝错误输入；没有学习者真实反馈、最多三个 P0、before/after/rollback 与真实文件哈希，保持 P/N。"),
 Day(2,"仓库最终发布与复现检查",(
  "ReleaseCandidateR6 exact-22 与状态机","Commit 身份、Clean Clone Commit 与 Tag 目标","仓库外 Clean Clone 与环境隔离","README 复现命令、退出码与测试分层","不可变 Artifact Manifest 与规范化重复","TOCTOU、文件快照与哈希一致性","Secret、License 与 SPDX SBOM 三道门","原子替换、fsync 与“写完”边界","Release Notes、Known Limitations、Tag 与 URL 人工确认","D02 Gate、Gap 清单与 D03 只读移交"),
  "closure_r6.py + build_artifact_manifest.py","Phase6 107/107；artifact manifest 测试 M","M+P","没有学习者 clean clone、commit-locked manifest、真实安全/许可/SBOM 报告或人工 Release；不得 tag、push 或写 PUBLISHED。"),
 Day(3,"最终英文 Demo 视频与架构图",(
  "DemoShot exact-7 与 DemoArtifactR6 exact-16","固定七镜头、故事顺序与招聘者认知负担","180～300 秒连续时间轴、无空洞与无尾部空白","Release、Claim ID、EvidenceReference 与证据叠层","招聘者可读架构图、流类型与 IT/OT 安全边界","正常路径、失败注入、HITL 与诚实英文叙事","媒体、音频、WebVTT 字幕与无声可理解性","逐帧隐私、许可证、秘密与安全发布","链接可达性、重定向、登录条件与人工 PUBLISHED","参考 evaluator 缺口、人工 Gate 与 D04 接口"),
  "closure_r6.py: DemoShot/DemoArtifactR6","Phase6 107/107；Demo fail-closed 合同 M","M+P","没有学习者 180～300 秒本人视频、七镜头媒体/字幕/隐私 raw 或公开链接；不得上传或写 PUBLISHED。"),
 Day(4,"LinkedIn、GitHub 与技术博客",(
  "PublicMaterialR6 exact-14 与人工发布状态机","GitHub、LinkedIn、Blog 三 surface 集合与职责分离","Claims Ledger、句子级审计与个人事实占位符","GitHub README、Profile、Pinned Repo 与 Release/commit 绑定","LinkedIn Headline、About、Project 与可见性边界","技术博客的工程推导、失败、安全与引用许可","跨平台一致性、canonical sentence 与集合级差异","URL 可达性、可见性上下文与链接报告","隐私、许可、平台草稿与人工确认","参考 evaluator 缺口、集合人工 Gate 与 D05 输入"),
  "closure_r6.py: PublicMaterialR6 + claims.py","Phase6 107/107；公开材料合同 M","M+P","没有学习者 GitHub/LinkedIn/Blog 最终内容、人工确认或公开 URL；本轮不修改 LinkedIn、不发布博客、不创建 Release。"),
 Day(5,"集中投递、Recruiter 跟进与风险表",(
  "当前 JobSnapshot 与 72 小时新鲜度","WorkAuthorizationSnapshotR6 恰好九字段","MOM、EP、COMPASS、SAT 与 substring 防自证缺口","ApplicationRiskReviewR6 恰好十三字段","薪资来源、个人底线与“不知道”","工时、On-call、休息日与法律边界","法律雇主、客户、合同类型与 sponsor","人工提交授权、ApplicationRecord 与回执","Recruiter 跟进预算、停止条件与隐私","D05 集合 Gate、Python 解析器与诚实收口"),
  "closure_r6.py + application.py + job_snapshot.py","Phase6 107/107；申请安全合同 M","M+P","没有 current JD/MOM 时点、个人资格、薪资工时、人工确认、申请回执或外联记录；零投递是合法结果。"),
 Day(6,"最终模拟、16 周复盘与未来 30 天计划",(
  "最终输入清单与 NOT_EXECUTED 起点","最终 45～60 分钟模拟与十分钟讲解","固定十二项 Gate C 与输入路由","子 evaluator 回查与“聚合器不自证”","十六周事实复盘与 Claim 边界","ThirtyDayWeek 恰好五字段","ThirtyDayPlanR6 恰好七字段","连续三十天、owner/date/evidence 与真实休息日","固定六指标、漏斗分母与反馈动作","Gate 结果到行动、Python 严格解析与 D07 入口"),
  "gate_c.py + closure_r6.py: ThirtyDayPlanR6","Phase6 107/107；Gate C fixture PARTIAL 0/12","M+S+P","Gate C fixture 不是学习者成绩；没有最终模拟、本人讲解、十二项真实证据或连续 30 天执行 raw，保持 PARTIAL/P。"),
 Day(7,"周复盘与休息",(
  "时间盒、证据主体与全零起点","Feedback 与 Fix 的只读闭环审计","Release、clean clone 与供应链证据审计","Demo 七镜头、时间轴与媒体真实性","公开资料三 surface 与单一事实源","当前岗位、MOM、薪资工时与申请安全","Gate C 十二项、子 evaluator 与 bundle 完整性","三十天计划的连续性、工时与真实休息","W01～W16 全局索引、可达性与漂移","单一未来动作、英文周报与硬停止"),
  "W16 全周材料 + Phase6 Gate C/R6","107/107 M；static46/0 S；Gate C PARTIAL 0/12；W13/W14/W15 fixtures 各 PARTIAL 0/7","M+S+P","D07 只读且 90 分钟硬停止；学习者 Release/Demo/Public/Application/Gate C/30天执行均未发生，Offer/eligibility 也未知。"),
)

RULES={
1:(
 ("feedback_shape","len(signal.to_dict()) == 11 and signal.source_id and signal.observed_at.tzinfo"),
 ("feedback_evidence","ref.path.is_relative_to(root) and ref.verify_hash(root) and signal_id not in seen_ids"),
 ("finite_score","type(score) in {int,float} and type(score) is not bool and isfinite(score)"),
 ("stable_priority","ranked == sorted(ranked,key=lambda x:(-x.score,x.observed_at,x.signal_id))"),
 ("select_p0","len(selected) <= 3 and len({item.signal_id for item in selected}) == len(selected) and all(item.scope_expansion is False for item in selected) and all(item.owner and item.due_at.tzinfo and item.next_action for item in deferred)"),
 ("fix_shape","len(fix.to_dict()) == 10 and fix.status in {'DRAFT','VERIFIED','ROLLED_BACK'}"),
 ("compare_same_way","before.command == after.command and before.dataset_hash == after.dataset_hash"),
 ("rollback_ready","rollback_test_passed and regression_reds == 0 and restored_hash == before_hash"),
 ("cover_selected","set(f.signal_id for f in fixes) == set(p.signal_id for p in selected)"),
 ("d01_gate","len(selected) <= 3 and len({p.signal_id for p in selected}) == len(selected) and all(p.scope_expansion is False for p in selected) and len(fixes) == len(selected) and {f.signal_id for f in fixes} == {p.signal_id for p in selected} and all(f.status == 'VERIFIED' and f.before_ref.verify_hash(root) and f.after_ref.verify_hash(root) and f.rollback_ref.verify_hash(root) for f in fixes) and all(g.owner and g.due_at.tzinfo and g.next_action for g in gaps)"),
),
2:(
 ("release_shape","len(candidate.to_dict()) == 22 and candidate.status in {'DRAFT_REQUIRES_HUMAN','READY_FOR_HUMAN_REVIEW','PUBLISHED'}"),
 ("commit_lock","release_commit == clean_clone_commit == manifest_commit == tag_target"),
 ("clean_clone","clone_outside_repo and clone_head == release_commit and untracked_count == 0"),
 ("reproduce_readme","commands_exact and all(exit_code == 0 for exit_code in exit_codes) and test_layers_named"),
 ("artifact_manifest","all(path.is_relative_to(root) for path in paths) and len(paths) == len(set(paths))"),
 ("toctou_guard","hash_before == hash_after and stat_before == stat_after"),
 ("supply_chain_gate","secret_report and license_report and sbom_report and not known_secret"),
 ("durable_publish","temp_fsynced and parent_fsynced and atomic_replace and not target_preexists"),
 ("human_release","transition.from_status == 'READY_FOR_HUMAN_REVIEW' and transition.to_status == 'PUBLISHED' and type(transition.owner) is str and bool(transition.owner.strip()) and transition.confirmed_at.tzinfo and transition.executed_at.tzinfo and transition.confirmed_at <= transition.executed_at and transition.public_url.startswith('https://') and transition.content_hash == release_hash"),
 ("d02_gate","candidate.status == 'READY_FOR_HUMAN_REVIEW' and candidate.release_commit == clone_report.commit_sha == manifest.commit_sha and len(reports) == 4 and {r.kind for r in reports} == {'test','secret','license','sbom'} and len({r.kind for r in reports}) == 4 and all(r.status in {'PASSED','SKIPPED_UNVERIFIED'} and r.evidence_ref.verify_hash(root) for r in reports) and manifest.verify_hashes(root)"),
),
3:(
 ("demo_shape","len(shot.to_dict()) == 7 and len(demo.to_dict()) == 16"),
 ("seven_shots","len(shots) == 7 and [s.kind for s in shots] == fixed_order"),
 ("continuous_timeline","180 <= duration_s <= 300 and starts_at_zero is True and no_gaps is True and no_tail_blank is True"),
 ("demo_evidence","demo.release_commit == release_commit and len({c.claim_id for c in claims}) == len(claims) and all(c.status == 'APPROVED' and all(ref.verify_hash(root) for ref in c.evidence) for c in claims) and all(ref.verify_hash(root) for ref in demo.evidence)"),
 ("architecture_boundary","flow_types and it_ot_boundary and not direct_robot_command"),
 ("failure_story","normal_path is True and injected_failure is True and hitl is True and unknown_explained is True and no_estop_claim is True"),
 ("media_set","video_hash and audio_hash and vtt_hash and silent_review_passed"),
 ("frame_privacy","privacy_scan and license_review and secret_scan and manual_frame_review"),
 ("published_demo","transition.from_status == 'READY_FOR_HUMAN_REVIEW' and transition.to_status == 'PUBLISHED' and type(transition.owner) is str and bool(transition.owner.strip()) and transition.confirmed_at.tzinfo and transition.executed_at.tzinfo and transition.confirmed_at <= transition.executed_at and transition.public_url.startswith('https://') and link_report.url == transition.public_url and link_report.anonymous_status == 200 and link_report.redirects_reviewed is True and link_report.evidence_ref.verify_hash(root)"),
 ("d03_gate","len(demo.shots) == 7 and len({s.shot_id for s in demo.shots}) == 7 and [s.kind for s in demo.shots] == fixed_order and demo.duration_s >= 180 and demo.duration_s <= 300 and privacy_report.status == 'PASSED' and privacy_report.evidence_ref.verify_hash(root) and demo.status == 'READY_FOR_HUMAN_REVIEW'"),
),
4:(
 ("public_shape","len(material.to_dict()) == 14 and material.status in {'DRAFT_REQUIRES_HUMAN','READY_FOR_HUMAN_REVIEW','PUBLISHED'}"),
 ("three_surfaces","set(surface_names) == {'github','linkedin','blog'} and len(surface_names) == 3"),
 ("sentence_claims","all(sentence.claim_ids and no_placeholder(sentence.text) for sentence in sentences)"),
 ("github_binding","readme_commit == profile_commit == pinned_release_commit == release_commit"),
 ("linkedin_boundary","headline_reviewed and about_reviewed and project_reviewed and visibility_known"),
 ("blog_scope","engineering_reasoning and failure_section and safety_boundary and citations_licensed"),
 ("canonical_consistency","len(canonical_sentences) > 0 and len(differences_documented) > 0 and no_claim_conflict is True"),
 ("link_report","all(url_checked_at and visibility_context for url_checked_at in checked_urls)"),
 ("manual_publication","transition.from_status == 'READY_FOR_HUMAN_REVIEW' and transition.to_status == 'PUBLISHED' and type(transition.owner) is str and bool(transition.owner.strip()) and transition.confirmed_at.tzinfo and transition.executed_at.tzinfo and transition.confirmed_at <= transition.executed_at and transition.public_url.startswith('https://') and privacy_report.status == 'PASSED' and license_report.status == 'PASSED' and privacy_report.evidence_ref.verify_hash(root) and license_report.evidence_ref.verify_hash(root)"),
 ("d04_gate","len(materials) == 3 and len({m.surface for m in materials}) == 3 and {m.surface for m in materials} == {'github','linkedin','blog'} and all(m.status == 'READY_FOR_HUMAN_REVIEW' and m.content_ref.verify_hash(root) and m.claim_audit_ref.verify_hash(root) and m.privacy_ref.verify_hash(root) for m in materials)"),
),
5:(
 ("fresh_job","snapshot.is_open and snapshot.retrieved_at.tzinfo and 0 <= age_hours <= 72"),
 ("work_auth_shape","len(auth.to_dict()) == 9 and auth.source == 'MOM'"),
 ("no_self_eligibility","mom_snapshot and sat_is_indicative and not candidate_claims_eligible"),
 ("risk_shape","len(review.to_dict()) == 13 and review.job_id == snapshot.job_id"),
 ("salary_boundary","salary_source and personal_floor_known and (salary_known or says_unknown)"),
 ("hours_boundary","weekly_hours is not None and on_call_status in {'YES','NO','UNKNOWN'} and rest_day_status in {'VERIFIED','UNKNOWN'} and legal_scope_ref.verify_hash(root)"),
 ("employer_boundary","legal_employer and customer_relation and contract_type and sponsor_status_known"),
 ("human_application","application.status == 'APPLIED' and transition.from_status == 'READY_FOR_HUMAN_REVIEW' and transition.to_status == 'APPLIED' and type(transition.owner) is str and bool(transition.owner.strip()) and transition.confirmed_at.tzinfo and transition.executed_at.tzinfo and transition.receipt_at.tzinfo and transition.confirmed_at <= transition.executed_at <= transition.receipt_at and transition.receipt_ref.verify_hash(private_root)"),
 ("followup_budget","type(followup.count) is int and 0 <= followup.count <= 1 and followup.owner and followup.sent_at.tzinfo and followup.stop_reason in {'REPLIED','BUDGET_EXHAUSTED','WITHDRAWN'} and followup.receipt_ref.verify_hash(private_root) and followup.public_receipt is False"),
 ("d05_gate","len(job_snapshots) == len({j.job_id for j in job_snapshots}) and all(j.is_open is True and 0 <= j.age_hours <= 72 for j in job_snapshots) and {r.job_id for r in risk_reviews} == {j.job_id for j in job_snapshots} and all(r.owner and r.reviewed_at.tzinfo and r.evidence_ref.verify_hash(root) for r in risk_reviews) and all(a.status == 'APPLIED' and a.receipt_ref.verify_hash(private_root) for a in applications)"),
),
6:(
 ("final_inputs","len(inputs) == len(fixed_input_names) and len({i.name for i in inputs}) == len(inputs) and {i.name for i in inputs} == fixed_input_names and all(i.status == 'NOT_EXECUTED' and i.evidence_level == 'E0' for i in inputs)"),
 ("final_simulation","45 <= simulation_minutes <= 60 and ten_minute_talk and personal_recording_hash"),
 ("gate_c_exact","set(item_names) == fixed_twelve and len(item_names) == 12"),
 ("recompute_children","len(items) == 12 and len({i.name for i in items}) == 12 and {i.name for i in items} == fixed_twelve and len(child_reports) == 12 and all(recompute_child(i.name) == child_reports[i.name] == aggregate.items[i.name] for i in items) and aggregate.self_attested is False"),
 ("sixteen_week_facts","all(claim.evidence for claim in approved_claims) and limitations_present"),
 ("week_shape","len(week.to_dict()) == 5 and week.owner and week.evidence"),
 ("plan_shape","len(plan.to_dict()) == 7 and len(plan.weeks) == 4"),
 ("thirty_days","day_numbers == expected_day_numbers and max_daily_hours <= 7 and real_rest_days"),
 ("six_metrics","set(metric_names) == fixed_six and all(denominator_defined) and actions_linked"),
 ("d06_gate","len(items) == 12 and len({i.name for i in items}) == 12 and {i.name for i in items} == fixed_twelve and all(set(i.to_dict()) == fixed_gate_fields and i.status in {'PASSED','SKIPPED_UNVERIFIED'} and i.evidence_level >= minimum_levels[i.name] and all(ref.verify_hash(root) for ref in i.evidence) for i in items) and len(child_reports) == 12 and all(recompute_child(i.name) == child_reports[i.name] == bundle.items[i.name] for i in items) and len(plan.weeks) == 4 and plan.reviewed_at.tzinfo"),
),
7:(
 ("sunday_stop","type(elapsed_min) is int and 0 <= elapsed_min < 90 and action in {'READ','RECORD_GAP'} and execution_count == 0"),
 ("audit_feedback","len(selected_p0) <= 3 and set(f.signal_id for f in fixes) == set(p.signal_id for p in selected_p0)"),
 ("audit_release","release.commit_sha == clone_report.commit_sha == manifest.commit_sha and len(reports) == 4 and {r.kind for r in reports} == {'test','secret','license','sbom'} and len({r.kind for r in reports}) == 4 and all(r.evidence_ref.verify_hash(root) for r in reports)"),
 ("audit_demo","len(shots) == 7 and len({s.shot_id for s in shots}) == 7 and [s.kind for s in shots] == fixed_order and all(ref.verify_hash(root) for ref in demo.media_refs) and demo.privacy_report_ref.verify_hash(root)"),
 ("audit_public","len(materials) == 3 and len({m.surface for m in materials}) == 3 and {m.surface for m in materials} == {'github','linkedin','blog'} and all(m.canonical_ref.verify_hash(root) and (m.status == 'DRAFT_REQUIRES_HUMAN' or (m.status == 'PUBLISHED' and m.transition_ref.verify_hash(private_root))) for m in materials)"),
 ("audit_application","len(jobs) == len({j.job_id for j in jobs}) and all(j.is_open is True and 0 <= j.age_hours <= 72 for j in jobs) and auth.source == 'MOM' and auth.evidence_ref.verify_hash(root) and {r.job_id for r in risk_reviews} == {j.job_id for j in jobs} and all(a.status == 'APPLIED' and a.receipt_ref.verify_hash(private_root) for a in applications)"),
 ("audit_gate_c","len(items) == 12 and len({i.name for i in items}) == 12 and {i.name for i in items} == fixed_twelve and all(set(i.to_dict()) == fixed_gate_fields and i.status in {'PASSED','SKIPPED_UNVERIFIED'} and i.evidence_level >= minimum_levels[i.name] and all(ref.path.is_relative_to(root) and ref.verify_hash(root) for ref in i.evidence) for i in items) and len(child_reports) == 12 and all(recompute_child(i.name) == child_reports[i.name] == bundle.items[i.name] for i in items)"),
 ("audit_plan","len(day_numbers) == 30 and set(day_numbers) == expected_day_numbers and max_daily_hours <= 7 and len(rest_days) >= 4 and all(type(d) is int and 1 <= d <= 30 for d in rest_days)"),
 ("audit_index","len(week_indexes) == 16 and set(week_indexes) == expected_week_indexes and len(link_reports) == expected_links and all(r.checked_at.tzinfo and r.status in {'REACHABLE','INACCESSIBLE'} for r in link_reports) and drift_report.status in {'NONE','RECORDED'}"),
 ("final_stop","len(future_actions) == 1 and type(future_actions[0].minutes) is int and 0 < future_actions[0].minutes <= 30 and stop_record.stopped_at.tzinfo and stop_record.elapsed_minutes <= 90 and stop_record.owner and english_report_ref.verify_hash(root)"),
),
}
# Non-author cross-review: freeze real Phase6 field/API contracts and remove opaque aliases.
FEEDBACK_FIELDS={'feedback_id','source','observed_at','summary','frequency','hiring_impact','evidence_risk','recurrence_probability','repair_effort_hours','scope_expansion','evidence'}
FIX_FIELDS={'fix_id','feedback_id','status','completed_at','regression_command','evidence_level','baseline','after','rollback_plan','detail'}
RELEASE_FIELDS={'release_id','commit_sha','clean_clone_commit_sha','release_tag','status','source_kind','created_at','human_confirmed_at','published_at','publication_ref','reproduction_minutes','required_commands','repository_manifest','clean_clone_report','test_report','secret_scan_report','license_report','sbom_report','artifact_manifest','release_notes','known_limitations','rollback_plan'}
DEMO_SHOT_FIELDS={'shot_id','start_second','end_second','narration','claim_ids','evidence','honest_boundary'}
DEMO_FIELDS={'demo_id','release_id','status','source_kind','created_at','human_confirmed_at','published_at','publication_ref','duration_seconds','shots','video','captions','transcript','architecture_diagram','privacy_report','link_check_report'}
PUBLIC_FIELDS={'artifact_id','surface','status','source_kind','created_at','human_confirmed_at','published_at','publication_ref','claim_ids','content','claim_audit','privacy_report','link_report','honest_scope'}
AUTH_FIELDS={'snapshot_id','jurisdiction','checked_at','official_source_url','assessment_status','candidate_statement','employer_questions','source_snapshot','employer_confirmation'}
RISK_FIELDS={'review_id','application_id','work_auth_snapshot_id','reviewed_at','salary_status','schedule_status','employer_client_status','contract_type','travel_or_site_support','on_call_frequency','clarification_questions','decision','evidence'}
GATE_ITEM_FIELDS={'name','status','evidence_level','evidence','detail'}
RULES[1]=(
 ('feedback_shape',"set(row) == FEEDBACK_FIELDS and type(row['scope_expansion']) is bool"),
 ('feedback_evidence',"len(signal.evidence) > 0 and all(ref.verify(root) == 'ok' for ref in signal.evidence) and signal.feedback_id not in seen_ids"),
 ('finite_score',"type(score) in {int,float} and type(score) is not bool and score == score and score != float('inf') and score != float('-inf')"),
 ('stable_priority',"tuple(x['feedback_id'] for x in ranked) == tuple(x['feedback_id'] for x in sorted(ranked,key=lambda x:({'P0':0,'P1':1,'P2':2,'REJECT_SCOPE_EXPANSION':3}[x['priority']],-x['score'],x['feedback_id'])))"),
 ('select_p0',"len(selected) <= 3 and len({item.feedback_id for item in selected}) == len(selected) and all(item.scope_expansion is False for item in selected) and len(deferred) == len(set(deferred)) and all(set(gap) == {'feedback_id','owner','due_at','next_action'} and type(gap['owner']) is str and gap['owner'].strip() != '' and type(gap['due_at']) is str and gap['due_at'].strip() != '' and type(gap['next_action']) is str and gap['next_action'].strip() != '' for gap in deferred_gaps)"),
 ('fix_shape',"set(row) == FIX_FIELDS and row['status'] in {'PASSED','PARTIAL','SKIPPED_UNVERIFIED'}"),
 ('compare_same_way',"fix.baseline.verify(root) == 'ok' and fix.after.verify(root) == 'ok' and baseline_command == after_command == fix.regression_command and baseline_dataset_sha == after_dataset_sha"),
 ('rollback_ready',"fix.rollback_plan.verify(root) == 'ok' and rollback_result['status'] == 'PASSED' and rollback_result['restored_sha256'] == baseline_sha256 and rollback_result['regression_exit_code'] == 0"),
 ('cover_selected',"len(fixes) == len({f.fix_id for f in fixes}) and {f.feedback_id for f in fixes} == {p.feedback_id for p in selected}"),
 ('d01_gate',"len(selected) <= 3 and len({p.feedback_id for p in selected}) == len(selected) and all(p.scope_expansion is False for p in selected) and {f.feedback_id for f in fixes} == {p.feedback_id for p in selected} and all(f.status == 'PASSED' and f.baseline.verify(root) == 'ok' and f.after.verify(root) == 'ok' and f.rollback_plan.verify(root) == 'ok' for f in fixes) and all(set(g) == {'feedback_id','owner','due_at','next_action'} and type(g['owner']) is str and g['owner'].strip() != '' and type(g['due_at']) is str and g['due_at'].strip() != '' and type(g['next_action']) is str and g['next_action'].strip() != '' for g in deferred_gaps)"),
)
RULES[2]=(
 ('release_shape',"set(row) == RELEASE_FIELDS and row['status'] in {'DRAFT_REQUIRES_HUMAN','READY_FOR_HUMAN_REVIEW','PUBLISHED','WITHDRAWN'}"),
 ('commit_lock',"candidate.commit_sha == candidate.clean_clone_commit_sha == manifest_commit_sha == tag_target_sha"),
 ('clean_clone',"clone_root != repository_root and clone_report['commit_sha'] == candidate.commit_sha and clone_report['untracked_count'] == 0 and clone_report['exit_code'] == 0"),
 ('reproduce_readme',"tuple(executed_commands) == candidate.required_commands and len(exit_codes) == len(executed_commands) and all(type(code) is int and code == 0 for code in exit_codes) and set(test_layers) == {'unit','static','fixture'}"),
 ('artifact_manifest',"len(paths) == len(set(paths)) and all(path.is_relative_to(clean_clone_root) for path in paths) and manifest_commit_sha == candidate.commit_sha"),
 ('toctou_guard',"stat_before == stat_after and hash_before == hash_after and content_sha256 == hash_after"),
 ('supply_chain_gate',"set(reports) == {'secret','license','sbom'} and all(set(reports[name]) == {'status','evidence'} and reports[name]['status'] == 'PASSED' and reports[name]['evidence'].verify(root) == 'ok' for name in reports)"),
 ('durable_publish',"temp_fsynced is True and parent_fsynced is True and atomic_replace is True and target_preexists is False"),
 ('human_release',"set(transition) == {'subject_id','from_status','to_status','owner','confirmed_at','executed_at','public_url','content_ref'} and transition['subject_id'] == candidate.release_id and transition['from_status'] == 'READY_FOR_HUMAN_REVIEW' and transition['to_status'] == 'PUBLISHED' and type(transition['owner']) is str and transition['owner'].strip() != '' and parse_utc(transition['confirmed_at']) <= parse_utc(transition['executed_at']) and candidate.status == 'PUBLISHED' and candidate.source_kind == 'LEARNER_EVIDENCE' and candidate.human_confirmed_at == transition['confirmed_at'] and candidate.published_at == transition['executed_at'] and candidate.publication_ref == transition['public_url'] and transition['public_url'].startswith('https://') and transition['content_ref'].verify(root) == 'ok' and all(ref.verify(root) == 'ok' for ref in candidate.evidence_references())"),
 ('d02_gate',"candidate.status == 'READY_FOR_HUMAN_REVIEW' and candidate.source_kind == 'LEARNER_EVIDENCE' and candidate.commit_sha == candidate.clean_clone_commit_sha == manifest_commit_sha and all(ref.verify(root) == 'ok' for ref in candidate.evidence_references()) and release_report['status'] == 'PARTIAL' and 'release_status:READY_FOR_HUMAN_REVIEW' in release_report['gaps']"),
)
RULES[3]=(
 ('demo_shape',"set(shot_row) == DEMO_SHOT_FIELDS and set(demo_row) == DEMO_FIELDS"),
 ('seven_shots',"len(shots) == 7 and len({s.shot_id for s in shots}) == 7 and {s.shot_id for s in shots} == fixed_shots"),
 ('continuous_timeline',"type(duration_seconds) is int and 180 <= duration_seconds <= 300 and ordered_shots[0].start_second == 0 and len(adjacent_pairs) == 6 and all(left.end_second == right.start_second for left, right in adjacent_pairs) and ordered_shots[-1].end_second == duration_seconds"),
 ('demo_evidence',"demo.source_kind == 'LEARNER_EVIDENCE' and demo.release_id == release_id and all(ref.verify(root) == 'ok' for ref in demo.evidence_references()) and all(set(s.claim_ids) <= known_claim_ids for s in demo.shots)"),
 ('architecture_boundary',"set(flow_types) == {'intent','data','control','audit'} and it_ot_boundary['status'] == 'DOCUMENTED' and it_ot_boundary['direct_robot_command_paths'] == 0"),
 ('failure_story',"normal_path is True and injected_failure is True and hitl is True and unknown_explained is True and no_estop_claim is True"),
 ('media_set',"demo.video.verify(root) == 'ok' and demo.captions.verify(root) == 'ok' and demo.transcript.verify(root) == 'ok' and silent_review['status'] == 'PASSED'"),
 ('frame_privacy',"set(reports) == {'privacy','license','secret','manual_frames'} and all(reports[name]['status'] == 'PASSED' and reports[name]['evidence'].verify(root) == 'ok' for name in reports)"),
 ('published_demo',"set(transition) == {'subject_id','from_status','to_status','owner','confirmed_at','executed_at','public_url','content_ref'} and transition['subject_id'] == demo.demo_id and transition['from_status'] == 'READY_FOR_HUMAN_REVIEW' and transition['to_status'] == 'PUBLISHED' and type(transition['owner']) is str and transition['owner'].strip() != '' and parse_utc(transition['confirmed_at']) <= parse_utc(transition['executed_at']) and demo.status == 'PUBLISHED' and demo.source_kind == 'LEARNER_EVIDENCE' and demo.human_confirmed_at == transition['confirmed_at'] and demo.published_at == transition['executed_at'] and demo.publication_ref == transition['public_url'] and transition['public_url'].startswith('https://') and transition['content_ref'].verify(root) == 'ok' and set(link_report) == {'url','anonymous_status','redirects_reviewed','evidence'} and link_report['url'] == transition['public_url'] and type(link_report['anonymous_status']) is int and link_report['anonymous_status'] == 200 and link_report['redirects_reviewed'] is True and link_report['evidence'].verify(root) == 'ok'"),
 ('d03_gate',"len(demo.shots) == 7 and {s.shot_id for s in demo.shots} == fixed_shots and demo.source_kind == 'LEARNER_EVIDENCE' and all(ref.verify(root) == 'ok' for ref in demo.evidence_references()) and demo_report['status'] in {'PASSED','PARTIAL'} and not any(gap.startswith('unknown_claim:') or gap == 'evidence_missing_or_hash_mismatch' for gap in demo_report['gaps'])"),
)
RULES[4]=(
 ('public_shape',"set(row) == PUBLIC_FIELDS and row['surface'] in {'GITHUB','LINKEDIN','BLOG'} and row['status'] in {'DRAFT_REQUIRES_HUMAN','READY_FOR_HUMAN_REVIEW','PUBLISHED','WITHDRAWN'}"),
 ('three_surfaces',"len(materials) == 3 and len({m.surface for m in materials}) == 3 and {m.surface for m in materials} == {'GITHUB','LINKEDIN','BLOG'}"),
 ('sentence_claims',"len(sentences) > 0 and all(sentence['claim_ids'] and not placeholders(sentence['text']) for sentence in sentences)"),
 ('github_binding',"readme_commit == profile_commit == pinned_release_commit == release_commit"),
 ('linkedin_boundary',"set(linkedin_review) == {'headline','about','project','visibility'} and all(set(linkedin_review[name]) == {'status','evidence'} and linkedin_review[name]['status'] == 'REVIEWED' and linkedin_review[name]['evidence'].verify(root) == 'ok' for name in {'headline','about','project','visibility'})"),
 ('blog_scope',"set(blog_sections) >= {'engineering_reasoning','failure','safety_boundary','licensed_citations'}"),
 ('canonical_consistency',"canonical_sentences and set(surface_claim_ids) <= approved_claim_ids and conflict_report['status'] == 'NONE'"),
 ('link_report',"len(link_reports) == 3 and all(set(r) == {'surface','url','checked_at','visibility_context','evidence'} and r['evidence'].verify(root) == 'ok' for r in link_reports)"),
 ('manual_publication',"set(transition) == {'subject_id','from_status','to_status','owner','confirmed_at','executed_at','public_url','content_ref'} and transition['subject_id'] == material.artifact_id and transition['from_status'] == 'READY_FOR_HUMAN_REVIEW' and transition['to_status'] == 'PUBLISHED' and type(transition['owner']) is str and transition['owner'].strip() != '' and parse_utc(transition['confirmed_at']) <= parse_utc(transition['executed_at']) and material.status == 'PUBLISHED' and material.source_kind == 'LEARNER_EVIDENCE' and material.human_confirmed_at == transition['confirmed_at'] and material.published_at == transition['executed_at'] and material.publication_ref == transition['public_url'] and transition['public_url'].startswith('https://') and transition['content_ref'].verify(root) == 'ok' and all(ref.verify(root) == 'ok' for ref in material.evidence_references())"),
 ('d04_gate',"len(materials) == 3 and {m.surface for m in materials} == {'GITHUB','LINKEDIN','BLOG'} and all(m.source_kind == 'LEARNER_EVIDENCE' and m.status == 'READY_FOR_HUMAN_REVIEW' and all(ref.verify(root) == 'ok' for ref in m.evidence_references()) for m in materials)"),
)
RULES[5]=(
 ('fresh_job',"snapshot.status == 'OPEN' and type(age_hours) in {int,float} and type(age_hours) is not bool and 0 <= age_hours <= 72 and snapshot_evidence.verify(root) == 'ok'"),
 ('work_auth_shape',"set(row) == AUTH_FIELDS and row['jurisdiction'] == 'SG' and row['official_source_url'].startswith('https://www.mom.gov.sg/')"),
 ('no_self_eligibility',"auth.assessment_status in {'EMPLOYER_OR_EA_SAT_REQUIRED','EMPLOYER_CONFIRMED','NOT_REQUIRED','UNKNOWN'} and all(phrase not in auth.candidate_statement.casefold() for phrase in self_certifying_phrases) and auth.source_snapshot.verify(root) == 'ok' and (auth.assessment_status != 'EMPLOYER_CONFIRMED' or (auth.employer_confirmation is not None and auth.employer_confirmation.verify(root) == 'ok'))"),
 ('risk_shape',"set(row) == RISK_FIELDS and row['work_auth_snapshot_id'] == auth.snapshot_id"),
 ('salary_boundary',"review.salary_status in {'RANGE_CONFIRMED','NOT_DISCLOSED','BELOW_PERSONAL_FLOOR','UNKNOWN'} and personal_floor_ref.verify(private_root) == 'ok' and (review.salary_status not in {'NOT_DISCLOSED','UNKNOWN'} or any('salary' in q.casefold() or 'budget' in q.casefold() for q in review.clarification_questions))"),
 ('hours_boundary',"review.schedule_status in {'WITHIN_BOUNDARY','NOT_DISCLOSED','ON_CALL_CLARIFICATION_REQUIRED','CHRONIC_OVERTIME_RISK'} and schedule_source.verify(root) == 'ok' and (review.schedule_status not in {'NOT_DISCLOSED','ON_CALL_CLARIFICATION_REQUIRED'} or any(k in ' '.join(review.clarification_questions).casefold() for k in ('on-call','on call','overtime','support')))"),
 ('employer_boundary',"review.employer_client_status in {'CONFIRMED','CLIENT_CONFIDENTIAL','UNKNOWN'} and type(review.contract_type) is str and review.contract_type.strip() != '' and type(review.travel_or_site_support) is str and review.travel_or_site_support.strip() != '' and type(review.on_call_frequency) is str and review.on_call_frequency.strip() != ''"),
 ('human_application',"set(transition) == {'application_id','from_status','to_status','owner','confirmed_at','executed_at','receipt'} and transition['application_id'] == application.application_id and transition['from_status'] == 'READY_FOR_REVIEW' and transition['to_status'] == 'APPLIED' and type(transition['owner']) is str and transition['owner'].strip() != '' and parse_utc(transition['confirmed_at']) <= parse_utc(transition['executed_at']) and application.status == 'APPLIED' and application.human_confirmed_at == transition['confirmed_at'] and application.submitted_at == transition['executed_at'] and application.receipt_ref == transition['receipt'].path and transition['receipt'].verify(private_root) == 'ok' and type(application.follow_up_count) is int and type(application.max_follow_ups) is int and 0 <= application.follow_up_count <= application.max_follow_ups <= 1"),
 ('followup_budget',"type(application.follow_up_count) is int and type(application.max_follow_ups) is int and 0 <= application.follow_up_count <= application.max_follow_ups <= 1 and application.status == 'APPLIED' and public_receipt is False and ((application.follow_up_count == 0 and followup_transition is None) or (application.follow_up_count == 1 and set(followup_transition) == {'application_id','owner','executed_at','receipt'} and followup_transition['application_id'] == application.application_id and type(followup_transition['owner']) is str and followup_transition['owner'].strip() != '' and parse_utc(followup_transition['executed_at']) >= parse_utc(application.submitted_at) and followup_transition['receipt'].verify(private_root) == 'ok'))"),
 ('d05_gate',"len(job_snapshots) > 0 and len(job_snapshots) == len({j.snapshot_id for j in job_snapshots}) and all(j.status == 'OPEN' and type(ages[j.snapshot_id]) in {int,float} and type(ages[j.snapshot_id]) is not bool and 0 <= ages[j.snapshot_id] <= 72 for j in job_snapshots) and len(applications) == len({a.application_id for a in applications}) and {r.application_id for r in risk_reviews} == {a.application_id for a in applications} and all(r.evidence and all(ref.verify(root) == 'ok' for ref in r.evidence) for r in risk_reviews) and all(a.status in {'READY_FOR_REVIEW','APPLIED'} for a in applications) and set(application_transitions) == {a.application_id for a in applications if a.status == 'APPLIED'} and all(set(application_transitions[a.application_id]) == {'application_id','from_status','to_status','owner','confirmed_at','executed_at','receipt'} and application_transitions[a.application_id]['application_id'] == a.application_id and application_transitions[a.application_id]['from_status'] == 'READY_FOR_REVIEW' and application_transitions[a.application_id]['to_status'] == 'APPLIED' and type(application_transitions[a.application_id]['owner']) is str and application_transitions[a.application_id]['owner'].strip() != '' and parse_utc(application_transitions[a.application_id]['confirmed_at']) <= parse_utc(application_transitions[a.application_id]['executed_at']) and a.human_confirmed_at == application_transitions[a.application_id]['confirmed_at'] and a.submitted_at == application_transitions[a.application_id]['executed_at'] and a.receipt_ref == application_transitions[a.application_id]['receipt'].path and application_transitions[a.application_id]['receipt'].verify(private_root) == 'ok' for a in applications if a.status == 'APPLIED')"),
)
RULES[6]=(
 ('final_inputs',"len(inputs) == 12 and len({i.name for i in inputs}) == 12 and {i.name for i in inputs} == fixed_input_names and all(i.status == 'SKIPPED_UNVERIFIED' and i.evidence_level == 'E0' for i in inputs)"),
 ('final_simulation',"type(simulation_minutes) is int and 45 <= simulation_minutes <= 60 and ten_minute_talk is True and recording_ref.verify(root) == 'ok'"),
 ('gate_c_exact',"fixed_twelve == {'gate_b_import','claims_integrity','current_jd_corpus','target_strategy','siemens_materials','robotics_materials','reference_release','english_demo','technical_interviews','behavioral_interview','application_safety','feedback_loop'} and GATE_ITEM_FIELDS == {'name','status','evidence_level','evidence','detail'} and len(items) == 12 and len({i.name for i in items}) == 12 and {i.name for i in items} == fixed_twelve and all(set(i.as_dict()) == GATE_ITEM_FIELDS for i in items)"),
 ('recompute_children',"fixed_twelve == {'gate_b_import','claims_integrity','current_jd_corpus','target_strategy','siemens_materials','robotics_materials','reference_release','english_demo','technical_interviews','behavioral_interview','application_safety','feedback_loop'} and set(child_evaluators) == fixed_twelve and set(child_inputs) == fixed_twelve and set(child_reports) == fixed_twelve and all(set(child_inputs[name]) == {'args','kwargs'} and type(child_inputs[name]['args']) is tuple and type(child_inputs[name]['kwargs']) is dict and child_evaluators[name](*child_inputs[name]['args'],**child_inputs[name]['kwargs']) == child_reports[name] for name in fixed_twelve)"),
 ('sixteen_week_facts',"len(approved_claims) == len({claim.claim_id for claim in approved_claims}) and all(claim.status == 'APPROVED' and claim.evidence and all(ref.verify(root) == 'ok' for ref in claim.evidence) for claim in approved_claims) and limitations_ref.verify(root) == 'ok'"),
 ('week_shape',"set(week_row) == {'week','start_date','end_date','actions','rest_days'} and type(week_row['rest_days']) is int and week_row['rest_days'] >= 1"),
 ('plan_shape',"set(plan_row) == {'plan_id','created_at','weeks','metrics','stop_rules','maximum_focus_hours_per_day','source_kind'} and len(plan_row['weeks']) == 4 and plan_row['source_kind'] in {'LEARNER_EVIDENCE','FIXTURE_ONLY'}"),
 ('thirty_days',"len(day_numbers) == 30 and len(set(day_numbers)) == 30 and set(day_numbers) == expected_day_numbers and type(max_daily_hours) is int and 0 < max_daily_hours <= 7 and len(set(rest_days)) >= 4"),
 ('six_metrics',"set(metric_names) == fixed_six and all(type(denominators[name]) in {int,float} and type(denominators[name]) is not bool and denominators[name] > 0 for name in fixed_six) and set(actions) == fixed_six"),
 ('d06_gate',"fixed_twelve == {'gate_b_import','claims_integrity','current_jd_corpus','target_strategy','siemens_materials','robotics_materials','reference_release','english_demo','technical_interviews','behavioral_interview','application_safety','feedback_loop'} and fixed_order == ('gate_b_import','claims_integrity','current_jd_corpus','target_strategy','siemens_materials','robotics_materials','reference_release','english_demo','technical_interviews','behavioral_interview','application_safety','feedback_loop') and minimum_levels == {'gate_b_import':'E2','claims_integrity':'E2','current_jd_corpus':'E1','target_strategy':'E1','siemens_materials':'E1','robotics_materials':'E1','reference_release':'E2','english_demo':'E1','technical_interviews':'E1','behavioral_interview':'E1','application_safety':'E1','feedback_loop':'E1'} and GATE_ITEM_FIELDS == {'name','status','evidence_level','evidence','detail'} and len(items) == 12 and len({i.name for i in items}) == 12 and tuple(i.name for i in items) == fixed_order and all(set(i.as_dict()) == GATE_ITEM_FIELDS and i.status == 'PASSED' and level_order[i.evidence_level] >= level_order[minimum_levels[i.name]] and i.evidence and all(ref.verify(root) == 'ok' for ref in i.evidence) for i in items) and set(child_evaluators) == fixed_twelve and set(child_inputs) == fixed_twelve and set(child_reports) == fixed_twelve and set(report_items) == fixed_twelve and all(set(child_inputs[name]) == {'args','kwargs'} and type(child_inputs[name]['args']) is tuple and type(child_inputs[name]['kwargs']) is dict and child_evaluators[name](*child_inputs[name]['args'],**child_inputs[name]['kwargs']) == child_reports[name] == report_items[name] for name in fixed_order) and set(report) == {'schema_version','gate','status','passed','total','items','gaps'} and report['schema_version'] == '1.0' and report['gate'] == 'PHASE6_GATE_C' and report['status'] == 'PASSED' and type(report['passed']) is int and report['passed'] == 12 and type(report['total']) is int and report['total'] == 12 and report['gaps'] == [] and report['items'] == [report_items[name] for name in fixed_order] and set(bundle_payload) == {'report','items','honest_scope','evidence'} and bundle_payload['report'] == report and bundle_payload['items'] == [item.as_dict() for item in items] and type(bundle_payload['honest_scope']) is str and bundle_payload['honest_scope'].strip() != '' and set(bundle_payload['evidence']) == {'report','items','honest_scope'} and all(bundle_payload['evidence'][name].verify(root) == 'ok' for name in {'report','items','honest_scope'})"),
)
RULES[7]=(
 ('sunday_stop',"type(elapsed_min) is int and 0 <= elapsed_min < 90 and action in {'READ','RECORD_GAP'} and execution_count == 0"),
 ('audit_feedback',"len(selected_p0) <= 3 and len({p.feedback_id for p in selected_p0}) == len(selected_p0) and all(p.scope_expansion is False for p in selected_p0) and {f.feedback_id for f in fixes} == {p.feedback_id for p in selected_p0} and all(f.status == 'PASSED' and f.rollback_plan.verify(root) == 'ok' for f in fixes)"),
 ('audit_release',"release.commit_sha == release.clean_clone_commit_sha == manifest_commit_sha and release.source_kind == 'LEARNER_EVIDENCE' and all(ref.verify(root) == 'ok' for ref in release.evidence_references()) and ((release.status == 'READY_FOR_HUMAN_REVIEW' and release_transition is None) or (release.status == 'PUBLISHED' and set(release_transition) == {'subject_id','from_status','to_status','owner','confirmed_at','executed_at','public_url','content_ref'} and release_transition['subject_id'] == release.release_id and release_transition['from_status'] == 'READY_FOR_HUMAN_REVIEW' and release_transition['to_status'] == 'PUBLISHED' and type(release_transition['owner']) is str and release_transition['owner'].strip() != '' and parse_utc(release_transition['confirmed_at']) <= parse_utc(release_transition['executed_at']) and release.human_confirmed_at == release_transition['confirmed_at'] and release.published_at == release_transition['executed_at'] and release.publication_ref == release_transition['public_url'] and release_transition['public_url'].startswith('https://') and release_transition['content_ref'].verify(root) == 'ok'))"),
 ('audit_demo',"len(demo.shots) == 7 and len({s.shot_id for s in demo.shots}) == 7 and {s.shot_id for s in demo.shots} == fixed_shots and demo.source_kind == 'LEARNER_EVIDENCE' and all(ref.verify(root) == 'ok' for ref in demo.evidence_references()) and ((demo.status == 'READY_FOR_HUMAN_REVIEW' and demo_transition is None) or (demo.status == 'PUBLISHED' and set(demo_transition) == {'subject_id','from_status','to_status','owner','confirmed_at','executed_at','public_url','content_ref'} and demo_transition['subject_id'] == demo.demo_id and demo_transition['from_status'] == 'READY_FOR_HUMAN_REVIEW' and demo_transition['to_status'] == 'PUBLISHED' and type(demo_transition['owner']) is str and demo_transition['owner'].strip() != '' and parse_utc(demo_transition['confirmed_at']) <= parse_utc(demo_transition['executed_at']) and demo.human_confirmed_at == demo_transition['confirmed_at'] and demo.published_at == demo_transition['executed_at'] and demo.publication_ref == demo_transition['public_url'] and demo_transition['content_ref'].verify(root) == 'ok'))"),
 ('audit_public',"len(materials) == 3 and len({m.surface for m in materials}) == 3 and {m.surface for m in materials} == {'GITHUB','LINKEDIN','BLOG'} and len({m.artifact_id for m in materials}) == 3 and all(m.source_kind == 'LEARNER_EVIDENCE' and all(ref.verify(root) == 'ok' for ref in m.evidence_references()) and m.status in {'DRAFT_REQUIRES_HUMAN','READY_FOR_HUMAN_REVIEW','PUBLISHED'} for m in materials) and set(publication_transitions) == {m.artifact_id for m in materials if m.status == 'PUBLISHED'} and all(set(publication_transitions[m.artifact_id]) == {'subject_id','from_status','to_status','owner','confirmed_at','executed_at','public_url','content_ref'} and publication_transitions[m.artifact_id]['subject_id'] == m.artifact_id and publication_transitions[m.artifact_id]['from_status'] == 'READY_FOR_HUMAN_REVIEW' and publication_transitions[m.artifact_id]['to_status'] == 'PUBLISHED' and type(publication_transitions[m.artifact_id]['owner']) is str and publication_transitions[m.artifact_id]['owner'].strip() != '' and parse_utc(publication_transitions[m.artifact_id]['confirmed_at']) <= parse_utc(publication_transitions[m.artifact_id]['executed_at']) and m.human_confirmed_at == publication_transitions[m.artifact_id]['confirmed_at'] and m.published_at == publication_transitions[m.artifact_id]['executed_at'] and m.publication_ref == publication_transitions[m.artifact_id]['public_url'] and publication_transitions[m.artifact_id]['public_url'].startswith('https://') and publication_transitions[m.artifact_id]['content_ref'].verify(root) == 'ok' for m in materials if m.status == 'PUBLISHED')"),
 ('audit_application',"len(jobs) > 0 and len(jobs) == len({j.snapshot_id for j in jobs}) and all(j.status == 'OPEN' and type(ages[j.snapshot_id]) in {int,float} and type(ages[j.snapshot_id]) is not bool and 0 <= ages[j.snapshot_id] <= 72 for j in jobs) and auth.source_snapshot.verify(root) == 'ok' and all(phrase not in auth.candidate_statement.casefold() for phrase in self_certifying_phrases) and len(applications) == len({a.application_id for a in applications}) and all(a.status in {'READY_FOR_REVIEW','APPLIED'} for a in applications) and set(application_transitions) == {a.application_id for a in applications if a.status == 'APPLIED'} and all(set(application_transitions[a.application_id]) == {'application_id','from_status','to_status','owner','confirmed_at','executed_at','receipt'} and application_transitions[a.application_id]['application_id'] == a.application_id and application_transitions[a.application_id]['from_status'] == 'READY_FOR_REVIEW' and application_transitions[a.application_id]['to_status'] == 'APPLIED' and type(application_transitions[a.application_id]['owner']) is str and application_transitions[a.application_id]['owner'].strip() != '' and parse_utc(application_transitions[a.application_id]['confirmed_at']) <= parse_utc(application_transitions[a.application_id]['executed_at']) and a.human_confirmed_at == application_transitions[a.application_id]['confirmed_at'] and a.submitted_at == application_transitions[a.application_id]['executed_at'] and a.receipt_ref == application_transitions[a.application_id]['receipt'].path and application_transitions[a.application_id]['receipt'].verify(private_root) == 'ok' for a in applications if a.status == 'APPLIED')"),
 ('audit_gate_c',"fixed_twelve == {'gate_b_import','claims_integrity','current_jd_corpus','target_strategy','siemens_materials','robotics_materials','reference_release','english_demo','technical_interviews','behavioral_interview','application_safety','feedback_loop'} and fixed_order == ('gate_b_import','claims_integrity','current_jd_corpus','target_strategy','siemens_materials','robotics_materials','reference_release','english_demo','technical_interviews','behavioral_interview','application_safety','feedback_loop') and minimum_levels == {'gate_b_import':'E2','claims_integrity':'E2','current_jd_corpus':'E1','target_strategy':'E1','siemens_materials':'E1','robotics_materials':'E1','reference_release':'E2','english_demo':'E1','technical_interviews':'E1','behavioral_interview':'E1','application_safety':'E1','feedback_loop':'E1'} and GATE_ITEM_FIELDS == {'name','status','evidence_level','evidence','detail'} and len(items) == 12 and len({i.name for i in items}) == 12 and tuple(i.name for i in items) == fixed_order and all(set(i.as_dict()) == GATE_ITEM_FIELDS and i.status == 'PASSED' and level_order[i.evidence_level] >= level_order[minimum_levels[i.name]] and i.evidence and all(ref.verify(root) == 'ok' for ref in i.evidence) for i in items) and set(child_evaluators) == fixed_twelve and set(child_inputs) == fixed_twelve and set(child_reports) == fixed_twelve and set(report_items) == fixed_twelve and all(child_evaluators[name](*child_inputs[name]['args'],**child_inputs[name]['kwargs']) == child_reports[name] == report_items[name] for name in fixed_order) and set(report) == {'schema_version','gate','status','passed','total','items','gaps'} and report['status'] == 'PASSED' and report['passed'] == 12 and report['total'] == 12 and report['gaps'] == [] and report['items'] == [report_items[name] for name in fixed_order] and set(bundle_payload) == {'report','items','honest_scope','evidence'} and bundle_payload['report'] == report and bundle_payload['items'] == [item.as_dict() for item in items] and type(bundle_payload['honest_scope']) is str and bundle_payload['honest_scope'].strip() != '' and set(bundle_payload['evidence']) == {'report','items','honest_scope'} and all(bundle_payload['evidence'][name].verify(root) == 'ok' for name in {'report','items','honest_scope'})"),
 ('audit_plan',"len(day_numbers) == 30 and len(set(day_numbers)) == 30 and set(day_numbers) == expected_day_numbers and type(max_daily_hours) is int and 0 < max_daily_hours <= 7 and len(set(rest_days)) >= 4 and all(type(day) is int and 1 <= day <= 30 for day in rest_days)"),
 ('audit_index',"len(week_indexes) == 16 and set(week_indexes) == expected_week_indexes and len(link_reports) == expected_links and all(set(r) == {'url','checked_at','status','visibility_context','evidence'} and r['status'] in {'REACHABLE','INACCESSIBLE'} and r['evidence'].verify(root) == 'ok' for r in link_reports)"),
 ('final_stop',"len(future_actions) == 1 and type(future_actions[0]['minutes']) is int and 0 < future_actions[0]['minutes'] <= 30 and type(stop_record['elapsed_minutes']) is int and stop_record['elapsed_minutes'] <= 90 and type(stop_record['owner']) is str and stop_record['owner'].strip() != '' and english_report_ref.verify(root) == 'ok'"),
)
SPECS={d:tuple((fn,cond,f"{fn}_invalid","record") for fn,cond in rows) for d,rows in RULES.items()}
base.SPECS=SPECS

# W16 专属图：每个单元使用真实合同名与真实关系，不从题目字符串切片。
DAY_VISUALS={
 1:("FeedbackSignal","FixArtifact","最多三个 P0","证据哈希复核"),
 2:("ReleaseCandidateR6","Commit 身份锁","Clean Clone 证据","人工发布确认"),
 3:("DemoArtifactR6","固定七个镜头","媒体证据复核","人工发布确认"),
 4:("PublicMaterialR6","三个公开 surface","逐句 Claim 审计","人工发布确认"),
 5:("当前 JobSnapshot","MOM 官方快照","人工申请确认","私有申请回执"),
 6:("GateCItem","固定十二项要求","子 evaluator 重跑","Bundle 一致复核"),
 7:("只读审计输入","真实哈希复核","单一未来动作","九十分钟硬停止"),
}

def w16_svg(day,idx,topic):
    labels=DAY_VISUALS[day.n]
    fn=SPECS[day.n][idx-1][0]
    marker=f"w16-d{day.n}-u{idx}-arrow"
    colors=(("#E6F1FB","#185FA5","#0C447C"),("#EAF3DE","#3B6D11","#27500A"),("#FAEEDA","#BA7517","#633806"),("#EEEDFE","#534AB7","#3C3489"))
    lines=['<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">',
           f'<title>W16 D{day.n:02d} U{idx:02d}：{base.esc(topic)}</title>',
           f'<desc>{base.esc(topic)}；代码锚点 {fn}；图中箭头只表示校验数据的真实流向</desc>',
           f'<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">{base.esc(topic)}</text>']
    mode=idx % 5
    if mode in {0,2}:
        steps=(labels[0],fn.replace('_',' '),labels[1],labels[3])
        lines.append(f'<defs><marker id="{marker}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>')
        xs=(40,190,340,490)
        for pos,(label,color) in enumerate(zip(steps,colors)):
            fill,stroke,ink=color
            lines.extend([f'<rect x="{xs[pos]}" y="52" width="130" height="72" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>',f'<text x="{xs[pos]+65}" y="81" text-anchor="middle" font-size="11" font-weight="500" fill="{ink}">{base.esc(label)}</text>',f'<text x="{xs[pos]+65}" y="104" text-anchor="middle" font-size="10" fill="{stroke}">步骤 {pos+1}</text>'])
            if pos < 3: lines.append(f'<line x1="{xs[pos]+133}" y1="88" x2="{xs[pos+1]-5}" y2="88" stroke="#888780" stroke-width="1.5" marker-end="url(#{marker})"/>')
    elif mode==3:
        inputs=(labels[0],labels[1],labels[2]); decision=fn.replace('_',' ')
        lines.append(f'<defs><marker id="{marker}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>')
        ys=(48,112,176)
        for pos,(label,y) in enumerate(zip(inputs,ys)):
            fill,stroke,ink=colors[pos]
            lines.extend([f'<rect x="48" y="{y}" width="220" height="48" rx="9" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>',f'<text x="158" y="{y+29}" text-anchor="middle" font-size="11" font-weight="500" fill="{ink}">{base.esc(label)}</text>',f'<line x1="272" y1="{y+24}" x2="402" y2="136" stroke="#888780" stroke-width="1.5" marker-end="url(#{marker})"/>'])
        lines.extend([f'<rect x="410" y="102" width="220" height="68" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>',f'<text x="520" y="130" text-anchor="middle" font-size="11" font-weight="500" fill="#3C3489">{base.esc(decision)}</text>',f'<text x="520" y="151" text-anchor="middle" font-size="10" fill="#534AB7">逐项返回明确结论</text>'])
        lines.extend([f'<line x1="520" y1="174" x2="520" y2="187" stroke="#888780" stroke-width="1.5" marker-end="url(#{marker})"/>','<rect x="440" y="190" width="160" height="34" rx="8" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>','<text x="520" y="212" text-anchor="middle" font-size="10.5" fill="#27500A">校验结论</text>'])
    else:
        cards=(labels[0],fn.replace('_',' '),labels[2],labels[3]); positions=((40,52),(350,52),(40,138),(350,138))
        for pos,(label,(x,y)) in enumerate(zip(cards,positions)):
            fill,stroke,ink=colors[pos]
            lines.extend([f'<rect x="{x}" y="{y}" width="290" height="64" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>',f'<text x="{x+145}" y="{y+27}" text-anchor="middle" font-size="11" font-weight="500" fill="{ink}">{base.esc(label)}</text>',f'<text x="{x+145}" y="{y+48}" text-anchor="middle" font-size="10" fill="{stroke}">独立核对项 {pos+1}</text>'])
    lines.extend(['<rect x="40" y="244" width="600" height="40" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>',f'<text x="60" y="269" font-size="11" fill="#633806">结论边界：学习者与外部事实没有对应 raw 时保持 P/N</text>','</svg>'])
    return '\n'.join(lines)

base.svg=w16_svg
base.RISK_HINTS={
 "P0":"最多三个且禁止 scope expansion；高频不等于可以扩大战线",
 "Fix":"修复必须绑定 before/after/rollback 和真实文件哈希",
 "Release":"clean clone、manifest、commit 与 tag 目标必须同一身份",
 "Demo":"七镜头、连续时间轴、字幕、隐私和人工发布缺一不可",
 "Public":"草稿与 PUBLISHED 分离，外部平台只能由学习者人工确认",
 "LinkedIn":"不得自动修改，个人事实和可见性必须本人复核",
 "JobSnapshot":"岗位与 MOM 事实会过期，申请前必须重新保存当前快照",
 "Application":"确认、执行、回执缺一项就不能写 APPLIED",
 "Gate C":"固定十二项且聚合器不自证，缺项或篡改必须 INVALID",
 "ThirtyDay":"三十天必须连续、可度量并含真实休息日",
 "默认":"发布、公开、投递和资格结论必须由同类真实证据支持",
}

def mentor_unit(day,idx,topic):
 text=base.unit(day,idx,topic)
 out=(text.replace("W11","W16").replace("真实设备/数据/训练/Edge","Release/Demo/Public/Application").replace("真实设备与真实数据需要另一类 raw","Release、Demo、公开和投递需要各自本人 raw").replace("真实设备与真实数据","发布与外部成果"))
 notes={
  (1,6):"本锚点只验证 FixArtifact 字段和状态枚举可解析；VERIFIED 必须由 D01 最终门重新校验 before/after/rollback 与真实哈希，不能由 status 自证。",
  (2,1):"本锚点只验证 ReleaseCandidateR6 的 22 字段和状态枚举可解析；它不证明对象合法到达 PUBLISHED。合法发布必须另经 READY_FOR_HUMAN_REVIEW→PUBLISHED 强类型 transition、owner、时间、URL 与内容哈希门。",
  (4,1):"本锚点只验证 PublicMaterialR6 的 14 字段和状态枚举可解析；PUBLISHED 必须由独立人工发布 transition 与隐私、许可、URL、哈希证据证明。",
 }
 if (day.n,idx) in notes:
  out=out.replace("#### 逐行代码讲解\n\n",f"#### 逐行代码讲解\n\n> **状态边界：** {notes[(day.n,idx)]}\n\n",1)
 return out
def header(day):
 return f'''# W16_D{day.n:02d} 导师逐单元指导版（Java 工程背景 × 大白话 × 实测对账）

> **配套文档**：W16_D{day.n:02d} 主题文档、C++/Java/Python 三向迁移教程、YouTube 双轨英语卡、W16 R6 补强、终审报告、Phase6 参考资产、统一 evidence baseline  
> **指导方式**：证据先行；发布身份锁定；反馈最多三 P0；逐行解释；故障教学；Java 迁移；所有外部动作人工确认  
> **学员画像**：熟悉 Java 工程，需要把十六周成果收成可复现、可回滚、可公开但不越权的求职闭环  
> **硬性规则**：禁止自动投递/外联/公开/tag/push/修改 LinkedIn；教程 PASS 不等于 Offer 或 eligibility；D07 只读且 90 分钟硬停止  
> **今日主题**：{day.theme}

## 0. 本机实测情况说明（诚实声明，先看这里）

### 0.1 证据主体与环境

```text
主体：指导者对共享 Phase6 参考资产的本地对账
环境：Ubuntu 24.04 WSL / Python 3.12.3
日期：2026-08-11（Asia/Shanghai）
外部动作：0
```

### 0.2 fresh 基线

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_static.py
python3 gate_c_fixture_demo.py --output-dir <new-/tmp-dir>
```

- Phase6：107/107，failure/error/skip=0，exit 0，记 M。
- static：python_files=46、static_errors=0，记 S。
- Gate C fixture=`PARTIAL 0/12`；Gate B=`pending 0/12`；W13/W14/W15 fixtures 均=`PARTIAL 0/7`。
- fixture 运行是 M，内容仍为 E0/SKIPPED_UNVERIFIED；不是学习者成绩。
- 本日映射：`{day.test_fact}`。
- learner/external：Release、Demo、公开材料、当前 JD、MOM、投递、外联、面试、Offer、准证均 P/N。

### 0.3 Gate C fixed-12

```text
gate_b_import / claims_integrity / current_jd_corpus / target_strategy
siemens_materials / robotics_materials / reference_release / english_demo
technical_interviews / behavioral_interview / application_safety / feedback_loop
```

### 0.4 汇总

| 项目 | 结果 | 等级 | 限制 |
|---|---|---|---|
| Phase6 reference | 107/107 | M | 不是 learner 完成 |
| static | 46/0 | S | 不等于运行/发布 |
| Gate B | pending 0/12 | P | 不得升级 Claim |
| Gate C fixture | PARTIAL 0/12 | M/E0 | 不是 Offer/eligibility |
| W13/W14/W15 fixtures | 各 PARTIAL 0/7 | M/E0 | 不是 learner 分数 |
| Feedback/Fix | 无本人 raw | P/N | 不得声称修复完成 |
| Release/Demo/Public | NOT_EXECUTED | P/N | 禁止自动公开 |
| Applications/Outreach | 0 | P/N | 零投递合法 |
| 30 天执行 | 未开始 | N | 计划不等于执行 |

> 当前诚实结论：{day.boundary}
'''

def quick(day):
 command_heading = '历史证据命令（D07仅核对既存raw/manifest，今天不运行）' if day.n == 7 else '关键命令'
 manifest_note = '# 历史命令：D07仅核对既存raw/manifest，今天不运行\n' if day.n == 7 else ""
 return f'''# 速查卡：W16-D{day.n:02d} {day.theme}

## 1. 当前状态

`Phase6 107/107 M`；`static46/0 S`；`GateB pending0/12`；`GateC PARTIAL0/12`；`W13/W14/W15 fixtures 各 PARTIAL 0/7`；learner/external P/N。

## 2. 六条收口链

反馈→最多3P0→可回滚Fix；代码→clean clone→commit-locked Release；Release→七镜头 Demo；Claims→三处公开草稿→人工发布；current JD/MOM→风险复核→人工申请；全部证据→Gate C→30天计划。

## 3. 工程铁律

1. P0 最多三个，scope expansion 一票否决。
2. Fix 绑定 before/after/rollback 与真实哈希。
3. Release、clean clone、manifest 和 tag 目标绑定同一 commit。
4. PUBLISHED/APPLIED 必须有人类确认、执行事实和回执/URL。
5. Gate C 固定十二项，聚合器必须回查子 evaluator。
6. 计划含真实休息日；D07 只读、90 分钟停止。

## 4. 禁止动作

不得自动投递、发 Recruiter 消息、公开 Release、上传 Demo、发博客、改 LinkedIn、tag 或 push；不得自证 EP/COMPASS/SAT 资格。

## 5. {command_heading}

```bash
python3 -m unittest discover -s tests -v
python3 scripts/validate_static.py
{manifest_note}python3 scripts/build_artifact_manifest.py --root <clean-clone> --paths-file <paths> --commit-sha <sha> --output <new-file>
git diff --check
```

## 6. 导师追问

1. 今天的 M/S/P/N 分别是什么？
2. 哪个哈希把材料锁到哪一个 commit？
3. 为什么 READY_FOR_HUMAN_REVIEW 不等于 PUBLISHED/APPLIED？
4. 最多三个 P0 如何阻止 scope expansion？
5. Gate C 哪一项仍是 SKIPPED_UNVERIFIED？
6. D07 到点以后为什么不能“顺手再修一个”？

## 7. 尚未证明

{day.boundary} 教程/reference PASS 不关闭 learner 或 external 缺口。
'''

def render(day):
 parts=[header(day)]
 for idx,topic in enumerate(day.topics,1): parts += ["\n---\n",mentor_unit(day,idx,topic)]
 parts += ["\n---\n",quick(day)]
 return "\n".join(parts).rstrip()+"\n"

def main():
 for day in DAYS:
  content=render(day); out=OUT_ROOT/f"W16_D{day.n:02d}_agent_draft.md"; out.write_text(content,encoding="utf-8",newline="\n")
  print(f"{out.name} bytes={out.stat().st_size} lines={len(content.splitlines())} sha256={sha256(content.encode()).hexdigest()}")
if __name__=="__main__": main()


