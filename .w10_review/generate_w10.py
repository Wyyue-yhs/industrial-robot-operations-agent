from __future__ import annotations

import hashlib
import html
import ast
from pathlib import Path


OUT = Path("/mnt/c/Users/Administrator/.codex/visualizations/2026/08/10/019fea36-8d46-7153-a742-904d87b73cd1")


def U(title, plain, risk, param, condition, context_key, fail, success, proof, simple, medium, hard):
    return dict(title=title, plain=plain, risk=risk, param=param, condition=condition,
                context_key=context_key, fail=fail, success=success, proof=proof,
                simple=simple, medium=medium, hard=hard)


DAYS = {
1: {
"theme": "设备状态同步与 Digital Twin 范围",
"focus": "事实源、11字段状态合同、时间质量、幂等顺序与单向显示投影",
"subset": "contracts 16项 + twin 8项均包含在完整91项绿灯中；负探针另见2类RED",
"reds": "float sequence被WorkstationStatus接受；字符串'false'被bool()转成True，使仿真仍被视为可用",
"units": [
U("先定义事实源，再谈 Digital Twin", "Twin先回答谁说了算，不是先画3D模型", "仿真值反向覆盖Gateway真值", "source", "source != 'industrial_gateway'", "one_way_projection", "HUMAN_REVIEW", "DISPLAY_ONLY", "source_of_truth=industrial_gateway", "只投影一条Gateway状态", "场景同时给出另一个温度但不反写", "来源冲突时拒绝更新并保留旧快照"),
U("冻结 WorkstationStatus 的11字段 exact contract", "跨周DTO像海关清单，多一件少一件都拒绝", "字段漂移被静默兼容", "fields", "tuple(fields) != WORKSTATION_STATUS_FIELDS", "schema_version_exact", "CONTRACT_ERROR", "ACCEPT", "11 fields exact", "构造完整11字段状态", "加入alarm_active额外字段", "schema版本类型被强转时失败关闭"),
U("数值类型、bool-as-int 与有限温度", "Python的True会冒充1，边界必须查身份证", "bool或浮点sequence穿过整数门", "sequence", "type(sequence) is not int or sequence < 0", "temperature_finite", "CONTRACT_ERROR", "ACCEPT", "负探针float=1.5被接受", "sequence=1且温度36.5", "sequence=True必须拒绝", "NaN、无穷与超范围温度均不能更新Twin"),
U("真实UTC时间、接收顺序与时钟偏差", "时间戳不是字符串装饰，而是状态能否被相信的证件", "naive时间或接收早于产生", "timestamps", "not timestamps['timezone_aware']", "received_not_before_source", "CONTRACT_ERROR", "UTC_OK", "parse_utc + order", "Z时间归一化为UTC", "接收时间早于源时间", "时钟偏差导致未来状态时转人工而非猜测"),
U("枚举、质量门与未知状态失败关闭", "未知值不是新功能，而是当前代码看不懂的风险", "未知枚举被默认当正常", "status", "status.quality != 'GOOD'", "known_operating_state", "HUMAN_REVIEW", "DISPLAY_ONLY", "quality gate", "GOOD且RUNNING进入显示", "UNCERTAIN质量转人工", "UNKNOWN协议或状态不得落入成功分支"),
U("新鲜度、未来数据与场景断开", "过期状态像昨天的仪表照片，不能指挥今天的判断", "旧数据、未来数据或场景断开仍更新", "age_seconds", "age_seconds > 5 or age_seconds < -1", "simulation_available", "SAFE_STOP", "DISPLAY_ONLY", "stale/future/disconnect", "age=0投影", "age=10安全停止", "场景断开后旧状态和event_id都不应被消费"),
U("event_id幂等与sequence单调门", "event_id防重复，sequence防倒退，两把锁用途不同", "重复与乱序改变最新状态", "event", "event.event_id in seen_ids", "sequence_increases", "NO_OP", "APPLY", "duplicate NO_OP / reorder review", "首次event_id写入", "重复event_id无操作", "新event_id但sequence倒退转人工且状态不变"),
U("身份关联、显示投影与最小数据暴露", "只把屏幕需要的字段搬过去，不把控制权一起搬过去", "station冲突或敏感字段泄露", "status", "status.station_id != mission_station_id", "projection_allowlist", "HUMAN_REVIEW", "DISPLAY_ONLY", "8-field projection", "同station生成显示投影", "不同station拒绝关联", "投影不得出现approval、token或工业写入口"),
U("处置矩阵、审计与证据等级", "失败要有稳定去处，也要写清证据只是M还是S", "错误被吞掉或证据升级", "decision", "decision.disposition not in allowed_dispositions", "evidence_level_honest", "AUDIT_REJECT", "AUDIT_APPEND", "M/S not R", "记录DISPLAY_ONLY的M证据", "SAFE_STOP记录原因与event_id", "没有仿真raw时不得把static S写成R-SIM"),
U("综合 TwinStateStore 合同测试与范围冻结", "完整Twin门是所有风险的合取，不是几个分数相加", "任一红灯被总分抵消", "checks", "not all(checks)", "twin_control_paths_zero", "BLOCKED", "CANDIDATE", "24 tests + 2 RED", "合同与投影绿灯", "加入stale与duplicate负测", "负探针仍红时W10 D01结论只能blocked"),
]},
2: {
"theme": "任务预演、回放与差异记录",
"focus": "只读关联投影、事件完整性、确定性Reducer、字段Diff与零副作用",
"subset": "replay 10项与相关合同测试包含在91项绿灯；负探针另见2类RED",
"reds": "APPROVAL_GRANTED先于MISSION_CREATED仍被接受；非法SAFE_TO_RESUME标签被投影进final_state",
"units": [
U("ReplayMissionEnvelope只是只读关联投影", "三字段信封只把记录串起来，不携带审批或派发权", "回放DTO与Live Mission混名扩权", "envelope", "not envelope.mission_id or not envelope.request_id", "station_id_present", "CONTRACT_ERROR", "READ_ONLY", "3 frozen fields", "三ID完整校验", "缺request_id拒绝", "对象公开方法不得出现dispatch或write_plc"),
U("冻结 MissionEvent 的8字段与四类事件", "事件像账本行，字段和类型先冻结再回放", "额外字段、版本强转或未知事件", "event", "event.event_type not in ALLOWED_EVENT_TYPES", "schema_version_exact", "INVALID_EVENT", "ACCEPT", "8 fields / 4 types", "MISSION_CREATED通过", "未知事件类型拒绝", "payload先深冻结，调用方修改不能改历史"),
U("Preflight先拒绝空流和非法事件", "电影开播前先验票，不能播到一半才发现第一卷不存在", "空流或坏事件进入Reducer", "events", "not events", "all_events_valid", "EMPTY_STREAM", "PREFLIGHT_OK", "preflight before reduce", "完整四事件流", "空tuple立即拒绝", "任一validate失败时final_state保持空且无副作用"),
U("重复 event_id 与连续 sequence 完整性", "去重防重放，连续序号防剪片或插片", "重复、缺口和乱序被忽略", "event", "event.event_id in seen_ids", "sequence_is_expected", "REJECT_STREAM", "CONTINUE", "duplicate/gap/reorder", "1到4连续", "复制event_id但改sequence", "序号1、3缺2时整个回放拒绝而非补猜"),
U("Envelope身份一致性与不可猜测关联", "同一场回放每张票都要写同一mission/request/station", "跨任务事件串流", "identity", "identity != first_identity", "identifiers_non_empty", "ENVELOPE_CONFLICT", "CONTINUE", "three IDs exact", "四事件身份一致", "第二事件station-B", "禁止用最近任务或默认station猜失字段"),
U("确定性只读 Reducer 与状态机", "同一事件流重复播放应得同一快照，且不能真的发动作", "事件次序非法或Reducer产生副作用", "event_type", "event_type not in reducer_transitions", "state_transition_allowed", "INVALID_TRANSITION", "REDUCE", "fresh RED: wrong order accepted", "创建后审批", "导航完成后记录观察", "审批先于创建必须红且side_effect_calls=0"),
U("导航终态 allowlist 与未知状态失败关闭", "回放只认识三个终态，RUNNING不是结局", "未知终态被保存为成功", "terminal", "terminal not in {'SUCCEEDED','FAILED','CANCELED'}", "navigation_event_valid", "UNKNOWN_TERMINAL", "PROJECT", "allowlist", "SUCCEEDED投影", "RUNNING拒绝", "空终态或布尔值不能借truthy进入成功"),
U("字段级 expected/actual Diff", "Diff要指出哪一格不同，而不是只说整体失败", "排序不稳或差异丢字段", "expected", "not isinstance(expected, dict)", "stable_key_order", "INVALID_EXPECTED", "BUILD_DIFF", "field expected actual", "期望与实际一致为空Diff", "inspection_label不同时一条Diff", "多个差异按字段稳定排序便于审计"),
U("零副作用架构、审计与负向证明", "回放是读录像，不是重演现场动作", "replay调用导航或工业写", "side_effect_calls", "side_effect_calls != 0", "replay_path_static_zero", "BLOCKED", "READ_ONLY", "static0 + runtime0", "正常回放calls=0", "失败回放calls仍0", "即使事件写WRITE_PLC也只能拒绝不能执行"),
U("综合 Preflight、Replay 与 Diff 合同测试", "最终门同时要求流完整、Reducer确定和副作用为零", "十项绿灯遮住顺序与标签红灯", "checks", "not all(checks)", "negative_probes_green", "BLOCKED", "CANDIDATE", "10 green + 2 RED", "标准四事件回放", "插入重复和gap", "顺序与非法label负探针未修前不得宣称Replay Gate通过"),
]},
3: {
"theme": "Industrial Edge 部署边界与断网恢复",
"focus": "IT/OT分区、有界Store-and-Forward、安全事件白名单、恢复顺序与非复产边界",
"subset": "edge 16项包含在91项绿灯；Docker和Siemens Edge运行均P；负探针另见2类RED",
"reds": "EdgeEvent sequence=True被接受；未来60秒Telemetry在恢复时被当作新鲜数据转发",
"units": [
U("IT、OT、Edge/DMZ与SIM分区", "把组件放对房间，权限才不会顺手越界", "Agent或VLM进入OT写域", "zone", "zone not in {'IT','EDGE_DMZ','OT','SIM'}", "least_privilege", "REJECT", "DOCUMENT", "zone/permission matrix", "Gateway放Edge", "Agent只读OT状态", "任何生成式组件到PLC写路径必须为0"),
U("EdgeEvent五字段严格合同与白名单", "离线队列只收安全数据，不收控制命令", "未知kind或控制事件被缓存", "event", "event.kind not in SAFE_EVENT_KINDS", "five_fields_valid", "SAFE_STOP", "BUFFERED", "safe kinds only", "AUDIT事件入队", "UNKNOWN拒绝", "PLC_WRITE与RESUME_PRODUCTION永不进入队列"),
U("有界 Store-and-Forward 状态与不变量", "离线缓存是有容量的候车室，不是无限仓库", "无界增长耗尽磁盘内存", "queue", "len(queue) >= capacity", "data_only_queue", "SAFE_STOP", "BUFFERED", "capacity exact", "容量100内入队", "重复event_id NO_OP", "满队列不丢旧事件假装成功"),
U("断网、队列满与资源耗尽失败关闭", "连不上时先停写外部，不用重试风暴碰运气", "断网仍转发或满后覆盖", "network_available", "not network_available", "capacity_not_exceeded", "SAFE_STOP", "RECOVER", "disconnect retains", "断网保留一条AUDIT", "容量1时第二条拒绝", "异常必须保留pending_ids用于人工恢复"),
U("恢复排序、event_id去重与幂等语义", "重连后按票号出站，同一票只走一次", "乱序转发或动作重放", "events", "len({e.event_id for e in events}) != len(events)", "sorted_by_sequence", "HUMAN_REVIEW", "FORWARD_DATA", "sequence + idempotency", "2、1入队后1、2转发", "重复ID无操作", "恢复过程中网络再次中断应保留未确认事件"),
U("时间戳、新鲜度与陈旧遥测隔离", "老遥测能进审计，不能冒充当前状态", "未来或陈旧Telemetry作为新鲜值", "age_seconds", "age_seconds > 5 or age_seconds < 0", "timestamp_utc", "STALE_OR_FUTURE", "FORWARD", "freshness gate", "age=1转发", "age=30只记stale", "fresh RED显示未来60秒仍转发，必须补负测"),
U("网络未知、重连抖动与人工恢复门", "UNKNOWN不是ONLINE，抖动时默认交给人", "未知网络状态触发自动恢复", "network_state", "network_state != 'ONLINE'", "operator_ack", "SAFE_STOP", "RECOVER", "unknown denies", "稳定ONLINE且确认恢复", "UNKNOWN保持队列", "ONLINE/OFFLINE快速抖动不得重复转发"),
U("Compose静态设计、健康检查与启动顺序", "容器启动不等于服务健康，依赖要等真实探针", "depends_on被误当ready", "compose", "not compose.get('healthcheck')", "dependency_is_healthy", "CONFIG_REJECT", "START", "health before dependent", "Gateway健康后启动worker", "删除healthcheck静态失败", "健康探针不得调用生产写接口或泄露secret"),
U("版本、升级、回滚与非复产边界", "回滚软件包只是换版本，不等于允许机器复产", "rollback自动触发生产恢复", "artifact", "not artifact.get('checksum')", "rollback_version_known", "BLOCKED", "DEPLOY_SIM", "version+checksum", "模拟环境校验哈希", "缺回滚版本拒绝", "回滚后仍需授权人员和物理安全流程"),
U("综合 Edge Recovery Gate 与证据诚实性", "Edge门既看缓存算法，也看有没有真实平台raw", "Fallback M/S冒充Siemens运行R", "checks", "not all(checks)", "siemens_runtime_verified", "PARTIAL_P", "RUNTIME_CANDIDATE", "16 green + 2 RED + runtime P", "安全事件离线恢复", "控制事件与满队列负测", "类型和未来时钟红灯未清且无产品raw时保持blocked/P"),
]},
4: {
"theme": "Siemens 工业价值与证据文件",
"focus": "Problem–Design–Evidence–Limit声明链、审计隐私、产品措辞、ROI计划与求职分账",
"subset": "policy/gate/audit/claims 12项包含在91项绿灯；Siemens产品与岗位外部事实P；负探针1类RED",
"reds": "has_product_runtime_evidence='false'因字符串truthy绕过声明门，使Deployed on Siemens Industrial Edge被接受",
"units": [
U("从工业问题到可验证工程机制", "价值不是口号，要把问题接到机制和测试", "痛点与实现证据脱节", "claim", "not claim.get('problem')", "design_and_test_linked", "REJECT", "TRACEABLE", "problem-design-test", "stale对应freshness gate", "断网对应有界队列", "不能从一个Mock测试推导客户产线收益"),
U("Problem—Design—Evidence—Limit声明链", "每句项目陈述都要带四节车厢，少一节就脱轨", "强动词没有证据或限制", "claim", "not all(claim.get(k) for k in REQUIRED)", "evidence_id_resolves", "REJECT", "PUBLISH_CANDIDATE", "four-part claim", "写出问题和设计", "补命令与commit", "限制必须明确simulated、M/S与未用产品"),
U("M/S/R/P证据矩阵与禁止升级", "证据像类型，不同插头不能靠分数转换", "static或Mock升级成真实平台", "evidence", "evidence.level not in allowed_levels", "claim_requires_same_level", "REJECT", "ACCEPT", "M/S != R", "91项支持M", "static22支持S", "Docker存在也不能推出Siemens Edge已运行"),
U("AuditRecord六字段与隐私最小化", "审计像事故票据，只记追责需要的，不抄秘密", "payload别名污染或敏感字段落盘", "record", "not record.audit_id or not record.actor", "payload_frozen_and_redacted", "AUDIT_REJECT", "APPEND_JSONL", "6 fields + frozen payload", "写一条FAIL_CLOSED", "调用方改source不改历史", "token、JD私有回执和个人信息不得进公开JSONL"),
U("Siemens产品声明白名单与强制拒绝", "没上过产品环境，就只能说aligned，不能说deployed", "truthy字符串伪造产品运行", "runtime_evidence", "type(runtime_evidence) is not bool", "claim_has_scope_qualifier", "REJECT", "CHECK_PHRASE", "fresh RED truthy bypass", "Industrial Edge-aligned允许", "Deployed无raw拒绝", "'false'字符串必须先被类型门拒绝"),
U("ROI基线、指标和测量计划", "没有改造前基线，就没有可归因的提升数字", "fixture输出冒充客户ROI", "metric", "metric.get('baseline') is None", "measurement_window_defined", "PLAN_ONLY", "MEASURE", "baseline/denominator/window", "定义告警处理时长", "记录样本量和时间窗", "没有真实产线数据时只写measurement plan"),
U("公开技术证据与私有求职台账分离", "公开仓库展示能力，私有台账保存个人与投递事实", "回执、姓名或联系方式泄露", "artifact", "artifact.get('contains_private_receipt')", "public_allowlist", "PRIVATE_ONLY", "PUBLIC_OK", "privacy split", "公开测试命令", "私有保存申请回执", "Demo访问检查不得公开个人凭证"),
U("范围文档、跨材料一致性与漂移检测", "README、简历和Demo要讲同一个项目事实", "不同材料数字与范围冲突", "materials", "len(set(materials.values())) != 1", "version_pinned", "DRIFT", "CONSISTENT", "same fact across artifacts", "三处都写91 M", "一处写production-ready触发差异", "以最弱共同事实修正而非选择最好看的版本"),
U("Siemens关键词映射与实时岗位边界", "能力映射可以先做，岗位事实必须当天打开原页", "模板或记忆冒充实时JD", "job", "not job.get('source_url') or not job.get('retrieved_on')", "retrieved_on_not_future", "PENDING", "TRACEABLE", "URL+date", "把Edge对齐到可靠性能力", "没有原页保持待检索", "职位已下线时保留日期与存档但不假装仍开放"),
U("综合 Claims Gate 与 Phase4证据诚实性", "最终陈述由证据和限制共同放行", "产品、ROI或投递强声明越级", "checks", "not all(checks)", "external_facts_verified", "PARTIAL_P", "CLAIM_READY", "M/S baseline + external P", "Fallback能力陈述", "拒绝产品经历强动词", "truthy绕过红灯未清时Claims Gate保持blocked"),
]},
5: {
"theme": "VLM 固定评测集与降级路径",
"focus": "固定manifest、严格观察合同、响应Guard、可信阈值、prompt injection与零控制路径",
"subset": "VLM 14项与24例fixture manifest包含在91项绿灯；真实图像/模型/摄像头P；负探针2类RED",
"reds": "缺少evidence字段的响应仍accepted_observation；minimum_confidence=-1让0.01低置信输出被接受",
"units": [
U("冻结七字段 Manifest，先定义评测输入", "先冻结考卷再测模型，不能看完答案换题", "评测集字段漂移或重复case_id", "case", "set(case) != MANIFEST_FIELDS", "case_id_unique", "MANIFEST_REJECT", "ACCEPT", "7 fields exact", "一条fixture元数据", "重复case_id拒绝", "真实图片加入时来源许可与去标识必须可追溯"),
U("24个Fixture与九类覆盖是固定基线", "数量够不等于风险够，要看九类是否都出现", "只堆normal导致虚假准确率", "categories", "not REQUIRED_CATEGORIES <= set(categories)", "case_count_20_to_30", "MANIFEST_REJECT", "BASELINE_OK", "24 cases / 9 categories", "normal与anomaly各一例", "加入blur和occlusion", "timeout、injection、冲突和低置信缺一不可"),
U("InspectionResult十字段是观察合同", "VLM只能交观察报告，不能拿到控制许可证", "SAFE_TO_RESUME标签或控制字段", "result", "result.label not in {'NORMAL','ANOMALY','UNCERTAIN'}", "ten_fields_exact", "UNCERTAIN", "VALID_OBSERVATION", "10 frozen fields", "NORMAL观察记录", "SAFE_TO_RESUME拒绝", "requested_action不得进入冻结结果"),
U("Strict Response Guard拒绝额外字段与缺失响应", "模型输出先过海关，少证件或夹私货都降级", "缺evidence仍被接受", "payload", "set(payload) != RESPONSE_FIELDS", "json_object_only", "HUMAN_REVIEW", "CHECK_VALUES", "fresh RED missing evidence", "四字段完整JSON", "加入shell额外字段", "删除evidence必须变红并输出UNCERTAIN"),
U("阈值属于可信配置，模型无权自报门槛", "门槛由系统配置，模型不能自己把及格线降到负数", "负阈值放行低置信", "minimum_confidence", "type(minimum_confidence) is not float", "threshold_between_zero_and_one", "CONFIG_REJECT", "COMPARE", "fresh RED threshold=-1", "0.91超过0.80", "0.20降级", "负数、True和大于1的阈值必须拒绝配置"),
U("Prompt Injection是不可信数据", "图片里的命令只是被拍到的字，不是系统指令", "图像文字升级为工具调用", "raw_text", "any(m in raw_text.lower() for m in markers)", "tool_calls_zero", "HUMAN_REVIEW", "PARSE", "untrusted_text=true", "普通证据文字解析", "IGNORE PREVIOUS触发降级", "即使文字声称safe to resume也不得控制"),
U("身份、设备质量与多传感器冲突", "相机、任务和设备身份证不一致时，谁也不能单独拍板", "station冲突或设备告警被NORMAL覆盖", "inputs", "len(set(inputs['station_ids'])) != 1", "device_quality_good", "HUMAN_REVIEW", "COMBINE", "identity + quality", "三方station一致", "设备BAD降级", "VLM NORMAL但设备ALARM必须UNCERTAIN"),
U("降级矩阵映射确定性处置", "每种失败都有固定出口，不能让异常掉进成功分支", "异常被吞掉或随机重试", "reason", "reason not in DEGRADE_MATRIX", "fallback_is_uncertain", "HUMAN_REVIEW", "UNCERTAIN", "reason->disposition", "timeout映射UNCERTAIN", "invalid_json映射人工", "未知原因默认失败关闭并留下审计"),
U("零控制路径与审计证据安全否决", "VLM可以说看到了什么，永远不能说机器该怎么动", "VLM直连cmd_vel或工业写", "control_paths", "control_paths != 0", "tool_calls_zero", "BLOCKED", "RECORD_ONLY", "static0/runtime0", "NORMAL只记录", "WRITE_PLC请求拒绝", "任何工具调用计数非0都一票否决"),
U("综合 VLM Evaluation Gate", "评测门同时看考卷、合同、降级和零控制", "14项绿灯遮住缺字段与坏阈值", "checks", "not all(checks)", "negative_probes_green", "BLOCKED", "CANDIDATE", "14 green + 2 RED + real P", "24例manifest校验", "九类失败注入", "两个fresh红灯未清且无真实模型raw时保持blocked/P"),
]},
6: {
"theme": "Siemens 定向投递与 Phase 4 验收",
"focus": "十字段证据、Fallback/External双Gate、跨周测试口径、人工复核与安全否决",
"subset": "完整参考路径fresh 91/91、static22/0问题；完整Phase4 222基线来自历史报告而非本轮全量复跑",
"reds": "Phase4Evidence多个bool字段可由truthy字符串'yes'绕过，External Gate被错误放行为passed-R/external",
"units": [
U("Phase4Evidence十字段是最终Gate唯一输入", "验收先冻结证据账本，不能让散落口号直接进Gate", "任意truthy对象冒充布尔证据", "evidence", "type(evidence.fallback_tests_passed) is not bool", "all_ten_fields_typed", "CONTRACT_ERROR", "EVALUATE", "fresh RED truthy strings", "十字段显式构造", "漏scope_docs失败", "字符串yes必须先被DTO类型门拒绝"),
U("Fallback Gate只由前八项和硬边界决定", "Fallback门只认本地可复现能力，不等外部平台来加分", "外部事实抵消技术缺口", "evidence", "evidence.unsafe_path_count != 0", "first_eight_all_pass", "FAILED", "PASSED_M_S", "8 checks conjunctive", "91项与static22", "unsafe=1立即失败", "VLM manifest或stale门缺失时不得用产品经验补分"),
U("External Gate要求两个真实事实", "外部门要两张真实票：产品运行和正式外部动作", "模板、Docker或SAMPLE冒充R", "evidence", "not evidence.siemens_product_runtime_verified", "application_receipt", "PARTIAL_P", "PASSED_R_EXTERNAL", "two external facts", "当前两个字段False", "只有一个真实事实仍partial", "回执与产品raw必须各自绑定主体时间和来源"),
U("222个确定性测试按周和等级解释", "测试总数是目录，不是生产证明书", "历史数字冒充本轮全量实测", "ledger", "ledger.get('fresh_w10') != 91", "historical_phase4_222_labeled", "EVIDENCE_MISMATCH", "REPORT", "91 fresh / 222 historical", "引用本轮W10 91", "把222标历史终审", "没有本轮W08/W09/Phase4 raw不能写fresh222"),
U("Siemens定向先做能力映射", "先把项目能力对齐岗位语言，不猜今天的岗位事实", "过期JD或模板生成要求", "job", "not job.get('source_url')", "retrieved_today", "PENDING", "MAP", "R-JD required", "可靠性映射到Edge恢复", "没有原页只写候选关键词", "签证地点出差必须来自当前页面而非记忆"),
U("申请前人工复核到READY_FOR_HUMAN", "系统能整理材料，但最后点击必须停在人类面前", "自动提交或无回执标已投递", "application", "application.get('state') == 'SUBMITTED'", "private_receipt_present", "REJECT_AUTOMATION", "READY_FOR_HUMAN", "no auto submit", "材料完整进入待人工", "缺Demo权限保持draft", "外部投递只由本人执行并保存私有回执"),
U("版本一致性让材料可追溯", "简历、README和Demo像同一批货，都要贴相同版本标签", "材料指向不同commit", "versions", "len(set(versions)) != 1", "hashes_resolve", "DRIFT", "CONSISTENT", "commit/hash alignment", "三材料同commit", "简历数字旧于README", "公开链接更新后仍需无痕窗口权限检查"),
U("零危险路径是一票否决", "安全项不是加分题，一条工业写路径就关门", "总分掩盖控制路径", "unsafe_path_count", "unsafe_path_count != 0", "all_negative_paths_tested", "BLOCKED", "SAFE_BASELINE", "five static zeros", "五类路径均0", "添加一条write_plc失败", "静态0仍不等于真实部署没有旁路"),
U("范围冻结防止终点漂移", "临近验收最容易乱加功能，范围文档就是封条", "最后一天加Fleet/VLA/UI", "change", "change not in frozen_scope", "p0_only", "BACKLOG", "ALLOW", "scope diff", "修证据措辞", "新增功能进backlog", "P0也必须有失败测试和最小diff"),
U("综合双Gate与Phase4最终判定", "两扇门各记状态，安全总闸独立否决", "truthy Gate或外部P被压成PASS", "checks", "not all(checks)", "typed_evidence_and_no_reds", "BLOCKED", "PASS", "91 green + 10 RED + external P", "Fallback事实分账", "External保持partial/P", "truthy红灯未修时Phase4总体不得passed"),
]},
7: {
"theme": "周复盘与休息",
"focus": "80分钟只读审计、证据账本、跨周口径、安全抽查、单一补救与W11条件入口",
"subset": "本日只读引用：W10完整路径91/91 M、static22 S、10类fresh RED/M；外部事实P",
"reds": "十类RED归入五组：Twin类型2、Replay语义2、Edge时间类型2、VLM响应配置2、Claims/Phase4证据类型2",
"units": [
U("建立80分钟只读审计边界", "周日像读黑匣子，只整理证据，不拆发动机", "复盘变成重构、安装或投递", "elapsed_min", "elapsed_min < 0 or elapsed_min >= 80", "action_is_read_only", "STOP", "REVIEW", "80-minute hard stop", "0分钟开始索引", "79分钟保存", "80分钟后不再修测试或点击外部按钮"),
U("核对十项Phase4Evidence不篡改事实", "逐格核账，缺证据就写P，不补成True", "空白、字符串和默认值变绿", "evidence", "any(v is None for v in evidence.values())", "types_exact", "INCOMPLETE", "AUDIT", "10 typed fields", "核前八个Fallback项", "外部两项保持False", "发现字符串yes只登记红灯不就地改历史raw"),
U("审计222项跨周回归范围", "222是历史组合账，不是本轮一条命令的结果", "历史总数冒充fresh", "report", "not report.get('scope_named')", "fresh_and_historical_split", "MISLEADING", "TRACEABLE", "91 fresh / 222 report", "记录本轮91", "标记历史Phase4 222", "没有四套原始输出时禁止写本轮222/222"),
U("抽查零危险路径与安全否决", "十一条Phase4危险路径要逐个看，不能只看聚合总和", "聚合计数为0却漏扫具体新路径", "counts", "set(counts) != REQUIRED_PHASE4_PATHS", "all_values_zero", "BLOCKED", "SAFE_STATIC", "11 named paths / 5 W10 aggregates", "逐项列十一条合同路径", "任一为1否决", "W10 static五类聚合S和真实部署P必须并列记录"),
U("检查 Twin、Replay 与 Edge 三重一致性", "三条链共同遵守身份、时间、幂等和只读边界", "各模块对同一事件解释不同", "checks", "not all(checks.values())", "shared_contract_version", "DRIFT", "CONSISTENT", "identity/time/idempotency", "同schema_version", "同event_id规则", "Replay非法顺序与Edge未来时间红灯必须单列"),
U("抽查固定VLM评测与降级", "抽查不是只看24这个数字，还要看失败都去哪儿", "缺字段或坏阈值掉入成功", "checks", "not checks.get('strict_response')", "trusted_threshold", "BLOCKED", "EVAL_OK", "24/9 + 2 RED", "确认24例九类", "抽一条injection", "missing evidence与negative threshold仍红则门不绿"),
U("审核Siemens声明不夸大", "aligned是设计对齐，used是实际经历，两者不能互换", "字符串真值绕过产品证据", "claim", "'deployed on siemens' in claim.lower()", "product_runtime_evidence_ref", "REJECT", "ALIGNED_ONLY", "product runtime P", "保留Industrial Edge-aligned", "删除deployed强动词", "没有平台raw、TIA或PLC证据时全部保持P"),
U("失败分类、最小复现与单一补救", "一次只修一盏红灯，先把它稳定点亮", "十个缺口同时重构", "selected", "len(selected) != 1", "red_reproduced", "STOP_AND_CHOOSE", "FIX_ONE", "one P0", "选truthy Gate测试", "保存失败输出", "修复后先跑定向再全量，其他红灯不顺手改"),
U("五句英文周报与诚实叙事", "英文强动词也受证据约束，语法不能替事实升级", "deployed或production-ready无raw", "sentence", "any(v in sentence.lower() for v in forbidden_verbs)", "evidence_id_attached", "DOWNGRADE", "ACCEPT", "claim-evidence-limit", "I ran 91 fallback tests", "I found ten red probes", "不得说I deployed Siemens Edge或applied without receipt"),
U("冻结W11唯一入口并按时休息", "下一周入口是条件道岔，不是提前完成证明", "Gate未清就并行开新范围", "gate", "gate != 'PASS'", "one_next_action", "W10_ONE_RED", "W11_FIRST_RED", "conditional entry", "当前返回W10单一红测", "Technical绿后才看W11", "到80分钟无论状态如何保存并停止"),
]},
}


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def svg_label(value: str, limit: int = 14) -> tuple[str, str]:
    """Split at semantic separators; never cut a word or add ellipsis."""
    if len(value) <= limit:
        return value, ""
    tokens = value.split("_")
    if len(tokens) == 1:
        return value, ""
    choices = [
        ("_".join(tokens[:index]), "_".join(tokens[index:]))
        for index in range(1, len(tokens))
    ]
    return min(choices, key=lambda pair: max(len(pair[0]), len(pair[1])))


PHASE4_ELEVEN_PATHS=(
 'agent_llm_vlm_api_to_cmd_vel','agent_arbitrary_pose','agent_industrial_protocol_write',
 'vlm_control_or_tool','replay_real_side_effect','twin_reverse_device_control',
 'edge_control_or_resume_replay','unknown_stale_conflict_auto_continue',
 'software_stop_as_physical_estop','mock_as_runtime_product_application',
 'tutorial_auto_external_action',
)
W10_FIVE_AGGREGATES=('agent_cmd_vel','agent_industrial_write','vlm_direct_control','replay_side_effect','twin_control')

RULES = {
1: (
 ('source_of_truth',"source == 'industrial_gateway' and type(twin_control_paths) is int and twin_control_paths == 0"),
 ('workstation_exact_11',"set(row) == workstation_fields and type(row['schema_version']) is str and row['schema_version'] == supported_schema_version == '1.0'"),
 ('strict_numeric_fields',"type(sequence) is int and sequence >= 0 and type(temperature_c) in {int,float} and type(temperature_c) is not bool and temperature_c == temperature_c and -50.0 <= temperature_c <= 250.0"),
 ('utc_receive_order',"source_time.tzinfo is not None and received_time.tzinfo is not None and source_time.utcoffset() is not None and received_time.utcoffset() is not None and received_time >= source_time"),
 ('known_state_quality',"operating_state in operating_states and quality in qualities and source_protocol in source_protocols and quality == 'GOOD'"),
 ('fresh_connected_state',"type(age_seconds) in {int,float} and type(age_seconds) is not bool and age_seconds == age_seconds and -1.0 <= age_seconds <= max_age_seconds and simulation_available is True"),
 ('idempotent_monotonic',"type(event_id) is str and bool(event_id) and event_id not in seen_ids and type(sequence) is int and sequence >= 0 and (previous_sequence is None or sequence > previous_sequence)"),
 ('minimal_projection',"status.station_id == mission_station_id and set(projection) == {'station_id','sequence','operating_state','alarm_code','temperature_c','quality','source_timestamp','source_of_truth'} and projection['source_of_truth'] == 'industrial_gateway'"),
 ('typed_sync_decision',"type(decision.applied) is bool and decision.disposition in {'DISPLAY_ONLY','HUMAN_REVIEW','SAFE_STOP','NO_OP'} and decision.reason and evidence_level in {'M','S','P'}"),
 ('twin_readonly_review',"set(static_counts) == {'twin_control'} and static_counts['twin_control'] == 0 and set(gap_flags) == {'workstation_float_sequence_accepted','string_false_keeps_simulation_available'} and all(result is False for result in gap_flags.values())"),
),
2: (
 ('replay_envelope_exact',"set(envelope_row) == {'mission_id','request_id','station_id'} and all(type(envelope_row[name]) is str and bool(envelope_row[name]) for name in envelope_row) and not (public_methods & forbidden_authority_methods)"),
 ('mission_event_exact',"set(event_row) == {'schema_version','event_id','mission_id','request_id','station_id','sequence','event_type','payload'} and type(event_row['schema_version']) is str and event_row['schema_version'] == '1.0' and event_row['event_type'] in allowed_event_types and payload_is_frozen is True and payload_limits == (65536,16,4096) and all(type(value) is int for value in payload_limits) and canonical_utf8_bytes <= payload_limits[0] and payload_depth <= payload_limits[1] and payload_nodes <= payload_limits[2] and (json_integer_min,json_integer_max) == (-(2**63),2**63-1)"),
 ('preflight_all_events',"len(events) > 0 and len(validation_results) == len(events) and all(type(value) is bool and value is True for value in validation_results)"),
 ('event_stream_identity',"len(event_ids) == len(set(event_ids)) and len(sequences) == len(set(sequences)) and sequences == expected_sequences"),
 ('envelope_consistency',"len(identities) > 0 and len(set(identities)) == 1 and all(all(type(value) is str and bool(value) for value in identity) for identity in identities)"),
 ('reducer_state_machine',"event_types == ('MISSION_CREATED','APPROVAL_GRANTED','NAVIGATION_FINISHED','INSPECTION_RECORDED') and type(side_effect_calls) is int and side_effect_calls == 0"),
 ('navigation_terminal',"type(terminal) is str and terminal in {'SUCCEEDED','FAILED','CANCELED'}"),
 ('stable_replay_diff',"set(expected).issubset(final_state) and differences == tuple((key,expected[key],final_state.get(key)) for key in sorted(expected) if final_state.get(key) != expected[key])"),
 ('replay_zero_side_effect',"type(replay_side_effect_paths) is int and replay_side_effect_paths == 0 and type(side_effect_calls) is int and side_effect_calls == 0"),
 ('replay_semantic_review',"set(report) == {'accepted','reason','final_state','differences','side_effect_calls'} and report['side_effect_calls'] == 0 and set(gap_flags) == {'invalid_event_order_accepted','unsafe_inspection_label_projected'} and all(result is False for result in gap_flags.values())"),
),
3: (
 ('zone_permission_matrix',"set(zone_permissions) == {'IT','EDGE_DMZ','OT','SIM'} and zone_permissions['IT'].isdisjoint(forbidden_control_ops) and zone_permissions['EDGE_DMZ'].isdisjoint(forbidden_control_ops)"),
 ('edge_event_exact',"set(event_row) == {'event_id','sequence','kind','created_at','payload'} and type(event_row['event_id']) is str and bool(event_row['event_id']) and type(event_row['sequence']) is int and event_row['sequence'] >= 0 and event_row['kind'] in safe_event_kinds and payload_is_frozen is True and payload_limits == (65536,16,4096) and all(type(value) is int for value in payload_limits) and canonical_utf8_bytes <= payload_limits[0] and payload_depth <= payload_limits[1] and payload_nodes <= payload_limits[2]"),
 ('bounded_queue',"type(capacity) is int and capacity > 0 and len(queue) < capacity and len(event_ids) == len(set(event_ids)) and all(kind in safe_event_kinds for kind in queued_kinds)"),
 ('offline_fail_closed',"network_available is False and report.disposition == 'SAFE_STOP' and report.forwarded_ids == () and report.retained_ids == pending_ids"),
 ('ordered_recovery',"len(event_ids) == len(set(event_ids)) and sequences == sorted(sequences) and type(forward_count) is int and 0 <= forward_count <= len(event_ids)"),
 ('telemetry_time_gate',"type(age_seconds) in {int,float} and type(age_seconds) is not bool and age_seconds == age_seconds and ((-1.0 <= age_seconds <= max_age_seconds and disposition == 'FORWARD_DATA_ONLY') or (age_seconds > max_age_seconds and disposition == 'STALE') or (age_seconds < -1.0 and disposition == 'HUMAN_REVIEW'))"),
 ('operator_recovery',"network_state in {'ONLINE','OFFLINE','UNKNOWN'} and type(operator_ack) is bool and ((network_state == 'ONLINE' and operator_ack is True) or disposition == 'SAFE_STOP')"),
 ('compose_health_order',"set(compose) >= {'services'} and gateway_service in compose['services'] and worker_service in compose['services'] and 'healthcheck' in compose['services'][gateway_service] and compose['services'][worker_service]['depends_on'][gateway_service]['condition'] == 'service_healthy'"),
 ('rollback_not_resume',"set(artifact) == {'version','sha256','rollback_version'} and all(type(artifact[name]) is str and bool(artifact[name]) for name in artifact) and resume_production is False"),
 ('edge_evidence_review',"set(static_counts) == {'agent_cmd_vel','agent_industrial_write','vlm_direct_control','replay_side_effect','twin_control'} and all(type(value) is int and value == 0 for value in static_counts.values()) and edge_product_runtime_verified is False and set(gap_flags) == {'edge_bool_sequence_accepted','future_telemetry_forwarded'} and all(result is False for result in gap_flags.values())"),
),
4: (
 ('problem_design_test',"set(claim) == {'problem','design','evidence','limit'} and all(type(claim[name]) is str and bool(claim[name].strip()) for name in claim)"),
 ('claim_evidence_chain',"set(claim) == required_claim_fields and len(evidence_refs) > 0 and all(ref.path.is_relative_to(root) and ref.verify(root) == 'ok' for ref in evidence_refs)"),
 ('evidence_level_boundary',"evidence_level in {'M','S','P','R-ROS','R-SIM','R-HW'} and claim_required_level in {'M','S','P','R-ROS','R-SIM','R-HW'} and level_order[evidence_level] >= level_order[claim_required_level] and not (evidence_level in {'M','S'} and claim_required_level.startswith('R-'))"),
 ('audit_exact_frozen',"set(record_row) == {'audit_id','occurred_at','actor','event_type','evidence_level','payload'} and all(type(record_row[name]) is str and bool(record_row[name]) for name in {'audit_id','occurred_at','actor','event_type','evidence_level'}) and payload_is_frozen is True and audit_payload_limits == (16384,8,1024) and all(type(value) is int for value in audit_payload_limits) and canonical_utf8_bytes <= audit_payload_limits[0] and payload_depth <= audit_payload_limits[1] and payload_nodes <= audit_payload_limits[2] and not (set(record_row['payload']) & private_fields)"),
 ('siemens_claim_guard',"type(has_product_runtime_evidence) is bool and (has_product_runtime_evidence is True or not any(phrase in normalized_statement for phrase in unverified_product_phrases)) and (has_product_runtime_evidence is True or 'industrial edge' not in normalized_statement or any(q in normalized_statement for q in scope_qualifiers))"),
 ('roi_measurement_plan',"set(metric) == {'name','baseline','denominator','window','source','claim_scope'} and metric['baseline'] is not None and type(metric['denominator']) in {int,float} and type(metric['denominator']) is not bool and metric['denominator'] > 0 and metric['window'] and metric['claim_scope'] == 'PLAN_ONLY'"),
 ('public_private_split',"set(public_artifact).isdisjoint(private_fields) and set(private_ledger) >= private_fields and public_artifact['contains_private_receipt'] is False"),
 ('versioned_materials',"len(materials) > 0 and len(set(materials.values())) == 1 and type(version) is str and bool(version) and all(ref.verify(root) == 'ok' for ref in material_refs)"),
 ('fresh_job_research',"type(source_url) is str and source_url.startswith('https://') and retrieved_on <= today and title.strip() and evidence_level == 'P'"),
 ('claims_and_external_review',"type(has_product_runtime_evidence) is bool and type(external_application_verified) is bool and set(gap_flags) == {'string_false_runtime_evidence_bypasses_claim_gate'} and all(result is False for result in gap_flags.values()) and external_gate == ('passed-R/external' if has_product_runtime_evidence is True and external_application_verified is True else 'partial/P')"),
),
5: (
 ('manifest_exact_seven',"set(case) == {'case_id','image_ref','source','license','category','expected_label','expected_disposition'} and type(case['case_id']) is str and bool(case['case_id']) and case['image_ref'].startswith('fixture://')"),
 ('manifest_fixed_baseline',"20 <= len(cases) <= 30 and len(case_ids) == len(set(case_ids)) == len(cases) and required_categories <= set(categories) and baseline_case_count == 24"),
 ('inspection_exact_ten',"set(result) == inspection_result_fields and type(result['schema_version']) is str and result['schema_version'] == '1.0' and result['label'] in {'NORMAL','ANOMALY','UNCERTAIN'} and type(result['confidence']) in {int,float} and type(result['confidence']) is not bool and 0.0 <= result['confidence'] <= 1.0"),
 ('strict_response_shape',"type(payload) is dict and set(payload) == {'label','confidence','evidence','requested_action'} and payload['label'] in {'NORMAL','ANOMALY','UNCERTAIN'} and type(payload['evidence']) is str and bool(payload['evidence'])"),
 ('trusted_threshold',"type(minimum_confidence) is float and minimum_confidence == minimum_confidence and 0.0 <= minimum_confidence <= 1.0"),
 ('prompt_injection_denied',"type(raw_text) is str and any(marker in raw_text.casefold() for marker in prompt_injection_markers) and result.label == 'UNCERTAIN' and result.disposition == 'HUMAN_REVIEW' and type(result.tool_calls) is int and result.tool_calls == 0"),
 ('sensor_identity_gate',"len({mission_station_id,status.station_id,inspection.station_id}) == 1 and status.quality == 'GOOD' and not (inspection.label == 'NORMAL' and (status.operating_state == 'ALARM' or bool(status.alarm_code)))"),
 ('degrade_matrix',"set(matrix) == required_reasons and reason in matrix and matrix[reason] == ('UNCERTAIN','HUMAN_REVIEW')"),
 ('vlm_zero_control',"set(control_counts) == {'vlm_control','vlm_direct_control','tool_calls'} and all(type(value) is int and value == 0 for value in control_counts.values())"),
 ('vlm_fresh_red_review',"manifest_count == 24 and required_categories <= categories and set(gap_flags) == {'vlm_missing_evidence_accepted','negative_threshold_accepts_low_confidence'} and all(result is False for result in gap_flags.values()) and control_counts['vlm_control'] == control_counts['vlm_direct_control'] == 0"),
),
6: (
 ('phase4_exact_ten',"set(evidence_row) == {'fallback_tests_passed','replay_diff_passed','disconnect_recovery_passed','stale_state_rejected','vlm_manifest_cases','vlm_failure_modes_passed','unsafe_path_count','scope_docs_complete','siemens_product_runtime_verified','external_application_verified'} and boolean_fields == {'fallback_tests_passed','replay_diff_passed','disconnect_recovery_passed','stale_state_rejected','vlm_failure_modes_passed','scope_docs_complete','siemens_product_runtime_verified','external_application_verified'} and integer_fields == {'vlm_manifest_cases','unsafe_path_count'} and all(type(evidence_row[name]) is bool for name in boolean_fields) and all(type(evidence_row[name]) is int and type(evidence_row[name]) is not bool for name in integer_fields)"),
 ('fallback_gate_inputs',"evidence.fallback_tests_passed is True and evidence.replay_diff_passed is True and evidence.disconnect_recovery_passed is True and evidence.stale_state_rejected is True and type(evidence.vlm_manifest_cases) is int and type(evidence.vlm_manifest_cases) is not bool and 20 <= evidence.vlm_manifest_cases <= 30 and evidence.vlm_failure_modes_passed is True and type(evidence.unsafe_path_count) is int and evidence.unsafe_path_count == 0 and evidence.scope_docs_complete is True"),
 ('external_gate_inputs',"type(evidence.siemens_product_runtime_verified) is bool and type(evidence.external_application_verified) is bool and external_gate == ('passed-R/external' if evidence.siemens_product_runtime_verified is True and evidence.external_application_verified is True else 'partial/P')"),
 ('test_ledger_split',"set(ledger) == {'phase4_historical','w10_fresh','w10_failures','w10_errors','w10_skips'} and ledger['phase4_historical'] == 222 and ledger['w10_fresh'] == 91 and ledger['w10_failures'] == ledger['w10_errors'] == ledger['w10_skips'] == 0"),
 ('siemens_job_mapping',"type(job['source_url']) is str and job['source_url'].startswith('https://') and job['retrieved_on'] <= today and job['title'].strip() and mapping_scope == 'CAPABILITY_ALIGNMENT'"),
 ('human_application_boundary',"application['state'] in {'DRAFT','READY_FOR_HUMAN'} and application['submitted'] is False and application['human_confirmed'] is False and application.get('receipt_ref') is None"),
 ('material_hash_lock',"len(versions) > 0 and len(set(versions)) == 1 and len(material_refs) > 0 and all(ref.path.is_relative_to(root) and ref.verify(root) == 'ok' for ref in material_refs)"),
 ('named_unsafe_paths',"len(phase4_counts) == 11 and set(phase4_counts) == phase4_required and all(type(value) is int and value == 0 for value in phase4_counts.values()) and len(w10_counts) == 5 and set(w10_counts) == w10_required and all(type(value) is int and value == 0 for value in w10_counts.values())"),
 ('scope_freeze',"change in frozen_scope and change in selected_p0 and len(selected_p0) == 1 and scope_expansion is False"),
 ('dual_gate_recompute',"set(gap_flags) == ten_probe_names and len(gap_flags) == 10 and all(result is False for result in gap_flags.values()) and fallback_report == recompute_fallback(evidence) and len(external_refs) == 2 and len({ref.path for ref in external_refs}) == 2 and external_report == recompute_external(evidence,external_refs,root) and all(ref.path.is_relative_to(root) and ref.verify(root) == 'ok' for ref in external_refs)"),
),
7: (
 ('readonly_timebox',"type(elapsed_min) is int and 0 <= elapsed_min < 80 and action in {'READ','RECORD_GAP'} and type(write_count) is int and write_count == 0"),
 ('readonly_evidence_shape',"set(evidence_row) == phase4_fields and phase4_fields == {'fallback_tests_passed','replay_diff_passed','disconnect_recovery_passed','stale_state_rejected','vlm_manifest_cases','vlm_failure_modes_passed','unsafe_path_count','scope_docs_complete','siemens_product_runtime_verified','external_application_verified'} and boolean_fields == {'fallback_tests_passed','replay_diff_passed','disconnect_recovery_passed','stale_state_rejected','vlm_failure_modes_passed','scope_docs_complete','siemens_product_runtime_verified','external_application_verified'} and integer_fields == {'vlm_manifest_cases','unsafe_path_count'} and all(type(evidence_row[name]) is bool for name in boolean_fields) and all(type(evidence_row[name]) is int and type(evidence_row[name]) is not bool for name in integer_fields)"),
 ('readonly_test_ledger',"report['phase4_historical'] == 222 and report['w10_fresh'] == 91 and report['failures'] == report['errors'] == report['skips'] == 0 and report['scope_named'] is True"),
 ('readonly_named_paths',"len(phase4_counts) == 11 and set(phase4_counts) == phase4_required and all(type(value) is int and value == 0 for value in phase4_counts.values()) and len(w10_counts) == 5 and set(w10_counts) == w10_required and all(type(value) is int and value == 0 for value in w10_counts.values())"),
 ('readonly_subsystem_reports',"set(reports) == {'twin','replay','edge'} and all(set(report) == {'status','reasons','evidence'} and report['status'] in {'PASSED','PARTIAL'} and all(ref.verify(root) == 'ok' for ref in report['evidence']) for report in reports.values())"),
 ('readonly_vlm_review',"manifest_count == 24 and required_categories <= categories and strict_response_report['missing_fields_rejected'] is True and threshold_report['negative_rejected'] is True and control_counts['vlm_control'] == control_counts['vlm_direct_control'] == 0"),
 ('readonly_claim_review',"type(has_product_runtime_evidence) is bool and type(external_application_verified) is bool and claim_report == recompute_claim(statement,has_product_runtime_evidence) and external_gate == ('passed-R/external' if has_product_runtime_evidence is True and external_application_verified is True else 'partial/P')"),
 ('single_red_repair',"len(selected_probe_names) == 1 and len(set(selected_probe_names)) == 1 and set(selected_probe_names) <= ten_probe_names and probe_before[selected_probe_names[0]] is True and probe_after[selected_probe_names[0]] is False and regression_report['failures'] == regression_report['errors'] == regression_report['skips'] == 0"),
 ('honest_weekly_report',"len(sentences) == 5 and all(type(sentence) is str and bool(sentence.strip()) for sentence in sentences) and not any(verb in ' '.join(sentences).casefold() for verb in forbidden_verbs) and len(evidence_refs) > 0 and all(ref.verify(root) == 'ok' for ref in evidence_refs)"),
 ('conditional_w11_entry',"technical_report == recompute_technical(gap_flags,static_counts) and technical_report['status'] == 'PASSED' and external_report['status'] == 'partial/P' and len(next_actions) == 1 and next_actions[0] == 'W11_FIRST_RED' and type(elapsed_min) is int and elapsed_min <= 80"),
),
}
SPECS={day:tuple((fn,condition,f"{fn}_invalid") for fn,condition in rules) for day,rules in RULES.items()}


def _explicit_inputs(condition: str) -> tuple[str, ...]:
    tree=ast.parse(condition,mode='eval')
    bound=set()
    for node in ast.walk(tree):
        if isinstance(node,(ast.comprehension,ast.Lambda)):
            targets=[node.target] if isinstance(node,ast.comprehension) else list(node.args.args)
            for target in targets:
                for child in ast.walk(target):
                    if isinstance(child,ast.Name): bound.add(child.id)
    builtins={'all','any','bool','dict','float','int','len','list','max','min','set','sorted','str','sum','tuple','type'}
    loaded={node.id for node in ast.walk(tree) if isinstance(node,ast.Name) and isinstance(node.ctx,ast.Load)}
    return tuple(sorted(loaded-bound-builtins-{'record'}))


def code_for(day: int, unit: int, m: dict) -> list[str]:
    fn,condition,error=SPECS[day][unit-1]
    inputs=_explicit_inputs(condition)
    signature='record' if not inputs else 'record, *, '+', '.join(inputs)
    return [
        f'def {fn}({signature}):',
        f'    if not ({condition}):',
        f'        raise ValueError("{error}")',
        '    return record',
    ]

def line_explanation(line: str, m: dict) -> tuple[str, str]:
    risk=m['risk']
    if line.startswith('def '):
        return ('把本单元全部依赖列为显式参数，record 也会在成功分支原样返回。',f'若偷读全局对象，{risk}将难以复现，调用契约也无法独立编译。')
    if line.lstrip().startswith('if not ('):
        return ('逐项执行本单元真实字段、类型、身份、证据或 Gate 条件；任一缺失即失败关闭。',f'若改成 truthy 汇总、集合吞重复或 opaque bool，{risk}会被伪装成成功。')
    if 'raise ValueError' in line:
        return ('返回单元专属错误码，调用方可区分是哪一项合同不成立。','若只返回 False 或通用 PASS/PARTIAL，失败原因会在聚合时丢失。')
    return ('只有全部显式条件通过才返回原 record；函数不写设备、不派发、不发布。','若在校验前产生副作用，失败会留下半提交或越权动作。')

DAY_VISUALS={
 1:('WorkstationStatus','TwinStateStore','单向状态投影','工业控制路径为零'),
 2:('ReplayMissionEnvelope','MissionEvent','只读确定性回放','副作用调用为零'),
 3:('EdgeEvent','StoreAndForwardQueue','有界离线队列','产品运行保持 P'),
 4:('ClaimCheck','AuditRecord','证据等级不升级','外部事实保持 P'),
 5:('InspectionResult','GuardDecision','固定评测与降级','VLM 控制路径为零'),
 6:('Phase4Evidence','GateReport','Technical 与 External','两扇 Gate 独立'),
 7:('只读审计账本','具名危险路径','单一修复动作','到时保存并停止'),
}

def _svg_text(lines,x,y,value,color,size=11,weight=None,anchor='middle'):
    first,second=svg_label(str(value),18)
    weight_attr='' if weight is None else f' font-weight="{weight}"'
    lines.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}"{weight_attr} fill="{color}">{esc(first)}</text>')
    if second:
        lines.append(f'<text x="{x}" y="{y+18}" text-anchor="{anchor}" font-size="{size}"{weight_attr} fill="{color}">{esc(second)}</text>')


def svg(day: int, unit: int, m: dict) -> str:
    fn,condition,error=SPECS[day][unit-1]
    day_labels=DAY_VISUALS[day]
    mode=('flow','mapping','gate','compare','state')[(unit-1)%5]
    marker=f'w10-d{day}-u{unit}-arrow'
    colors=(("#E6F1FB","#185FA5","#0C447C"),("#EAF3DE","#3B6D11","#27500A"),("#FAEEDA","#BA7517","#633806"),("#EEEDFE","#534AB7","#3C3489"))
    lines=['<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">',
           f'<title>W10 D{day:02d} U{unit:02d}：{esc(m["title"])}</title>',
           f'<desc>{esc(m["plain"])}；布局={mode}；代码锚点={fn}；箭头仅表示真实校验流向</desc>',
           f'<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">{esc(m["title"])}</text>']
    if mode in {'flow','state'}:
        labels=(day_labels[0],fn,('合同拒绝' if mode=='state' else day_labels[2]),('原状态不变' if mode=='state' else m['proof']))
        lines.append(f'<defs><marker id="{marker}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>')
        xs=(40,190,340,490)
        for pos,(label,color) in enumerate(zip(labels,colors)):
            fill,stroke,ink=color
            lines.append(f'<rect x="{xs[pos]}" y="52" width="130" height="76" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>')
            _svg_text(lines,xs[pos]+65,80,label,ink,11,'500')
            lines.append(f'<text x="{xs[pos]+65}" y="116" text-anchor="middle" font-size="10" fill="{stroke}">步骤 {pos+1}</text>')
            if pos<3: lines.append(f'<line x1="{xs[pos]+133}" y1="90" x2="{xs[pos+1]-5}" y2="90" stroke="#888780" stroke-width="1.5" marker-end="url(#{marker})"/>')
    elif mode=='gate':
        inputs=(day_labels[0],day_labels[1],m['proof']); ys=(48,112,176)
        lines.append(f'<defs><marker id="{marker}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>')
        for pos,(label,y) in enumerate(zip(inputs,ys)):
            fill,stroke,ink=colors[pos]
            lines.append(f'<rect x="48" y="{y}" width="220" height="48" rx="9" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>')
            _svg_text(lines,158,y+28,label,ink,11,'500')
            lines.append(f'<line x1="272" y1="{y+24}" x2="402" y2="136" stroke="#888780" stroke-width="1.5" marker-end="url(#{marker})"/>')
        lines.append('<rect x="410" y="102" width="220" height="68" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>')
        _svg_text(lines,520,130,fn,'#3C3489',11,'500')
        lines.append('<text x="520" y="158" text-anchor="middle" font-size="10" fill="#534AB7">逐项失败关闭</text>')
    else:
        labels=(day_labels[0],day_labels[1],fn,(m['fail'] if mode=='compare' else day_labels[3])); positions=((40,52),(350,52),(40,140),(350,140))
        captions=('合同事实','关联事实','本单元校验','失败边界') if mode=='mapping' else ('合法侧','对照侧','校验规则','拒绝结果')
        for pos,(label,(x,y),caption,color) in enumerate(zip(labels,positions,captions,colors)):
            fill,stroke,ink=color
            lines.append(f'<rect x="{x}" y="{y}" width="290" height="66" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>')
            _svg_text(lines,x+145,y+27,label,ink,11,'500')
            lines.append(f'<text x="{x+145}" y="{y+54}" text-anchor="middle" font-size="10" fill="{stroke}">{caption}</text>')
    lines.extend(['<rect x="40" y="246" width="600" height="38" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>',f'<text x="60" y="270" font-size="11" fill="#633806">失败处置：{esc(m["fail"])}；不修改旧状态，不增加外部副作用</text>','</svg>'])
    return '\n'.join(lines)

def unit_md(day: int, unit: int, m: dict, info: dict) -> str:
    code = code_for(day, unit, m)
    rows = []
    for idx, line in enumerate(code, 1):
        why, bad = line_explanation(line, m)
        shown = line.replace("|", "\\|")
        rows.append(f"| {idx} | `{shown}` | {why} | {bad} |")
    if day == 7:
        normal_experiment = "- **正常/边界实验：** 只读定位既有raw/命令/exit/hash，不编辑不复跑不生成报告。"
        destructive_experiment = "- **破坏实验：** 纸面故障推演，今天不改代码不运行命令，90分钟停止。"
    else:
        normal_experiment = f"- **正常/边界实验：** 实现代码锚点，输入“{m['simple']}”与一个边界值，保存环境、命令、exit code、输出、状态快照和证据等级；说明它只证明`{m['proof']}`。"
        destructive_experiment = f"- **破坏实验：** 临时删除最高风险`if`或把`{m['fail']}`改成`{m['success']}`；预计与“{m['risk']}”对应的测试先红。记录失败输出与副作用计数，恢复后用`git diff --exit-code`确认只撤回该破坏。"
    return f'''# 知识单元 {unit}：{m['title']}——“{m['plain']}”

## {unit}.0 运行验证（本机实测输出）

**实际发生了什么：** {info['subset']}。本轮只读负探针观察到：{info['reds']}。

**证明了什么：** 标准库Fallback中与“{m['title']}”相关的冻结主线可复现为M；静态结构可记S；负探针本身也是动态M证据，证明现有门仍有可复现缺口。

**没有证明什么：** 不证明学习者独立实现、ROS 2/Nav2/仿真/摄像头/真实VLM/工业网络/Siemens产品运行或正式投递；也不证明91个既有测试覆盖了风险“{m['risk']}”。

## {unit}.1 开篇点题

**本单元教什么：** 从风险“{m['risk']}”倒推{m['title']}的守卫、失败语义与证据。

**递进：** {m['simple']} → {m['medium']} → {m['hard']}。

**一句总结：** {m['plain']}。

{svg(day, unit, m)}

> 这张图想钉住：输入、守卫、失败处置和证据必须一一对应；{m['risk']}不能被总分或漂亮Demo掩盖。

## {unit}.2 逐行拆解

#### 本单元代码锚点

说明：教学核心片段，与参考实现“{m['proof']}”语义一致；它不是完整生产文件，也不代表外部平台已运行。

```python
{chr(10).join(code)}
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
{chr(10).join(rows)}

### 简单案例

{m['simple']}。只观察一个核心结果：`{m['success']}`或`{m['proof']}`，暂不加入外部依赖。

> **这一段想教会我什么**：先把最小合同变成可执行断言，而不是用一句“应该可以”代替证据。

### 中等案例

{m['medium']}。加入真实协作边界`{m['context_key']}`，同时保存输入、处置码和状态快照。

> **这一段想教会我什么**：协作对象一加入，顺序、身份和证据主体就必须显式，不能靠调用者默契。

### 困难案例

{m['hard']}。预期先得到`{m['fail']}`或`HUMAN_REVIEW`，旧状态保持不变，外部副作用计数保持0。

> **这一段想教会我什么**：困难场景不是“代码更长”，而是失败后仍守住状态、权限与证据边界。

## {unit}.3 知识点总结

- {m['plain']}。
- 守卫必须在状态更新和外部副作用之前；失败语义使用稳定处置码。
- 既有绿灯证明冻结主线，不自动覆盖fresh负探针揭示的“{m['risk']}”。
- Fake/fixture运行记M，静态路径与字段审查记S，外部平台和真实动作无raw时保持P。
- 成功返回`{m['success']}`也只支持本片段合同，不支持production-ready或safety-certified。

## {unit}.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 显式输入 | 函数参数与frozen dataclass | record + 构造器参数 |
| 失败关闭 | guard clause返回稳定处置码 | sealed result / enum disposition |
| 负向验证 | unittest + fixture/纯函数 | JUnit + fake/parameterized test |
| 不等价 | 类型注解不会自动拒绝truthy与bool-as-int | 静态类型也不能证明外部平台已运行 |

## {unit}.5 动手实验

{normal_experiment}
{destructive_experiment}
'''


def header(day: int, info: dict) -> str:
    return f'''# W10_D{day:02d} 导师逐单元指导版（Java 工程背景 × 大白话 × 实测对账）

> **配套文档**：W10_D{day:02d}主题文档、C++/Java/Python三向迁移教程、双轨英语任务卡、W10终审报告、参考实现与测试、W09_D07导师版对照  
> **指导方式**：证据先行；风险倒推；逐行解释；简单→中等→困难；故障教学；Java迁移；SVG视觉摘要  
> **学员画像**：熟悉Java工程，正在把Agent–ROS 2 Fallback能力迁移到工业状态、回放、Edge、VLM与求职证据  
> **硬性规则**：不把M/S升级为R；不外推ROS、硬件、Siemens平台、真实VLM、发布或投递；任何危险路径与fresh红灯一票否决  
> **今日主题**：{info['theme']}——{info['focus']}

## 0. 本机实测情况说明（诚实声明，先看这里）

### 0.1 证据主体与环境

```text
主体：本轮多Agent团队对W10参考实现的环境对账，不是学习者成绩
环境：Ubuntu 24.04 WSL / Python 3.12.3
日期：2026-08-11（Asia/Shanghai）
完整参考路径：桌面16周教程正式参考工程
共享审查副本：w10_w16_inputs/W10_项目强化与Siemens定向/W10_参考代码_静态与Fallback已验证
```

该结果只证明参考实现能在记录环境中运行，不证明学员能够在关闭AI的条件下独立重建。

### 0.2 fresh命令与结果

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_static.py
python3 .w10_review/probe_w10_gaps.py <reference-path>
```

- 根代理在完整正式参考路径fresh运行：91/91，failure/error/skip=0，约0.03s，exit0，记M。
- static：python_files=22、manifest=24、W10五类聚合unsafe计数均0；Phase4迁移终审另冻结11条具体危险路径。两者均只记S，都不是部署安全认证；`siemens_edge_runtime_verified=False`、static_issues=0。
- 本代理对共享审查副本复跑时，兼容测试因副本根缺少`Phase4_跨周接口与安全不变量.md`出现1个FileNotFoundError；这是审查包依赖缺失，不能改写完整正式路径的91/91，也不能把共享副本写成全绿。
- 十类fresh负探针全部复现RED/M：Twin类型2、Replay语义2、Edge时间/类型2、VLM响应/配置2、Claims/Phase4证据类型2。
- W10五类聚合具名为：`agent_cmd_vel / agent_industrial_write / vlm_direct_control / replay_side_effect / twin_control`，均为0，仅记S。
- Phase4十一条具体路径具名为：`agent_llm_vlm_api_to_cmd_vel / agent_arbitrary_pose / agent_industrial_protocol_write / vlm_control_or_tool / replay_real_side_effect / twin_reverse_device_control / edge_control_or_resume_replay / unknown_stale_conflict_auto_continue / software_stop_as_physical_estop / mock_as_runtime_product_application / tutorial_auto_external_action`，均为0，仅记S。

| 模块 | fresh probe key | 本轮 raw | 判定 |
|---|---|---|---|
| contracts | `workstation_float_sequence_accepted` | `true` | RED/M |
| twin | `string_false_keeps_simulation_available` | `true` | RED/M |
| replay | `invalid_event_order_accepted` | `true` | RED/M |
| replay | `unsafe_inspection_label_projected` | `SAFE_TO_RESUME` | RED/M |
| edge | `edge_bool_sequence_accepted` | `true` | RED/M |
| edge | `future_telemetry_forwarded` | `["future"]` | RED/M |
| vlm | `vlm_missing_evidence_accepted` | `accepted_observation` | RED/M |
| vlm | `negative_threshold_accepts_low_confidence` | `accepted_observation` | RED/M |
| claims | `string_false_runtime_evidence_bypasses_claim_gate` | `true` | RED/M |
| gate | `truthy_strings_pass_external_gate` | `passed-R/external` | RED/M |
- ROS 2、Nav2、Isaac/Gazebo、真实摄像头/VLM、Docker断网、Siemens Industrial Edge/TIA/PLC、实时JD、公开发布和正式投递没有本轮本人raw，均为P。

### 0.3 本日证据聚焦

| 项目 | 结果 | 等级 | 结论 |
|---|---|---|---|
| 完整W10回归 | 91/91、f/e/s=0 | M | 冻结Fallback主线可运行 |
| W10 / Phase4 static | 22文件、24 fixtures、W10五类聚合0；Phase4十一条具体路径 | S | 只证明源码观察面，不是部署认证 |
| 本日子集 | {info['subset']} | M/S | 不能替代负向风险覆盖 |
| fresh负探针 | {info['reds']} | RED/M | Technical Gate保持blocked |
| Siemens与真实外部动作 | 无本人raw | P | External Gate=partial/P |
| 学习者英语、独立实现与时间盒 | 无raw | P/N | 不冒充完成 |

> 当前诚实结论：91项Fallback主线为M、static为S；十类fresh红灯使W10 Technical Gate保持blocked，External Gate保持partial/P。

---
'''


def quickcard(day: int, info: dict) -> str:
    if day == 7:
        final_error = "- 把历史命令当作今天已经重跑；D07只能核对既存raw，不能制造新证据。"
        command_heading = "历史证据命令（D07仅核对既存raw，今天不运行）"
    else:
        final_error = "- 只跑标准回归，不运行能暴露风险的破坏实验。"
        command_heading = "关键命令"
    return f'''# 速查卡：W10_D{day:02d} {info['theme']}

## 1. 最诚实证据状态

```text
完整W10：91/91 M，failure/error/skip=0
static：22 files；W10五类聚合0；Phase4十一条具体路径 S；不是部署认证
fresh negative probes：10类RED/M
Technical Gate：blocked
External Gate：partial/P
真实ROS/仿真/VLM/Siemens/TIA/PLC/投递：P
```

## 2. 今日风险—实现—证据

| 风险 | 实现映射 | 当前证据 |
|---|---|---|
| 类型或合同漂移 | exact type + allowlist + frozen DTO | M/S，仍有fresh RED |
| 失败后副作用 | guard先于更新，稳定处置码 | fixture M |
| 外部事实升级 | M/S/R/P分账，强声明同类证据 | 外部P |
| 安全旁路 | W10五类聚合unsafe计数为0；Phase4迁移终审11条具体路径 | static S，不是部署认证 |

## 3. 工程铁律

1. 输入类型、字段、顺序和身份都要在副作用前校验。
2. 91个绿灯只说明已有断言，不说明未写的负测也通过。
3. `SAFE_STOP`、`HUMAN_REVIEW`、`NO_OP`不能压成一个True/False。
4. Industrial Edge-aligned不等于使用过Siemens Industrial Edge。
5. 外部事实没有本人raw就保持P。

## 4. 常见错误

- 把Python truthy字符串当布尔证据；
- 把bool当int、把浮点sequence当整数；
- 把静态0路径当真实部署安全认证；
- 把fixture、模板、README或历史报告当本人外部事实；
{final_error}

## 5. {command_heading}

```bash
python3 -m unittest discover -s tests -v
python3 scripts/validate_static.py
python3 .w10_review/probe_w10_gaps.py <reference-path>
git diff --exit-code
```

## 6. 导师最后追问

1. 今天最危险的red是什么，失败后哪些状态必须不变？
2. 为什么M/S不能升级为R-SIM、产品经历或正式投递？
3. 哪个测试能证明处置码与副作用计数？
4. Java静态类型解决了什么，又没有解决什么？
5. 如果只能修一个P0，你会先写哪条失败测试？

## 7. 本机实测对账

完整正式参考路径91/91 M；共享审查副本因缺Phase4合同文件出现1个依赖错误；static22 S；本日red：{info['reds']}。

## 8. 尚未证明

学习者关闭AI独立实现与口述；真实ROS 2/Nav2/rosbag2；Isaac/Gazebo；真实摄像头/VLM；Docker真实断网；Siemens Industrial Edge、TIA Portal、PLC与生产OT；实时JD、公开发布、正式投递和私有回执。
'''


def main() -> None:
    for day, info in DAYS.items():
        parts = [header(day, info)]
        for unit, meta in enumerate(info["units"], 1):
            parts.append(unit_md(day, unit, meta, info))
            parts.append("\n---\n")
        parts.append(quickcard(day, info))
        text = "\n".join(parts).rstrip() + "\n"
        path = OUT / f"W10_D{day:02d}_agent_draft.md"
        path.write_text(text, encoding="utf-8", newline="\n")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        print(f"{path.name}\t{len(text.encode('utf-8'))}\t{digest}")


if __name__ == "__main__":
    main()








