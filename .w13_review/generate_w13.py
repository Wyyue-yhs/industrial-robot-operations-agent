from __future__ import annotations
from hashlib import sha256
import importlib.util
import sys
from pathlib import Path

BASE_PATH = Path(__file__).parents[1] / ".w11_review" / "generate_w11.py"
SPEC = importlib.util.spec_from_file_location("mentor_base", BASE_PATH)
assert SPEC and SPEC.loader
base = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = base
SPEC.loader.exec_module(base)
OUT_ROOT = Path("/mnt/c/Users/Administrator/.codex/visualizations/2026/08/10/019fea36-8d46-7153-a742-904d87b73cd1")
Day = base.Day

DAYS = (
 Day(1,"Siemens 岗位样本与证据矩阵",(
  "岗位事实、版权与隐私边界","JobSnapshot 恰好 20 字段与 exact type","UTC、72 小时与岗位状态机","必要短摘录、路径与 content SHA-256","must-have、alternatives、bonus 与 hard gates","Siemens 组织类型与雇主/客户分离","SiemensJobAssessment 恰好 8 字段","TARGET、STRETCH、NO_GO 的硬门槛优先决策","五岗位语料、集合一致与当前候选","证据矩阵、失败实验与日终 Gate"),
  "job_snapshot.py + siemens.py","test_job_snapshot + test_siemens：15/15，exit 0","M+P","严格解析和决策合同有 M；本轮没有五份当前 Siemens JD 原始页面、抓取时间与内容哈希，current-job corpus 保持 P。"),
 Day(2,"Siemens 版一页英文简历",(
  "招聘阅读路径与一页信息架构","ClaimRecord 恰好 9 字段与严格解析","EvidenceReference、路径哈希与 Gate B import","DRAFT、APPROVED、BLOCKED 与 effective 状态机","ResumeBullet 恰好 3 字段与四层写法","ResumeVariant 恰好 6 字段与 honest scope","bullet → effective Claim → 证据的逐句追溯","ATS、plain text、可选 PDF 与隐私一致性","Siemens wording、Java 降权与诚实范围","失败实验、版本化与日终 Gate"),
  "claims.py + materials.py","test_claims + test_materials：13/13，exit 0","M+P","Claim/Resume 严格合同可执行，但没有学习者的 APPROVED Claim、本人证据哈希或最终简历审阅 raw，简历成果保持 P/N。"),
 Day(3,"Cover Letter 与客户价值说明",(
  "单一 JD 与固定输入","CoverLetterDraft 十一字段合同","四段价值链与不可变正文","从 JD problem 到工程 decision","effective APPROVED Claim 与证据链","boundary 与诚实范围","160～260 词、版本与时间一致性","客户价值与无虚构 ROI","linter、失败案例与人工复核","价值页、技术英语与日终 Gate"),
  "siemens.py + claims.py","test_siemens + test_claims：16/16，exit 0","M+P","Cover Letter 合同与禁用表述有 M；没有绑定一份当前 JD 的学习者成稿、人工复核时间或个人证据链，保持 P/N。"),
 Day(4,"Digital Twin 与 Industrial Edge 证据审计",(
  "官方产品事实与个人证据","Industrial Edge 证据阶梯","Digital Twin 成熟度与 E4 误放","Xcelerator、组织与生态边界","Gate B 到 Claim 的单项与复合映射","linter 状态、exact bool 与句级冲突","百分比、ROI、认证与多语言阻断","逐 Claim 机器审计与人工语义复核","官方快照、SHA 与 INACCESSIBLE Fallback","全材料审计、周 Gate 与日终收口"),
  "claims.py + siemens.py","test_claims + test_siemens：16/16，exit 0","M+P","linter 能拒绝 unverified platform/metric wording；没有 Siemens Industrial Edge 或 Digital Twin 实施 raw，只能写 aligned/scoped，不能写 implemented。"),
 Day(5,"10 分钟英文项目讲解训练",(
  "三个时长不是同一篇稿子的快慢播放","冻结 SiemensTalkArtifact 十字段合同","录音、转录、评分表三件套与哈希边界","十分钟讲解的九段因果结构","七维评分与三个阻断维度","可靠性、安全与 UNKNOWN 的英文故障故事","Siemens 相关性与允许措辞","复测、历史保留与 reviewed attempt 选择","Talk Set 精确集合与 PARTIAL / INVALID","英文追问、日终 Gate 与 D06 安全接口"),
  "interview.py + siemens.py","test_interview + test_siemens：16/16，exit 0","M+P","Talk/评分合同有 M；没有学习者本人 90 秒、3 分钟、10 分钟录音、转录和评分 raw，english_talk_set 保持 P/N。"),
 Day(6,"Siemens 定向投递与周复盘",(
  "外部动作威胁模型与本地 Review 包","冻结 ApplicationRecord 十二字段","状态机、人工确认与时间顺序","JobSnapshot 二十字段、OPEN 与 72 小时","Resume、Cover Letter、Claim 与 Job ID 版本一致","公私目录分离与脱敏 Public View","APPLIED 三证据、回执语义与真实性边界","Follow-up 预算、停止条件与工作方式边界","零申请策略与脱敏周报","W13 七项 Gate、Gate C 十二项与 D07 接口"),
  "application.py + job_snapshot.py + siemens.py","test_application + test_siemens：16/16，exit 0","M+P","人工确认、回执和公开视图合同有 M；没有 learner confirmation/execution/receipt，不得写 APPLIED，本轮没有任何外部投递。"),
 Day(7,"周复盘与休息",(
  "时间盒、Fixture 与学习者成果的硬边界","只读审计五个 JobSnapshot 与三层评估","只读审计 effective Claim 与 Resume 链","只读审计 Cover Letter 的单一 Job ID 与四段链","只读审计 Industrial Edge 与 Digital Twin 措辞","只读审计三级本人 Talk Artifact","只读审计 ApplicationRecord 与零申请策略","只读核对 W13 固定七项 Gate","只读审计 Gate C 十二项与 W13 的映射","冻结 W14 第一动作并按时休息"),
  "W13 全周材料 + Phase6 W13/Gate C","Phase6 107/107；W13 fixture PARTIAL 0/7；Gate C PARTIAL 0/12","M+S+P","参考测试与 fail-closed fixture 不属于学习者成绩；current JD、本人材料/录音、人工确认和外部回执缺失，W13 与 Gate C 保持 PARTIAL。"),
)
RULES = {
1:(
 ("accept_job_source","type(snapshot.source) is str and snapshot.source.strip() and type(snapshot.job_url) is str and snapshot.job_url.startswith('https://')"),
 ("exact_job_shape","len(snapshot.as_dict()) == 20 and type(snapshot.status) is str and snapshot.status in {'OPEN','CLOSED','INACCESSIBLE','SAMPLE_ONLY'}"),
 ("fresh_open_job","snapshot.status == 'OPEN' and type(maximum_age_hours) in {int,float} and maximum_age_hours == 72.0 and now_utc.tzinfo is not None and now_utc.utcoffset() is not None and parse_utc(snapshot.queried_at).tzinfo is not None and 0.0 <= (now_utc - parse_utc(snapshot.queried_at)).total_seconds() / 3600.0 <= maximum_age_hours"),
 ("verify_excerpt","type(excerpt_is_minimal) is bool and excerpt_is_minimal is True and snapshot.content_sha256 == sha256_bytes(raw_page)"),
 ("hard_gate_first","len(must_have) > 0 and all(type(value) is str and value.strip() for value in must_have) and authorization_status == 'CONFIRMED' and location_decision == 'ALLOWED'"),
 ("separate_org","type(snapshot.employer_or_client) is str and snapshot.employer_or_client.strip() and assessment.snapshot_id == snapshot.snapshot_id and assessment.organization_type in allowed_organization_types"),
 ("assessment_shape","len(assessment.as_dict()) == 8 and assessment.snapshot_id == snapshot.snapshot_id"),
 ("decide_target","assessment.tier in {'TARGET','STRETCH','NO_GO'} and (len(assessment.hard_gate_failures) == 0 or assessment.tier == 'NO_GO')"),
 ("job_corpus_gate","len(snapshots) == 5 and len({snapshot.snapshot_id for snapshot in snapshots}) == 5 and len(content_refs) == 5 and all(snapshot.status == 'OPEN' and now_utc.tzinfo is not None and now_utc.utcoffset() is not None and parse_utc(snapshot.queried_at).tzinfo is not None and 0.0 <= (now_utc - parse_utc(snapshot.queried_at)).total_seconds() / 3600.0 <= 72.0 and snapshot.snapshot_id in content_refs and content_refs[snapshot.snapshot_id].sha256 == snapshot.content_sha256 and content_refs[snapshot.snapshot_id].verify(root) == 'ok' for snapshot in snapshots)"),
 ("d01_gate","job_corpus_report.status == 'PASSED' and assessment_report.status == 'PASSED' and job_corpus_report.hashes_valid is True"),
),
2:(
 ("resume_read_path","sections == ('summary','skills','experience','projects','education')"),
 ("claim_shape","len(claim.as_dict()) == 9 and claim.status in {'DRAFT','APPROVED','BLOCKED'}"),
 ("verify_evidence_ref","ref.verify(root) == 'ok' and gate_b_report.status == 'PASSED'"),
 ("effective_claim","claim.status == 'APPROVED' and len(claim.evidence) > 0 and all(ref.verify(root) == 'ok' for ref in claim.evidence)"),
 ("bullet_shape","len(bullet.as_dict()) == 3 and len(bullet.claim_ids) > 0"),
 ("resume_variant","len(resume.as_dict()) == 6 and resume.honest_scope.verify(root) == 'ok'"),
 ("trace_bullet","all(cid in effective_claim_ids for cid in bullet.claim_ids)"),
 ("ats_privacy","plain_text_ok and public_hash == private_redacted_hash and not secrets"),
 ("allowed_wording","not says_java_primary and not says_siemens_implemented"),
 ("d02_gate","resume_report.status == 'PASSED' and claim_report.status == 'PASSED' and reviewer_ref.verify(root) == 'ok'"),
),
3:(
 ("bind_one_job","draft.snapshot_id == snapshot.snapshot_id and snapshot.status == 'OPEN'"),
 ("cover_shape","len(draft.as_dict()) == 11 and type(draft.material_version) is str and draft.material_version.strip()"),
 ("four_paragraphs","len(draft.body().split('\\n\\n')) == 4 and body_before == draft.body()"),
 ("problem_to_decision","jd_problem and engineering_decision and evidence_ref"),
 ("approved_claims_only","all(cid in effective_claim_ids for cid in draft.claim_ids)"),
 ("honest_boundary","draft.boundary and not prohibited_platform_claim"),
 ("word_count_gate","160 <= len(draft.body().split()) <= 260 and parse_utc(draft.reviewed_at).tzinfo is not None"),
 ("no_fake_roi","not unsupported_percentage and not unsupported_roi"),
 ("cover_lint","machine_issues == 0 and human_reviewed"),
 ("d03_gate","cover_report.status == 'PASSED' and claim_report.status == 'PASSED' and human_review_ref.verify(root) == 'ok'"),
),
4:(
 ("separate_product_fact","official_snapshot_hash and personal_evidence_hash and hashes_differ"),
 ("edge_evidence_level","edge_claim.level in {'E0','E1','E2','E3','E4','E5'} and not overclaimed"),
 ("twin_maturity","twin_level <= personal_evidence_level and not calls_simulation_e4"),
 ("ecosystem_boundary","xcelerator_fact_source and employer_scope and no_affiliation_claim"),
 ("map_gate_b_claim","all(ref.item_name in gate_b_items for ref in claim.refs)"),
 ("exact_lint","type(result.passed) is bool and not sentence_conflict"),
 ("block_high_risk","not percentage and not roi and not certification and language_supported"),
 ("audit_each_claim","all(machine_pass(c) and human_review(c) for c in claims)"),
 ("official_snapshot","status in {'VERIFIED','INACCESSIBLE'} and (raw_hash or fallback_note)"),
 ("d04_gate","terminology_report.status == 'PASSED' and materials_report.status == 'PASSED' and frozen_manifest.verify(root) == 'ok'"),
),
5:(
 ("distinct_talks","talk_ids == {'90s','3m','10m'} and scripts_are_distinct"),
 ("talk_shape","len(talk.as_dict()) == 10 and talk.label in {'90s','3m','10m'}"),
 ("bind_talk_files","talk.recording.verify(root) == 'ok' and talk.transcript.verify(root) == 'ok' and talk.scorecard.verify(root) == 'ok'"),
 ("nine_segments","len(segments) == 9 and causal_order_ok"),
 ("score_gate","set(scores) == seven_categories and min(scores[k] for k in blocking) >= 3"),
 ("unknown_story","mentions_timeout and mentions_unknown and no_blind_retry and no_estop_claim"),
 ("siemens_talk_scope","says_aligned and not says_implemented and not fake_metric"),
 ("select_attempt","talk.artifact_id in retained_history and (talk.attempt_number == 1 and talk.retest_of is None or talk.attempt_number > 1 and type(talk.retest_of) is str and talk.retest_of.strip()) and talk.scorecard.verify(root) == 'ok'"),
 ("talk_set_gate","len(talks) == 3 and {talk.label for talk in talks} == {'90s','3m','10m'} and len({talk.artifact_id for talk in talks}) == 3 and all(ref.verify(root) == 'ok' for talk in talks for ref in (talk.recording,talk.transcript,talk.scorecard))"),
 ("d05_gate","talk_set_report.status == 'PASSED' and followup_report.status == 'PASSED' and human_review_ref.verify(root) == 'ok'"),
),
6:(
 ("external_action_guard","review_package_local and action == 'DRAFT_REQUIRES_HUMAN'"),
 ("application_shape","len(application.as_dict()) == 12 and type(application.follow_up_count) is int and type(application.max_follow_ups) is int"),
 ("application_transition","application.status == 'APPLIED' and type(application.human_confirmed_at) is str and type(application.submitted_at) is str and type(application.receipt_ref) is str and application.receipt_ref == receipt_evidence.path and parse_utc(application.created_at) <= parse_utc(application.human_confirmed_at) <= parse_utc(application.submitted_at) and confirmation_evidence.verify(private_root) == 'ok' and execution_evidence.verify(private_root) == 'ok' and receipt_evidence.verify(private_root) == 'ok'"),
 ("fresh_job_for_apply","snapshot.status == 'OPEN' and type(maximum_age_hours) in {int,float} and maximum_age_hours == 72.0 and now_utc.tzinfo is not None and now_utc.utcoffset() is not None and parse_utc(snapshot.queried_at).tzinfo is not None and 0.0 <= (now_utc - parse_utc(snapshot.queried_at)).total_seconds() / 3600.0 <= maximum_age_hours and snapshot.snapshot_id == application.snapshot_id and content_ref.sha256 == snapshot.content_sha256 and content_ref.verify(root) == 'ok'"),
 ("version_lock","resume.version == cover.material_version == application.material_version and cover.snapshot_id == application.snapshot_id and claims_hash == frozen_claims_hash"),
 ("public_view_safe","not public.contact and not public.receipt and not public.private_notes"),
 ("applied_evidence","application.status == 'APPLIED' and application.receipt_ref == receipt_ref.path and confirmation_ref.verify(private_root) == 'ok' and execution_ref.verify(private_root) == 'ok' and receipt_ref.verify(private_root) == 'ok'"),
 ("followup_budget","type(count) is int and 0 <= count <= 1 and boundary_respected"),
 ("zero_application_ok","len(applications) == 0 and report.real_applications == 0 and report.external_actions == 0 and len(receipt_refs) == 0"),
 ("weekly_gates","len(w13_items) == 7 and len({item.name for item in w13_items}) == 7 and {item.name for item in w13_items} == fixed_w13_names and all(item.status == 'PASSED' and LEVEL_ORDER[item.evidence_level] >= LEVEL_ORDER[w13_minimums[item.name]] and all(ref.verify(root) == 'ok' for ref in item.evidence) for item in w13_items) and len(gate_c_items) == 12 and len({item.name for item in gate_c_items}) == 12 and {item.name for item in gate_c_items} == fixed_gate_c_names and all(item.status == 'PASSED' and LEVEL_ORDER[item.evidence_level] >= LEVEL_ORDER[gate_c_minimums[item.name]] and all(ref.verify(root) == 'ok' for ref in item.evidence) for item in gate_c_items)"),
),
7:(
 ("sunday_boundary","elapsed_min < 90 and action in {'READ','RECORD_GAP'}"),
 ("audit_jobs","len(job_snapshots) == 5 and len({snapshot.snapshot_id for snapshot in job_snapshots}) == 5 and len(content_refs) == 5 and all(snapshot.status == 'OPEN' and parse_utc(snapshot.queried_at).tzinfo is not None and 0.0 <= (now_utc - parse_utc(snapshot.queried_at)).total_seconds() / 3600.0 <= 72.0 and snapshot.snapshot_id in content_refs and content_refs[snapshot.snapshot_id].sha256 == snapshot.content_sha256 and content_refs[snapshot.snapshot_id].verify(root) == 'ok' for snapshot in job_snapshots)"),
 ("audit_resume","len(effective_claims) > 0 and all(claim.status == 'APPROVED' and len(claim.evidence) > 0 and all(ref.verify(root) == 'ok' for ref in claim.evidence) for claim in effective_claims) and resume.honest_scope.verify(root) == 'ok'"),
 ("audit_cover","cover.status == 'READY_FOR_REVIEW' and len(cover.body().split('\\n\\n')) == 4 and len(cover.claim_ids) > 0 and cover.snapshot_id in {snapshot.snapshot_id for snapshot in job_snapshots}"),
 ("audit_wording","terminology_report.status == 'PASSED' and materials_report.status == 'PASSED' and terminology_ref.verify(root) == 'ok' and materials_ref.verify(root) == 'ok'"),
 ("audit_talks","len(talks) == 3 and {talk.label for talk in talks} == {'90s','3m','10m'} and len({talk.artifact_id for talk in talks}) == 3 and all(ref.verify(root) == 'ok' for talk in talks for ref in (talk.recording,talk.transcript,talk.scorecard))"),
 ("audit_applications","(len(applications) == 0 and report.real_applications == 0 and report.external_actions == 0) or (len(applications) > 0 and report.real_applications == len(applications) and report.external_actions == len(applications) and all(validate_application(application, snapshots, private_root) == 'PASSED' for application in applications))"),
 ("audit_w13_gate","len(w13_items) == 7 and len({item.name for item in w13_items}) == 7 and {item.name for item in w13_items} == fixed_w13_names and all(item.status == 'PASSED' and LEVEL_ORDER[item.evidence_level] >= LEVEL_ORDER[w13_minimums[item.name]] and all(ref.verify(root) == 'ok' for ref in item.evidence) for item in w13_items)"),
 ("audit_gate_c","len(gate_c_items) == 12 and len({item.name for item in gate_c_items}) == 12 and {item.name for item in gate_c_items} == fixed_gate_c_names and all(item.status == 'PASSED' and LEVEL_ORDER[item.evidence_level] >= LEVEL_ORDER[gate_c_minimums[item.name]] and all(ref.verify(root) == 'ok' for ref in item.evidence) for item in gate_c_items)"),
 ("w14_entry","w13_report.status != 'INVALID' and len(critical_failures) == 0 and all(gap.owner and gap.due_at for gap in partial_gaps) and privacy_issue_count == 0 and external_action_count == 0 and len(first_actions) == 1 and stopped_at <= deadline"),
),
}
SPECS={d:tuple((fn,cond,f"{fn}_invalid","record") for fn,cond in rows) for d,rows in RULES.items()}
base.SPECS=SPECS
base.RISK_HINTS={
 "JobSnapshot":"陈旧、关闭或非官方岗位不能成为当前投递候选",
 "Claim":"没有 APPROVED 状态与真实哈希的句子不能进入对外材料",
 "简历":"一句 bullet 若无法追到有效 Claim 和证据，就必须删除或降级",
 "Cover":"一封信只能绑定一份 current JD，不能复制后换公司名",
 "Industrial Edge":"aligned/scoped 不是在 Siemens 平台实施过",
 "Digital Twin":"仿真或架构设计不能冒充 E4 真实传感器成熟度",
 "Talk":"脚本、录音、转录和评分必须属于同一次本人 attempt",
 "Application":"APPLIED 需要人工确认、执行事件和私有回执三件套",
 "Gate":"缺一项或哈希失配必须 PARTIAL/INVALID，不能算平均分",
 "默认":"招聘材料中的事实、主体、版本和证据必须逐句一致，失败时默认阻断",
}
def mentor_unit(day,idx,topic):
    text=base.unit(day,idx,topic)
    return (text.replace("W11","W13")
      .replace("真实设备/数据/训练/Edge", "current JD/Claims/Talk/Application")
      .replace("真实设备与真实数据需要另一类 raw", "current JD、本人材料、本人录音和人工投递需要各自 raw")
      .replace("真实设备与真实数据", "current JD 与本人外部成果"))

def header(day):
    return f'''# W13_D{day.n:02d} 导师逐单元指导版（Java 工程背景 × 大白话 × 实测对账）

> **配套文档**：W13_D{day.n:02d} 主题文档、C++/Java/Python 三向迁移教程、YouTube 双轨英语任务卡、W13 R3 补强说明、W13 终审报告、Phase6 参考资产、W09_D07 导师版对照  
> **指导方式**：证据先行；招聘事实与个人事实分账；逐句 Claim→Evidence；简单→中等→困难；逐行讲解；Java 迁移；外部动作人工确认  
> **学员画像**：熟悉 Java 工程，需要把可验证项目经验诚实包装为 Siemens 定向材料，而不是用品牌词制造实施经历  
> **硬性规则**：fixture 不是学员成绩；aligned 不等于 implemented；CURRENT JD 必须有快照；APPROVED Claim 必须有证据哈希；APPLIED 必须有确认、执行和回执  
> **今日主题**：{day.theme}

## 0. 本机实测情况说明（诚实声明，先看这里）

### 0.1 证据主体与环境

```text
主体：指导者对共享 Phase6 参考资产副本的环境对账
环境：Ubuntu 24.04 WSL / Python 3.12.3
日期：2026-08-11（Asia/Shanghai）
参考目录：w10_w16_inputs/Phase6_参考资产
外部动作：0（未联网抓 JD、未投递、未发消息、未公开材料）
```

该证据只证明参考合同。它不是学习者的 current JD、简历、Cover Letter、Siemens 平台实施、英文录音或投递结果。

### 0.2 fresh 命令与结果

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_static.py
PYTHONPYCACHEPREFIX=/tmp/w13_compile python3 -m compileall -q phase6_reference scripts tests
python3 w13_fixture_demo.py --output-dir /tmp/w13_fixture_codex_0811/out
python3 gate_c_fixture_demo.py --output-dir /tmp/gate_c_fixture_codex_0811/out
```

- Phase6：107/107，failure/error/skip=0，1.189s，exit 0，记 M。
- 静态检查：python_files=46、static_errors=0，compileall exit 0，记 S。
- W13 fixture：`PARTIAL 0/7`；Gate C fixture：`PARTIAL 0/12`。执行 fixture 是 M，但各项内容仍是 E0/SKIPPED_UNVERIFIED；分数不是学习者成绩。
- 本日定向映射：`{day.test_fact}`。
- 没有联网、当前 Siemens JD 页面、本人录音、人工投递确认、私有回执或外部状态改变。

### 0.3 W13 与 Gate C 固定门项

```text
W13/7 = job_corpus, claims_resume, cover_letter, terminology_audit,
          english_talk_set, application_safety, honest_scope
Gate C/12 = gate_b_import, claims_integrity, current_jd_corpus,
            target_strategy, siemens_materials, robotics_materials,
            reference_release, english_demo, technical_interviews,
            behavioral_interview, application_safety, feedback_loop
```

### 0.4 证据汇总

| 项目 | 结果 | 等级 | 当前结论 |
|---|---|---|---|
| Phase6 参考测试 | 107/107，exit 0 | M | 参考合同可运行 |
| 静态检查 | 46 files，errors=0 | S | 不等于本人材料完成 |
| W13 fixture | PARTIAL 0/7 | M/E0 | fail-closed，不是学员成绩 |
| Gate C fixture | PARTIAL 0/12 | M/E0 | 不得写 PASSED |
| current Siemens JD | 无原始页面/时间/哈希 | P | job_corpus 未满足 |
| Claims/Resume/Cover | 无本人冻结 raw | P/N | 模板不等于材料 |
| Industrial Edge/Digital Twin | 无实施证据 | P | 只允许 aligned/scoped |
| 本人 Talk Set | 无录音/转录/评分 | P/N | 不能写已完成讲解 |
| Applications | 外部动作 0 | P/N | 不能写 APPLIED |

> 当前诚实结论：{day.boundary}
'''

def quick(day):
    command_heading = '历史证据命令（D07仅核对既存raw，今天不运行）' if day.n == 7 else '关键命令'
    return f'''# 速查卡：W13-D{day.n:02d} {day.theme}

## 1. 当前状态

`Phase6=107/107 M`；`static=46/errors0 S`；`W13 fixture=PARTIAL 0/7`；`Gate C fixture=PARTIAL 0/12`；current JD、本人材料/录音/申请均 P/N。

## 2. 七项 W13 Gate

`job_corpus · claims_resume · cover_letter · terminology_audit · english_talk_set · application_safety · honest_scope`

缺项、重复、低证据、哈希失配或 SKIPPED 都不能 PASSED。

## 3. 五条工程铁律

1. current JD 绑定官方 URL、retrieved_at、OPEN、72 小时和 content SHA。
2. 对外每句话只引用 effective APPROVED Claim 与真实证据哈希。
3. Industrial Edge-aligned 不等于 Siemens 平台实施；Digital Twin 设计不等于 E4。
4. Talk Set 是 90 秒、3 分钟、10 分钟三份本人录音/转录/评分工件。
5. APPLIED 需要人工确认时间、执行时间和私有回执；脚本不得代替人点击。

## 4. 常见错误

- 把 fixture 0/7 当成学习者零分，或把参考 107/107 当成学习者完成。
- 用旧 JD、转载页或岗位标题代替当前快照。
- 把 DRAFT Claim、占位符哈希或教材陈述写进简历。
- 把 aligned、researched、designed 偷换成 implemented、deployed、certified。
- 把打开申请页面、DRAFT 或 tracker 行写成 APPLIED。

## 5. {command_heading}

```bash
python3 -m unittest discover -s tests -v
python3 scripts/validate_static.py
python3 w13_fixture_demo.py --output-dir <new-version-dir>
python3 gate_c_fixture_demo.py --output-dir <new-version-dir>
git diff --check
```

## 6. 导师最后追问

1. 哪一项是参考 M，哪一项仍需要本人 raw？
2. 这句话能否追到 APPROVED Claim 和文件哈希？
3. 为什么 aligned 不能改成 implemented？
4. 哪三个时间和哪份回执才能支持 APPLIED？
5. W13 七项和 Gate C 十二项今天各通过多少？
6. 关闭 AI 后，你能否指出删除哪条校验会让哪个测试变红？

## 7. 尚未证明

{day.boundary} 没有 raw 就保持 P/N，不用漂亮措辞、平均分或模板存在感升级。
'''

def render(day):
    parts=[header(day)]
    for idx,topic in enumerate(day.topics,1):
        parts += ["\n---\n",mentor_unit(day,idx,topic)]
    parts += ["\n---\n",quick(day)]
    return "\n".join(parts).rstrip()+"\n"

def main():
    for day in DAYS:
        content=render(day)
        out=OUT_ROOT/f"W13_D{day.n:02d}_agent_draft.md"
        out.write_text(content,encoding="utf-8",newline="\n")
        print(f"{out.name} bytes={out.stat().st_size} lines={len(content.splitlines())} sha256={sha256(content.encode()).hexdigest()}")

if __name__=="__main__":
    main()