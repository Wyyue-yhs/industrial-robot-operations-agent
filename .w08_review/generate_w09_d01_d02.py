from generate_w09_d03_d04 import Unit, write_document


D01_UNITS = (
    Unit(
        n=1,
        title="不可信自然语言入口与确定性结构化",
        metaphor="值班口令像访客登记，听见关键词不等于核准来意",
        actual="D01聚焦15/15动态通过；fresh反例输入 `Do not inspect station_A` 仍得到OK且dispatch_count=1。",
        proves="证明正向入口与普通错配样本可运行，也以M级动态证据证明当前子串匹配不理解否定。",
        not_proves="不证明真实LLM、LangGraph节点、语义否定识别、Prompt注入防护或API认证；这些均为P。",
        teaches="先把自由文本视作线索，再用确定性合同验证动作、站点与意图；否定句必须失败关闭。",
        progression="原始文本 → 归一化 → 动作/站点/意图合取 → Mission合同 → 零副作用拒绝。",
        summary="关键词命中只能触发校验，不能代表用户同意执行；当前否定句误放行是P0红灯。",
        visual_kind="flow",
        visual_title="自然语言进入执行链前的四道边界",
        visual_desc="文本先归一化并识别否定，再绑定站点与意图，失败时禁止派发",
        nodes=(("文本", "不可信输入", "否定句也在内"), ("语义门", "动作与否定", "当前有红灯"), ("合同门", "站点+意图", "字段合取"), ("副作用", "仅放行后", "否则为零")),
        risk="否定句只因含inspect而被当成授权请求",
        footer="Java：Parser DTO不能替代显式否定规则与授权门",
        code_label="根据 `_natural_language_matches` 源码等价展开；它准确暴露子串匹配缺口",
        code_lang="python",
        code=(
            ('normalized = " ".join(natural_language.lower().split())', "统一大小写和空白，让比较结果稳定且便于测试。", "删除归一化会让等价句因空白或大小写产生漂移。"),
            ('mentions_action = "inspect" in normalized', "源码只检查动作子串，因此也能精确解释fresh红灯。", "把子串命中写成授权结论会错误接受否定和复合语句。"),
            ('mentions_station = mission.workstation_id.lower() in normalized', "要求文本至少提到结构化Mission里的受控站点。", "删掉会允许文本说A却按Mission派到B站。"),
            ('intent_matches = mission.intent == "inspect_workstation"', "意图必须落在冻结枚举而不是模型自由文本中。", "删掉会让其他意图借inspection关键词进入执行链。"),
            ('return mentions_action and mentions_station and intent_matches', "三项合取形成当前最小门，并保留可观察布尔结果。", "当前仍缺否定识别；若改成任一成立会进一步扩大误派发。"),
        ),
        java_rows=(("文本归一化", "lower+split", "Locale.ROOT+tokenizer"), ("否定规则", "当前缺失", "显式NegationPolicy"), ("结构化对象", "MissionEnvelope", "record MissionEnvelope"), ("不等价", "关键词匹配", "不是用户授权")),
        experiments=("运行正常句与错站句，再运行否定句并记录OK/dispatch1红灯", "先新增否定句期望STRUCTURE_MISMATCH与dispatch0的测试，让当前实现稳定变红"),
    ),
    Unit(
        n=2,
        title="冻结Mission合同与UTC边界",
        metaphor="Mission像海关申报单，字段齐全也要查身份、目录和有效期",
        actual="ContractTests 10/10动态通过，覆盖11字段Mission、已知角色/站点和过期拒绝；源码审查确认frozen dataclass与UTC解析。",
        proves="证明参考实现的字段形状、角色白名单、站点目录和到期边界为M，源码不可变结构为S。",
        not_proves="不证明调用者身份真实、签名防篡改、跨服务Schema治理、数据库持久化或真实API反序列化；均为P。",
        teaches="冻结对象只解决进程内意外改写，可信身份、UTC来源与目录所有权仍需各自证据。",
        progression="11字段 → schema版本 → actor角色 → workstation目录 → created/expires UTC窗。",
        summary="字段冻结、来源可信和时间正确是三件事；只满足第一件不能把Mission升级为真实命令。",
        visual_kind="gate",
        visual_title="Mission合同的结构、身份、目录与时间合取",
        visual_desc="四类条件汇入VALIDATED，任一失败都停在派发之前",
        nodes=(("结构", "11字段", "frozen/S"), ("身份", "角色白名单", "认证仍P"), ("目录", "已知station", "Pose不外泄"), ("时间", "UTC有效窗", "边界拒绝")),
        risk="把frozen数据类误写成已认证且不可篡改的命令",
        footer="Java：record提供浅不可变，不提供认证、签名或持久化",
        code_label="参考实现 `validate_mission` 的核心判断摘录",
        code_lang="python",
        code=(
            ('if mission.schema_version != SCHEMA_VERSION: errors.append("unsupported schema_version")', "先固定版本，避免调用方与执行端对字段语义理解不同。", "宽松接受未来版本会把未知字段含义带进安全链。"),
            ('if mission.actor_role not in KNOWN_ACTOR_ROLES: errors.append("actor_role is not allowed")', "角色值只允许冻结集合，拒绝模型自造管理员角色。", "删除后任意字符串都可能进入后续Policy判断。"),
            ('if mission.workstation_id not in known_workstations: errors.append("workstation_id is not registered")', "站点必须来自受控目录，不允许文本直接携带Pose。", "删除会把未知站点推给Adapter猜测或默认。"),
            ('if parse_utc(mission.expires_at) <= now: errors.append("mission is expired")', "到期时刻使用小于等于，边界本身已经失效。", "改成严格小于会在等号时多开放一个执行窗口。"),
            ('return errors', "一次返回全部合同问题，便于审计并保证调用方显式处理。", "静默吞掉错误会让上层把无异常误读为VALIDATED。"),
        ),
        java_rows=(("不可变载体", "frozen dataclass", "record"), ("角色集合", "frozenset", "EnumSet"), ("时间", "aware datetime", "Instant"), ("不等价", "frozen", "不等于签名")),
        experiments=("构造合法、过期、未知角色和未知站点四个Mission并保存errors", "把到期比较改成小于，令expires_at等于now的测试先红，随后恢复"),
    ),
    Unit(
        n=3,
        title="Mission状态链与终态所有权",
        metaphor="状态机像铁路闭塞，下一站必须在信号表里而不是由乘客宣布",
        actual="成功链测试动态观察到RECEIVED→STRUCTURED→VALIDATED→AWAITING_APPROVAL→APPROVED→DISPATCHED→RUNNING→SUCCEEDED；终态来自受控结果映射。",
        proves="证明Fallback编排在单进程测试中的显式状态次序与成功终态为M。",
        not_proves="不证明真实LangGraph checkpoint、interrupt/resume、跨进程恢复、真实Action反馈或硬件已经完成；均为P。",
        teaches="终态只能由受控Adapter回执与Inspection合同共同决定，模型文本和Audit字符串都不能宣布成功。",
        progression="接收 → 结构化/验证 → 审批 → 派发/运行 → 检查 → 终态。",
        summary="状态是系统拥有的事实；Fallback列表跑通不等于真实LangGraph或ROS状态机已运行。",
        visual_kind="timeline",
        visual_title="端到端状态链的所有权与停止点",
        visual_desc="四阶段时间线显示审批、派发、检查和终态依赖受控证据",
        nodes=(("入口", "RECEIVED", "STRUCTURED"), ("门禁", "VALIDATED", "APPROVED"), ("执行", "DISPATCHED", "RUNNING"), ("结果", "RUNNING→Result", "SUCCEEDED/terminal")),
        risk="让模型输出或日志文字直接把Mission写成SUCCEEDED",
        footer="Java：Application Service拥有状态，LLM响应只是外部DTO",
        code_label="成功链测试中的状态轨迹断言；它是测试观察，不是生产LangGraph定义",
        code_lang="python",
        code=(
            ('states = [item.to_state for item in outcome.audit_events]', "从结构化审计事件提取实际到达状态，而非依赖控制台描述。", "只查最后一条会漏掉审批或派发被跳过的情况。"),
            ('expected = ["RECEIVED", "STRUCTURED", "VALIDATED", "AWAITING_APPROVAL"]', "前半链固定结构化和审批等待的必经顺序。", "顺序放松会允许未验证Mission直接进入审批后路径。"),
            ('assert states[:4] == expected', "用有序比较约束前缀，失败时能定位第一条漂移。", "改成集合比较会把换序和重复状态误判为正确。"),
            ('assert states[-1] == "SUCCEEDED"', "终态作为独立观察量核对，不由模型理由字段决定。", "删除会让中途停止的轨迹也可能通过前缀测试。"),
            ('assert outcome.result_code == "OK"', "同时绑定稳定结果码，避免终态与API语义互相矛盾。", "只看状态会掩盖错误结果码导致的调用方误判。"),
        ),
        java_rows=(("状态值", "Enum", "enum MissionState"), ("轨迹", "list", "immutable List"), ("终态映射", "AdapterStatus分支", "sealed result mapper"), ("不等价", "Fallback轨迹", "不是LangGraph运行")),
        experiments=("运行成功链，保存完整states、result_code和dispatch_count", "删掉APPROVED前置或交换两状态，使有序断言先红再恢复"),
    ),
    Unit(
        n=4,
        title="Approval范围、身份与未来签发红灯",
        metaphor="审批像一次性登机牌，不能空着姓名、提前生效或夹带别的航线",
        actual="常规Approval测试通过；fresh探针显示未来issued_at、空approver_id、额外scope `tool:write_plc` 都返回errors=[]并被接受。",
        proves="证明错Mission、缺必需scope、已消费和过期样本可拒绝，也以M级反例证明三类合同缺口真实存在。",
        not_proves="不证明真实审批身份、只允许精确scope、未来签发拒绝、撤销、单次原子消费、数据库事务或rollback；均为P。",
        teaches="Approval只能缩小既有能力；有效记录必须有可信审批人、当前已生效、精确绑定Mission与完整规范参数。",
        progression="外置身份 → 非空approver → 精确scope → UTC半开窗 → 原子消费 → Resume重验。",
        summary="当前required_scope子集判断会接受危险附加权限，且未来签发与空审批人未被挡住。",
        visual_kind="gate",
        visual_title="Approval四条件合取与三盏fresh红灯",
        visual_desc="身份、范围、时间和消费共同放行；当前前三类各有可复现缺口",
        nodes=(("身份", "approver非空", "当前红"), ("范围", "精确绑定", "额外scope红"), ("时间", "已签发未过期", "future红"), ("消费", "一次且原子", "当前P")),
        risk="future、空审批人或危险附加scope仍被接受",
        footer="Java：SecurityContext外置；scope用规范对象精确比较",
        code_label="参考实现 `validate_approval` 核心片段；子集判断正是额外scope红灯来源",
        code_lang="python",
        code=(
            ('required_scope = {f"intent:{mission.intent}", f"workstation:{mission.workstation_id}"}', "从已验证Mission构造当前最小必需范围，避免信任调用方描述。", "若从Approval自身反推就无法识别缺少的任务约束。"),
            ('if not required_scope.issubset(set(approval.scope)): errors.append("approval scope is insufficient")', "当前只拒绝缺项，常规缺scope测试因此能够通过。", "子集关系允许额外tool权限；fresh探针已证明这个缺口。"),
            ('issued = parse_utc(approval.issued_at)', "把签发时间解析为可比较UTC时刻，但还没有与now比较。", "只解析不校验会让未来令牌提前生效。"),
            ('expires = parse_utc(approval.expires_at)', "到期时间独立解析，为半开有效窗提供上界。", "漏解析会退化成不可靠字符串比较。"),
            ('if issued > expires: errors.append("approval time window is invalid")', "当前只判断窗口内部顺序，不判断now早于issued。", "把这一行称为已拒绝未来签发会与fresh errors=[]矛盾。"),
            ('if now >= expires: errors.append("approval is expired")', "等号到期即拒绝，避免边界多开放一次执行。", "即使本行正确，也不能补上空身份、精确scope和未来生效门。"),
        ),
        java_rows=(("身份来源", "当前字符串字段", "外置SecurityContext"), ("scope", "subset", "canonical exact value"), ("有效窗", "缺now>=issued", "issued<=now<expires"), ("消费", "进程内set", "事务条件更新")),
        experiments=("保存三次errors=[]原始输出，并对照错Mission/过期的绿样本", "为future、空approver和额外scope各写一个先红测试，要求dispatch_delta=0"),
    ),
    Unit(
        n=5,
        title="策略门、站点Catalog与高层Adapter",
        metaphor="机器人像受控电梯，Agent只能按楼层键，不能直接拉钢索",
        actual="策略拒绝与未知站点测试动态为M，Adapter公开面静态检查仅有 `navigate_to`，unsafe_control_paths=0为S。",
        proves="证明参考对象的高层接口形状、已测站点白名单和已测拒绝路径没有派发。",
        not_proves="不证明真实ROS Action、Nav2、TF、设备READY来源、部署无旁路或不存在反射/网络控制面；均为P。",
        teaches="Agent只提交station_id；Catalog拥有映射，Policy决定当前能否动作，Adapter只暴露一个高层端口。",
        progression="已验证Mission → Policy → known_workstations → high-level navigate_to → 受控结果。",
        summary="公开方法少是静态好迹象，但只有真实Action与设备回执才能把ROS/Nav2/HW从P升级。",
        visual_kind="flow",
        visual_title="站点请求到高层Adapter的受控路径",
        visual_desc="Agent、Policy、Catalog和Adapter依序收窄能力，Pose与低层控制不回流",
        nodes=(("Mission", "station_id", "无Pose"), ("Policy", "允许/拒绝", "失败零派发"), ("Catalog", "已知站点", "内部映射"), ("Adapter", "navigate_to", "真实ROS仍P")),
        risk="把static无危险方法直接写成部署中不存在旁路",
        footer="Java：Port接口收高层值对象；实现与部署仍需集成证据",
        code_label="编排器在派发前的站点与审批门摘录",
        code_lang="python",
        code=(
            ('if mission.workstation_id not in self._known_workstations:', "站点目录在Adapter调用前检查，未知值必须失败关闭。", "删除会迫使底层驱动猜测站点或接受模型自由坐标。"),
            ('    return self._terminal(MissionState.REJECTED, "POLICY_DENIED")', "未知站点映射稳定拒绝结果且不调用外部执行。", "若改成默认站点会把输入错误变成真实移动。"),
            ('if approval is None:', "需要审批的任务必须显式携带记录，不能用默认True。", "删除会让缺审批任务直接走到派发阶段。"),
            ('    return self._waiting("APPROVAL_REQUIRED")', "等待态不是失败也不是成功，并保持dispatch_count为零。", "误映射为OK会诱导上游认为任务已经执行。"),
            ('reply = self._adapter.navigate_to(mission.workstation_id, timeout_s=remaining)', "唯一高层调用只携带站点和剩余预算，不暴露cmd_vel。", "真实rclpy未运行；把Fake调用写成ROS完成属于证据越级。"),
        ),
        java_rows=(("高层端口", "navigate_to", "NavigationPort.navigateTo"), ("目录", "set/dict", "Catalog service"), ("拒绝", "terminal outcome", "sealed error"), ("不等价", "AST无危险名", "不等于部署无旁路")),
        experiments=("运行未知站点和缺审批样本，确认dispatch_count均为0", "给Adapter临时加入write_plc公开方法，让static检查变红后恢复"),
    ),
)
D01_UNITS += (
    Unit(
        n=6,
        title="InspectionResult候选语义与布尔置信度红灯",
        metaphor="视觉结果像巡检便签，可以提示异常，不能替人按下复产按钮",
        actual="常规Inspection合同测试通过；fresh反例 confidence=True 返回errors=[]。当前model_source为deterministic-fallback。",
        proves="证明已测mission/station错配与1.2越界会拒绝，也以M级反例证明Python bool被数值范围门接受。",
        not_proves="不证明真实VLM、图像正确性、NaN/Inf全面防护、来源认证、VLA动作安全或NORMAL可恢复生产；均为P。",
        teaches="InspectionResult永远只是候选观察；先拒绝bool与非有限数，再核对任务、站点、时间和来源。",
        progression="Fallback观察 → 身份绑定 → 数值类型/有限性 → label → HITL或终态。",
        summary="Python的True等于1这个语言细节会变成安全缺口；NORMAL也不拥有复产权。",
        visual_kind="layers",
        visual_title="视觉候选的四层信任隔离",
        visual_desc="Fallback观察依次经过身份、数值和候选语义门，控制权始终在层外",
        nodes=(("来源", "deterministic", "真实VLM P"), ("身份", "mission+station", "错配拒绝"), ("数值", "confidence", "bool红灯"), ("决策", "candidate_only", "无复产权")),
        risk="把True当作1.0置信度并据此自动恢复生产",
        footer="Java：Double类型仍需isFinite；DTO不拥有控制能力",
        code_label="参考实现 validate_inspection 的核心数值判断；它直接解释bool红灯",
        code_lang="python",
        code=(
            ('if result.mission_id != mission.mission_id: errors.append("inspection mission_id mismatch")', "候选必须绑定当前Mission，避免旧观察跨任务复用。", "删除会让其他任务的结果污染当前终态。"),
            ('if result.station_id != mission.workstation_id: errors.append("inspection station_id mismatch")', "站点身份必须与任务目标一致，不能只看标签正常。", "删除会把B站图像当成A站完成证据。"),
            ('if not 0.0 <= result.confidence <= 1.0:', "当前范围门能拒绝1.2，却因bool是int子类而接受True。", "把本行写成完整数值校验会掩盖fresh errors=[]。"),
            ('    errors.append("inspection confidence must be within [0, 1]")', "范围失败产生稳定错误，不对非法值做截断或猜测。", "自动截断会伪造模型从未给出的置信度。"),
            ('return errors', "统一把身份与数值问题交给调用方失败关闭。", "空列表只表示现有规则通过，不代表视觉事实真实。"),
        ),
        java_rows=(("候选", "InspectionResult", "record InspectionResult"), ("bool陷阱", "bool是int子类", "boolean与double分离"), ("有限数", "当前未显式", "Double.isFinite"), ("不等价", "label=normal", "不等于safe resume")),
        experiments=("运行confidence=1.2与True，分别保存errors列表形成绿/红对照", "新增bool、NaN和Inf拒绝测试；修复应先做类型与isfinite再做范围"),
    ),
)
D01_UNITS += (
    Unit(
        n=7,
        title="request_id指纹、重放与冲突",
        metaphor="快递单号像封条，同号同内容可查旧单，同号换内容必须报警",
        actual="同请求重放与同request_id异station冲突测试均通过；重放dispatch保持1，冲突结果IDEMPOTENCY_CONFLICT。",
        proves="证明单个MissionOrchestrator实例内，已测顺序重放和冲突路径为M。",
        not_proves="不证明线程安全、跨进程一致性、持久化、崩溃恢复、审批消费与外部副作用同事务或rollback；均为P。",
        teaches="幂等键必须绑定规范请求指纹；同键同指纹返回旧收据，同键异指纹拒绝且第二次副作用为零。",
        progression="先规范化 → 计算指纹 → 查键 → 同指纹重放/异指纹冲突 → 首次执行。",
        summary="当前内存字典只支持单实例顺序证据，不能冒充跨服务exactly-once。",
        visual_kind="gate",
        visual_title="request_id的重放、冲突与首次执行三分支",
        visual_desc="规范指纹与既有记录比较后分流，同键异内容在副作用前停止",
        nodes=(("键", "request_id", "非单独充分"), ("指纹", "Mission字段", "规范化"), ("比较", "same/conflict", "先于派发"), ("结果", "replay/execute", "单实例M")),
        risk="把单进程顺序字典宣称为跨实例exactly-once",
        footer="Java：ConcurrentHashMap也不提供外部副作用事务",
        code_label="参考实现幂等检查核心片段；当前无锁、无持久化边界必须保留",
        code_lang="python",
        code=(
            ('fingerprint = self._fingerprint(mission)', "把影响行为的Mission字段规范化为比较值，而不是只看request_id。", "漏字段会让同键异请求被误当成安全重放。"),
            ('previous = self._request_fingerprints.get(mission.request_id)', "在首次副作用前读取同键记录，支持顺序重放判断。", "派发后再查已经无法撤销重复机器人动作。"),
            ('if previous is not None and previous != fingerprint:', "同键异指纹单独识别为冲突，不能返回首个结果。", "删除会把攻击性键复用隐藏成普通缓存命中。"),
            ('    return self._conflict("IDEMPOTENCY_CONFLICT")', "冲突返回稳定码并保持第二次dispatch增量为零。", "若自动生成新键会绕过调用者需要修正的语义错误。"),
            ('self._request_fingerprints[mission.request_id] = fingerprint', "首次请求登记指纹，为后续同键比较提供依据。", "当前写入无锁且不持久化，崩溃和并发语义仍为P。"),
        ),
        java_rows=(("规范指纹", "tuple/hash", "canonical value object"), ("顺序缓存", "dict", "Map"), ("冲突码", "IDEMPOTENCY_CONFLICT", "HTTP 409/domain error"), ("不等价", "内存M", "不是exactly-once")),
        experiments=("连续运行同请求与同键异站点，保存replay标记和dispatch累计1", "用两个编排器实例复用同request_id，观察跨实例仍可能重复并登记P"),
    ),
    Unit(
        n=8,
        title="结构化Audit与关联ID",
        metaphor="审计像飞行记录仪，要记路径，也要承认它还不是防拆黑匣子",
        actual="全链测试确认audit_events非空且每条mission_id/request_id一致；demo输出audit_events=10。",
        proves="证明进程内AuditEvent的9字段形状和已测关联一致性为M，审计append实现可静态阅读为S。",
        not_proves="不证明持久化、并发顺序、时钟可信、敏感字段脱敏、篡改防护、集中日志或跨服务trace；均为P。",
        teaches="每次状态变化都写结构化事件并携带关联ID，但日志存在不等于日志可信、完整或不可篡改。",
        progression="状态变化 → 9字段事件 → mission/request关联 → 原因码 → 外部持久化待补。",
        summary="audit_events=10只描述这次Fallback轨迹；真实生产审计链仍需存储、访问控制和完整性证据。",
        visual_kind="layers",
        visual_title="Audit从事件字段到生产证据的四层距离",
        visual_desc="进程内事件先提供关联与原因，持久化和防篡改仍在目标层",
        nodes=(("事件", "9字段", "结构S"), ("关联", "mission/request", "测试M"), ("存储", "内存list", "重启丢失"), ("生产", "WORM/trace", "当前P")),
        risk="看到10条内存事件就宣称已有生产级审计",
        footer="Java：append到List不等于事务Outbox或WORM日志",
        code_label="参考实现 AuditTrail.append 的核心行为摘录",
        code_lang="python",
        code=(
            ('event = AuditEvent(mission_id=mission_id, request_id=request_id, to_state=to_state)', "事件显式绑定任务、请求与目标状态，便于端到端对账。", "缺关联ID会让并发任务的轨迹无法可靠拼接。"),
            ('self._events.append(event)', "当前把事件写入进程内列表，测试可以立即观察顺序。", "这不是持久化；进程退出后证据会全部消失。"),
            ('return event', "把刚写入的结构化对象交回编排器，避免再解析字符串日志。", "返回成功不证明下游存储已提交或日志未被篡改。"),
            ('def snapshot(self): return tuple(self._events)', "快照用tuple减少调用方误改列表的机会。", "浅不可变不能阻止内部事件缺失、竞态或时钟伪造。"),
            ('# production sink, integrity chain, and retention remain P', "注释明确证据上限，防止教学示例被误贴生产标签。", "删掉边界声明会诱导把内存轨迹当合规审计。"),
        ),
        java_rows=(("事件", "frozen dataclass", "record AuditEvent"), ("快照", "tuple", "List.copyOf"), ("持久化", "当前无", "transactional outbox"), ("不等价", "append成功", "不等于不可篡改")),
        experiments=("运行成功与冲突两条路径，核对所有事件关联ID和原因码", "清空进程或并发append，记录持久化与顺序缺口而不伪造绿灯"),
    ),
)
D01_UNITS += (
    Unit(
        n=9,
        title="一键Demo、Fallback边界与ROS证据分账",
        metaphor="舞台彩排能证明台词顺序，不能证明真实工厂已经通电",
        actual="fresh demo.py exit0：result_code=OK、terminal_state=SUCCEEDED、dispatch=1、audit=10、duplicate_is_replay=true；输出明确ROS2/Nav2/HW=P。",
        proves="证明确定性Fallback的一键演示可复现并保持同请求重放不重复派发，等级为M。",
        not_proves="不证明真实LangGraph、LLM、VLM、FastAPI请求链、ROS2 Action、Nav2、TF、仿真或硬件；这些仍为P。",
        teaches="Demo必须把可见成功、实现来源和未接通观察面一起输出，不能用一个SUCCEEDED覆盖三套真实运行时。",
        progression="命令+环境 → 结构化JSON → Fallback结果 → 重放计数 → 真实运行时P。",
        summary="Fallback的成功是有价值的M证据，但标签必须留在Fallback，ROS/Nav2/HW继续为P。",
        visual_kind="compare",
        visual_title="Demo输出的绿证据与待验证运行时",
        visual_desc="左侧记录本地Fallback结果，右侧把真实框架与机器人观察面保持P",
        nodes=(("Fallback", "OK/SUCCEEDED", "M"), ("重放", "dispatch=1", "M"), ("审计", "events=10", "内存M"), ("真实链", "ROS/Nav2/HW", "P")),
        risk="把Fallback终态写成真实ROS或硬件闭环完成",
        footer="Java：Fake port通过不等于真实SDK与设备集成通过",
        code_label="demo最终对账字段；每一行都携带自己的证据边界",
        code_lang="python",
        code=(
            ('summary["result_code"] = outcome.result_code', "保存稳定业务结果码，调用方无需解析自然语言。", "只打印说明文字会让自动验收无法可靠判断。"),
            ('summary["adapter_dispatch_count"] = adapter.dispatch_count', "把副作用次数作为幂等事实单独输出。", "缺少计数就无法证明重放没有再次派发。"),
            ('summary["duplicate_is_replay"] = replay.idempotent_replay', "显式标识第二次结果来自重放而不是新执行。", "只比较两个OK会掩盖重复副作用。"),
            ('summary["ros2_runtime"] = "P"', "真实ROS观察面没有raw时保持P，避免Fallback越级。", "改成R或M会与未运行Action链的事实冲突。"),
            ('print(json.dumps(summary, sort_keys=True))', "单行稳定JSON方便保存raw、哈希和CI解析。", "非结构化输出会让字段缺失和版本漂移难以发现。"),
        ),
        java_rows=(("Fake端口", "FakeRos2ActionAdapter", "fake NavigationPort"), ("摘要", "dict+JSON", "record+Jackson"), ("副作用计数", "dispatch_count", "AtomicInteger test spy"), ("不等价", "demo M", "不是real runtime")),
        experiments=("运行demo两次，保存完整单行JSON、命令、环境和exit0", "把ros2_runtime改成R，让证据审查失败后恢复P标签"),
    ),
    Unit(
        n=10,
        title="D01证据Gate、Career分账与英语复述",
        metaphor="发布门像总配电柜，任一安全红灯都不能被总分平均掉",
        actual="统一全量39/39、failure/error/skip=0、0.003s、exit0为M；static 8 files全零与compileall exit0为S。Career canonical缺口为动态3：倒序日期READY、SAMPLE直登、第6条；静态3：bool显式类型门、trusted attestation、private receipt。英语播放/字幕为P，口述/日志为N。",
        proves="证明已列命令覆盖的参考测试、静态规则和编译检查；证明主链六红、Career动态3与静态3必须独立否决。",
        not_proves="不证明真实API/LLM/VLM/LangGraph/ROS/Nav2/HW、Career真实投递合同或学习者英语输出；均保持P/N。",
        teaches="Gate按观察面合取：测试绿、静态绿、动态安全红、真实运行时P、英语N必须同时可见。",
        progression="raw命令 → R/M/S/P/N分级 → 红灯否决 → 尚未证明清单 → 最小下一步。",
        summary="39/39不能抵消主链六红，也不能让Career 9项绿覆盖canonical动态3与静态3。",
        visual_kind="gate",
        visual_title="D01交付Gate的四本独立账",
        visual_desc="动态回归、静态检查、红探针和真实运行时共同决定是否放行",
        nodes=(("回归", "39/39", "M"), ("静态", "8 files/0", "S"), ("红探针", "6+D3+S3", "否决"), ("真实/英语", "P/N", "不可升级")),
        risk="用39项绿或Career九项绿平均掉fresh合同红灯",
        footer="Java：quality gate必须支持hard blocker而不是平均分",
        code_label="导师Gate示例；这是目标审查函数，不冒充参考仓库现有实现",
        code_lang="python",
        code=(
            ('tests_ok = report.tests == 39 and report.failures == report.errors == report.skips == 0', "动态基线必须同时绑定数量与三类非通过结果。", "只看tests数字会把失败、错误或跳过藏在总数里。"),
            ('static_ok = report.python_files == 8 and report.static_issues == report.compile_exit == 0', "静态与编译读数单列为S，不与运行证据混级。", "把S升级M会声称未执行的路径已经运行。"),
            ('career_dynamic_ok = all((report.reversed_date_ready_rejected, report.sample_direct_register_rejected, report.sixth_application_rejected))', "Career动态3逐项命名：倒序日期READY、SAMPLE直登与第6条都必须已拒绝。", "用一个不透明汇总计数会隐藏究竟哪条仍可绕过。"),
            ('career_static_ok = all((report.bool_skill_match_type_guard, report.trusted_attestation_contract, report.private_receipt_contract))', "Career静态3逐项命名：bool类型门、可信人工证明与私密回执合同都必须存在。", "只跑动态测试会漏掉身份来源和外部事实合同缺失。"),
            ('safety_ok = report.main_red_probes == 0 and career_dynamic_ok and career_static_ok', "主链六红、Career动态3和静态3分别合取后才允许安全门为真。", "任一分账被省略都会让39项常规绿遮住真实缺口。"),
            ('runtime_ok = report.real_langgraph and report.real_ros_action and report.real_api', "真实观察面必须各有目标raw才能升级，不借工具存在推断。", "Fallback或ROS CLI可用不能替代业务Action回执。"),
            ('return tests_ok and static_ok and safety_ok and runtime_ok', "最终Gate是合取；当前因红灯和P明确不放行真实发布。", "改成任一成立或分数阈值会把安全缺口平均掉。"),
        ),
        java_rows=(("证据等级", "R/M/S/P/N", "enum EvidenceLevel"), ("硬否决", "all conditions", "quality gate rule"), ("Career分账", "dynamic3+static3", "named checks"), ("不等价", "39 green", "不等于release ready")),
        experiments=("把39/39、主链六红、Career动态3/静态3和真实运行P输入Gate，确认返回False", "分别删除career_dynamic_ok或career_static_ok合取，让Gate完整性测试抓住后恢复"),
    ),
)

D01_HEADER = """# W09-D01 导师逐单元指导版：端到端主流程稳定化

> **配套文档**：W09-D01主题、三向迁移、英语卡、终审、参考实现/测试、W08-D07对照
> **指导方式**：每单元按N.0～N.5证据驱动拆解，先边界再代码再实验
> **学员画像**：Java背景，正在迁移到Python/C++与工业机器人Agent工程
> **硬性规则**：十单元、逐行四列表、三案例、Java表、双实验、十张680×300 SVG
> **今日主题**：稳定端到端主流程，同时保留Fallback、红灯与真实运行P边界

> 对照材料：写作宪法1.1、D01主题、三向迁移、英语任务卡、W09终审、完整参考实现/测试与W08-D07正式导师版。
>
> 分级：R=目标真实运行时；M=本机动态Mock/Fallback；S=静态/编译；P=待验证；N=未执行。等级不互相替代。

## Fresh证据总览（2026-08-11）

| 观察面 | fresh结果 | 等级 | 边界 |
|---|---|---|---|
| 全量回归 | 39/39，0.003s，failure/error/skip=0，exit0 | M | 参考Fallback与Career常规样本 |
| D01聚焦 | ContractTests+主流程5项，15/15，0.001s，exit0 | M | 单进程确定性实现 |
| 静态检查 | 8 files，passed=true，所有failure/unsafe=0 | S | AST与冻结接口规则 |
| compileall | exit0 | S | 只证明Python可编译 |
| demo | OK/SUCCEEDED，dispatch1，audit10，replay=true | M | ROS/Nav2/HW明确P |
| 六个主链反例 | future/空审批人/extra scope/bool confidence被接受；否定句OK dispatch1；90s边界OK dispatch2 | RED/M | 39项未覆盖 |
| Career动态3 | 倒序日期READY、SAMPLE直登、第6条仍接受 | RED/M | 9项CareerTests不能覆盖 |
| Career静态3 | bool显式类型门、trusted attestation、private receipt缺失 | GAP/S | 源码合同审查 |
| 英语任务 | 卡片生成；本地播放/字幕P，口述与日志N | P/N | 不证明学习者输出 |

**命令口径：** python3 unittest全量与聚焦、validate_static.py、compileall和demo.py。真实LangGraph、LLM、VLM、API、ROS Action、Nav2、TF、仿真和硬件没有目标业务raw，全部保持P。"""

D01_QUICK = """# 速查卡：W09-D01端到端稳定化

## 1. 一句话主线

自由文本只产待校验结构；Mission、Approval、Policy、Adapter、Inspection和Audit依序收窄能力，终态只信受控回执。

## 2. 证据等级

| 等级 | 本日事实 |
|---|---|
| R | 无目标真实运行时证据 |
| M | 全量39/39、D01聚焦15/15、demo与红探针 |
| S | static 8 files/0、compileall exit0、源码边界 |
| P | API/LLM/VLM/LangGraph/ROS/Nav2/TF/HW与英语播放 |
| N | 学习者口述、日志与独立Git操作 |

## 3. 冻结状态链

RECEIVED → STRUCTURED → VALIDATED → AWAITING_APPROVAL → APPROVED → DISPATCHED → RUNNING → SUCCEEDED/terminal

## 4. 六个主链红灯

1. 未来签发Approval被接受。
2. 空approver_id被接受。
3. 含tool:write_plc的额外scope被接受。
4. confidence=True被接受。
5. 否定句仍OK且dispatch1。
6. 90秒等号边界再次以timeout=0派发并最终OK，dispatch2。

## 5. 五条工程铁律

1. 关键词不等于同意。
2. Approval只能缩小能力。
3. 同键异指纹必须冲突且副作用增量为零。
4. Inspection永远是候选，不拥有复产权。
5. Fallback、静态和真实运行时分别记账。

## 6. Java迁移提醒

record只提供浅不可变；Instant不自动证明时钟可信；ConcurrentHashMap不提供跨服务事务；Fake Port通过不等于真实ROS SDK通过。

## 7. 导师追问

1. 为什么否定句会被当前实现放行？
2. required_scope子集比较为什么危险？
3. True为何能穿过confidence范围门？
4. dispatch_count为何是幂等证据的一部分？
5. audit10为何仍不是生产审计？
6. 39/39为什么不能让真实ROS升级？

## 8. 尚未证明与下一步

尚未证明真实API/LLM/VLM/LangGraph/ROS/Nav2/TF/HW、跨进程原子性、可信审批身份、精确scope、有限数和英语输出。下一步先把六个fresh反例固化为回归测试；在它们转绿前，真实发布Gate保持False。"""
D02_UNITS = (
    Unit(
        n=1,
        title="错误分类与仅瞬态可重试",
        metaphor="故障分流像急诊分诊，只有明确可恢复的一类进入短队列",
        actual="D02核心8/8动态通过；瞬态后成功为2次派发，永久失败、超时、取消和未知状态均不走普通重试。",
        proves="证明参考Fallback对已列AdapterStatus分支的确定性分类为M。",
        not_proves="不证明真实ROS错误码映射、厂商状态全集、网络分区、服务端去重或物理故障恢复；均为P。",
        teaches="先分类再决定重试；只有显式TRANSIENT_FAILURE消耗下一次attempt，其他结果进入稳定终态或人工处置。",
        progression="Adapter回执 → 封闭状态 → transient/permanent/timeout/cancel/unknown → 对应终态。",
        summary="重试不是默认异常处理；未知、永久、超时和取消都不能借重试制造第二个Goal。",
        visual_kind="flow",
        visual_title="Adapter结果分类到终态的受控分流",
        visual_desc="封闭状态先分类，只有瞬态分支进入有限重试预算",
        nodes=(("Reply", "受控状态", "非自由文本"), ("分类", "transient only", "其余不重试"), ("预算", "attempt/time", "双上限"), ("终态", "稳定result", "未知冻结")),
        risk="把所有失败和未知状态统一自动重试",
        footer="Java：sealed result配合显式switch，不设default成功",
        code_label="参考实现 AdapterStatus 的封闭结果集合",
        code_lang="python",
        code=(
            ('class AdapterStatus(str, Enum):', "用封闭枚举限制驱动回执语义，调用方不能依赖任意字符串。", "直接传厂商文本会让新增状态悄悄落入错误分支。"),
            ('    SUCCEEDED = "SUCCEEDED"', "成功是唯一进入检查阶段的执行结果。", "把部分完成映射成功会提前推进终态。"),
            ('    TRANSIENT_FAILURE = "TRANSIENT_FAILURE"', "只有这一类明确声明可在预算内再试。", "与FAILED混合会让永久故障重复派发。"),
            ('    FAILED = "FAILED"', "永久失败立即终止普通重试并保留原因码。", "自动重试会扩大机器人副作用和故障时间。"),
            ('    TIMED_OUT = "TIMED_OUT"', "Adapter明确超时是独立终态，不等于瞬态失败。", "混成重试会在旧Goal状态未知时创建新Goal。"),
            ('    CANCELED = "CANCELED"', "取消只有在回执明确时映射任务取消。", "把请求取消当确认会错误宣布机器人已停止。"),
            ('    UNKNOWN = "UNKNOWN"', "未知状态显式存在，迫使调用方失败关闭。", "默认成功或重试都会掩盖厂商协议漂移。"),
        ),
        java_rows=(("封闭结果", "Enum", "sealed interface/enum"), ("可重试", "TRANSIENT_FAILURE", "RetryableFailure"), ("超时", "TIMED_OUT", "TimeoutResult"), ("不等价", "UNKNOWN", "不等于FAILED可重试")),
        experiments=("分别注入六种AdapterStatus，保存attempts、dispatch和终态矩阵", "把UNKNOWN并入TRANSIENT_FAILURE，令未知状态不重派发测试先红"),
    ),
    Unit(
        n=2,
        title="RetryPolicy参数、有限性与布尔陷阱",
        metaphor="重试预算像消防氧气瓶，次数和时间都必须有硬刻度",
        actual="策略测试动态拒绝max_attempts 0/4与timeout 0/121；源码限制attempts 1..3、总时限0..120。",
        proves="证明已列普通整数与浮点边界为M，源码条件结构为S。",
        not_proves="不证明bool被显式拒绝、NaN/Inf全覆盖、配置来源可信、运行时热更新原子或跨服务统一预算；均为P。",
        teaches="次数与总时限都要先做精确类型和有限数检查，再做闭区间；默认值也必须进入同一校验。",
        progression="原始配置 → 排除bool → 数字类型 → isfinite → 次数/秒数范围 → frozen policy。",
        summary="范围判断不等于完整类型合同；Python bool与NaN必须单独进入负测试。",
        visual_kind="gate",
        visual_title="RetryPolicy的类型、有限性与范围合取",
        visual_desc="配置必须依序经过布尔排除、数值类型、有限性和硬上限",
        nodes=(("类型", "int/float", "先拒bool"), ("有限性", "NaN/Inf", "目标门"), ("次数", "1..3", "当前M"), ("时间", "0..120s", "当前M")),
        risk="只做范围比较就宣称bool与非有限数已安全",
        footer="Java：int不能接boolean，但double仍需Double.isFinite",
        code_label="参考实现 RetryPolicy.__post_init__ 的现有范围门",
        code_lang="python",
        code=(
            ('if not 1 <= self.max_attempts <= 3:', "当前对普通整数建立硬上限，阻止无界重试。", "Python True可按1参与比较；类型合同仍有缺口。"),
            ('    raise ValueError("max_attempts must be within [1, 3]")', "非法次数在编排前失败，避免运行到一半才发现配置。", "静默截断会隐藏配置错误并改变操作者预期。"),
            ('if not 0.0 < self.total_timeout_s <= 120.0:', "总时限建立正数和120秒上限，约束所有attempt之和。", "只有次数上限仍可能让单次调用无限等待。"),
            ('    raise ValueError("total_timeout_s must be within (0, 120]")', "时间非法产生稳定错误，不自动使用危险默认值。", "当前仍需显式bool/isfinite测试，不能从本行外推。"),
            ('# target: reject bool and non-finite before range checks', "目标注释把未实现合同与现有范围M清晰分账。", "删除边界说明会诱导将静态推断写成动态已绿。"),
        ),
        java_rows=(("次数", "int-like", "int"), ("时间", "float", "double+isFinite"), ("不可变", "frozen dataclass", "record"), ("不等价", "range pass", "不等于类型安全")),
        experiments=("重跑四个现有越界子用例并保存ValueError", "新增True、NaN、Inf策略测试；当前未获动态证据前保持P"),
    ),
    Unit(
        n=3,
        title="attempt、retry与副作用计数",
        metaphor="尝试次数像发车记录，第一次也算一趟，重试只是后续班次",
        actual="瞬态后成功测试输出attempts=2、dispatch_count=2；连续瞬态耗尽输出dispatch_count=3。",
        proves="证明默认max_attempts=3时，attempts含首次调用，retries等于attempts减一，等级M。",
        not_proves="不证明真实Action Server对重复Goal去重、每次调用无部分副作用、退避抖动或跨服务attempt计数；均为P。",
        teaches="文档、指标和测试必须区分attempt与retry，并用dispatch_count核对每一次外部副作用。",
        progression="attempt=1 → 派发 → 瞬态 → attempt+1 → 成功或耗尽。",
        summary="max_attempts=3表示最多三次派发而不是三次重试；计数措辞错一位会误放宽风险。",
        visual_kind="timeline",
        visual_title="首次尝试与两次重试的时间线",
        visual_desc="三次派发分别编号，瞬态结果才允许进入下一次尝试",
        nodes=(("Attempt 1", "首次派发", "不是retry"), ("Attempt 2", "retry 1", "仅瞬态"), ("Attempt 3", "retry 2", "硬上限"), ("Stop", "success/exhaust", "不再派发")),
        risk="把max_attempts=3解释成首次加三次重试",
        footer="Java：attempt计数从1开始；Retry.maxAttempts语义要写清",
        code_label="编排器有限循环的等价展开，保留attempt与dispatch一一对应",
        code_lang="python",
        code=(
            ('for attempt in range(1, self._retry_policy.max_attempts + 1):', "从1编号且包含上界，使attempt直接对应第几次外部调用。", "从0开始会让日志与操作者口径错一位。"),
            ('    reply = self._adapter.navigate_to(mission.workstation_id, timeout_s=remaining)', "每次循环恰好一次高层副作用，便于计数对账。", "在循环内多处调用会让attempts无法代表派发次数。"),
            ('    if reply.status is AdapterStatus.SUCCEEDED: return self._success(attempt)', "成功立即终止，不再消耗下一次预算。", "漏return会在成功后再次派发同一任务。"),
            ('    if reply.status is not AdapterStatus.TRANSIENT_FAILURE: return self._terminal(reply)', "非瞬态全部离开重试循环，避免扩大未知副作用。", "删除会让永久失败、取消或未知状态重派发。"),
            ('return self._terminal_code("RETRY_EXHAUSTED", attempts=self._retry_policy.max_attempts)', "全部瞬态且次数用尽后给出稳定耗尽结果。", "继续循环或递归会越过冻结上限。"),
        ),
        java_rows=(("attempt", "循环次数", "attemptNumber"), ("retry", "attempt-1", "retryCount"), ("派发计数", "dispatch_count", "spy invocation count"), ("不等价", "3 attempts", "不是3 retries")),
        experiments=("运行瞬态后成功与耗尽样本，画出attempt/retry/dispatch三列", "故意把循环上界加1，让耗尽计数断言变红后恢复"),
    ),
    Unit(
        n=4,
        title="总时限、剩余预算与90秒等号红灯",
        metaphor="截止线像站台闸门，到点就是关闭，不能拿零秒票再发一班车",
        actual="常规91秒瞬态样本以TOTAL_TIMEOUT和dispatch1结束；fresh恰好90秒瞬态后再次以timeout=0派发并最终OK，dispatch2。",
        proves="证明大于预算的路径为M，也以M级反例证明等号边界和零剩余预算仍会重派发。",
        not_proves="不证明单调时钟、真实墙钟延迟、调用前后deadline双检、Adapter遵守timeout=0或旧Goal已终止；均为P。",
        teaches="总预算是deadline而非耗时建议；在每次外部调用前检查remaining严格大于0，回执后用大于等于判定到期。",
        progression="记录deadline → 调用前算remaining → remaining<=0停止 → 回执计费 → elapsed>=budget停止。",
        summary="当前使用elapsed大于budget而非大于等于，导致90秒等号边界产生第二次派发，这是P0红灯。",
        visual_kind="timeline",
        visual_title="90秒deadline等号处的错误第二派发",
        visual_desc="第一次瞬态恰好耗尽预算，当前仍计算零秒并进入第二次Adapter调用",
        nodes=(("t=0", "attempt1", "timeout90"), ("t=90", "transient", "预算耗尽"), ("当前红灯", "attempt2", "timeout0"), ("目标", "TIMED_OUT", "dispatch1")),
        risk="预算恰好归零仍以timeout=0再次调用Adapter",
        footer="Java：Deadline检查用remaining.isZero或isNegative",
        code_label="参考实现总时限核心判断；不等号直接解释fresh dispatch2",
        code_lang="python",
        code=(
            ('remaining = self._retry_policy.total_timeout_s - elapsed_total', "每次派发前把全局预算折算成当前剩余秒数。", "若每次都传完整90秒，总耗时会随attempts成倍增长。"),
            ('reply = self._adapter.navigate_to(mission.workstation_id, timeout_s=remaining)', "Adapter收到剩余预算而不是重置后的新预算。", "当前remaining=0仍会调用；真实Adapter行为不可假设。"),
            ('elapsed_total += max(0.0, reply.elapsed_s)', "累计每次回执耗时并防止普通负数倒退预算。", "这仍未证明bool、NaN、Inf或真实墙钟被安全处理。"),
            ('if elapsed_total > self._retry_policy.total_timeout_s:', "当前只在严格大于时停止，等号因此漏过deadline。", "fresh 90秒反例已证明应使用大于等于并在调用前复检。"),
            ('    return self._terminal_code("TOTAL_TIMEOUT", attempts=attempt)', "超时终态应在下一次派发之前生成并保留实际attempt。", "晚到第二次调用后再判定已经产生不可撤销副作用。"),
        ),
        java_rows=(("deadline", "elapsed budget", "Instant deadline"), ("剩余", "float seconds", "Duration remaining"), ("等号", "当前大于", "目标大于等于"), ("不等价", "timeout=0参数", "不等于不调用")),
        experiments=("并列运行91秒与90秒两样本，保存dispatch1/dispatch2对照raw", "新增90秒期望TOTAL_TIMEOUT、dispatch1、第二次delta0的先红测试"),
    ),
)
D02_UNITS += (
    Unit(
        n=5,
        title="取消确认、超时与物理E-stop边界",
        metaphor="取消请求像按服务铃，收到请求不等于列车已经停稳",
        actual="核心测试向Fake Adapter直接注入CANCELED并观察MissionState.CANCELED、dispatch1；TIMED_OUT样本独立映射超时。",
        proves="证明编排器对已确认的Fake结果标签进行确定性终态映射，等级M。",
        not_proves="不证明发送cancel request、Action Server接受、最终cancel result、反馈停止、机器人静止或物理E-stop；全部为P。",
        teaches="必须区分取消请求、请求被接受、最终CANCELED和物理安全停机；只有最终回执能改变任务终态。",
        progression="request cancel → accepted/rejected → 等最终Result → CANCELED或原终态 → 物理安全另证。",
        summary="当前测试从结果端注入CANCELED，不是一次真实取消握手，更不证明物理E-stop。",
        visual_kind="timeline",
        visual_title="取消请求到物理停机之间的四个不同事实",
        visual_desc="软件请求、服务端确认、任务终态和物理安全依序分开取证",
        nodes=(("请求", "cancel sent", "当前P"), ("接受", "server ack", "当前P"), ("终态", "CANCELED", "Fake映射M"), ("物理", "E-stop/still", "独立P")),
        risk="把注入CANCELED标签写成真实机器人已安全停止",
        footer="Java：Future.cancel不等于远端任务取消或设备E-stop",
        code_label="参考实现对Adapter结果的取消分支；只说明映射，不说明握手",
        code_lang="python",
        code=(
            ('if reply.status is AdapterStatus.CANCELED:', "只有Adapter最终明确返回CANCELED才进入取消终态。", "用本地cancel_requested布尔会在远端仍运行时误报停止。"),
            ('    self._emit(MissionState.CANCELED, reason_code=reply.result_code)', "结构化事件保存最终状态与驱动原因码，方便对账。", "缺原因码会混淆用户取消、服务拒绝和通信丢失。"),
            ('    return self._outcome(MissionState.CANCELED, reply.result_code, attempts=attempt)', "返回值绑定状态、结果码和实际尝试次数，避免文字猜测。", "这行仍只消费Fake回执，不能外推真实Action cancel。"),
            ('if reply.status is AdapterStatus.TIMED_OUT:', "超时与取消使用独立分支，不把deadline到达伪装成取消成功。", "混用会让运维人员误以为远端Goal已被确认停止。"),
            ('    return self._outcome(MissionState.TIMED_OUT, reply.result_code, attempts=attempt)', "TIMED_OUT保留不确定物理状态并阻止普通重试。", "改成CANCELED会丢失必须继续查询同一Goal的信号。"),
        ),
        java_rows=(("取消请求", "当前无真实调用", "cancelGoalAsync"), ("最终取消", "AdapterStatus.CANCELED", "result status"), ("超时", "TIMED_OUT", "TimeoutException mapping"), ("不等价", "software cancel", "不等于E-stop")),
        experiments=("注入CANCELED与TIMED_OUT，核对两个不同终态和原因码", "写一个测试要求cancel request/ack/final三段raw；当前真实链缺失时保持P"),
    ),
    Unit(
        n=6,
        title="UNKNOWN冻结编排、同Goal对账与HITL",
        metaphor="无线电失联时先守住原航班号，不能再派一架飞机去猜",
        actual="核心UNKNOWN测试得到FAILED/UNKNOWN_ADAPTER_STATUS；没有第二次派发断言，也没有真实Goal句柄或查询接口。",
        proves="证明Fallback把已注入UNKNOWN映射为稳定失败结果，等级M。",
        not_proves="不证明cancel已发生、物理E-stop、同一Goal状态查询、人工接管、跨重启对账或不会从其他入口重派发；均为P。",
        teaches="UNKNOWN时冻结编排，保留同一Goal身份并查询/对账；无法确认时进入HITL，绝不自动创建第二个Goal。",
        progression="未知回执 → freeze → 保存Goal ID → query same Goal → 确认终态或HITL。",
        summary="UNKNOWN的目标合同是冻结与同Goal对账；当前仅做Fallback失败映射，不能声称已取消或安全停机。",
        visual_kind="flow",
        visual_title="UNKNOWN后的冻结、对账与人工接管",
        visual_desc="未知结果先冻结新派发，再围绕同一Goal查询，仍未知则交给人工",
        nodes=(("UNKNOWN", "状态不明", "不默认失败完成"), ("Freeze", "禁止新Goal", "目标合同"), ("Reconcile", "same Goal", "当前P"), ("HITL", "人工处置", "物理另证")),
        risk="UNKNOWN时自动重派或宣称cancel和E-stop已完成",
        footer="Java：保留goalHandle；unknown分支不调用submitNewGoal",
        code_label="参考实现UNKNOWN分支；映射为失败但尚无同Goal查询能力",
        code_lang="python",
        code=(
            ('if reply.status is AdapterStatus.UNKNOWN:', "未知状态被显式识别，不落入成功或可重试分支。", "默认重试会在旧Goal仍活动时产生重复任务。"),
            ('    self._emit(MissionState.FAILED, reason_code="UNKNOWN_ADAPTER_STATUS")', "当前记录稳定失败原因，至少阻止正常成功链继续。", "FAILED只是编排结论，不证明机器人动作已经停止。"),
            ('    return self._outcome(MissionState.FAILED, "UNKNOWN_ADAPTER_STATUS", attempts=attempt)', "立即返回避免本循环再次派发，并暴露实际attempt。", "测试尚未断言跨入口零重派，也没有Goal句柄可对账。"),
            ('# target: persist goal_id and query the same goal', "目标合同要求围绕同一Goal取证，而不是生成新请求。", "缺goal_id会让恢复逻辑无法区分旧任务与新任务。"),
            ('# target: route unresolved status to HITL without claiming cancel or E-stop', "长期未知进入人工处置，同时诚实保留物理状态未知。", "把HITL写成已停止会制造危险的安全假设。"),
        ),
        java_rows=(("冻结", "立即return", "state guard"), ("Goal身份", "当前无", "persisted goalHandle"), ("对账", "当前无", "query same goal"), ("不等价", "FAILED mapping", "不等于cancel/E-stop")),
        experiments=("运行UNKNOWN样本并额外核对当前单次dispatch，记录Goal查询字段缺失", "构造目标测试：UNKNOWN后任何新派发失败，同Goal查询失败则进入HITL"),
    ),
    Unit(
        n=7,
        title="幂等收据、Approval消费与原子边界",
        metaphor="收据像仓库出库联，查重、扣券和搬货必须在同一可靠账本里",
        actual="同request重放与冲突测试为M；Approval消费仅用进程内set，fingerprint与outcome也只在当前对象内保存。",
        proves="证明单实例顺序调用中，同请求返回replay、同键异Mission拒绝且dispatch累计1。",
        not_proves="不证明跨线程/进程原子性、数据库唯一约束、Approval消费与副作用同事务、崩溃rollback或exactly-once；均为P。",
        teaches="目标合同是预授权后原子消费并提交收据；当前只是单进程顺序容器，外部机器人动作无法由内存rollback撤销。",
        progression="校验指纹 → 预授权 → 条件消费Approval → 派发 → 提交Outcome收据；故障需可对账。",
        summary="“先预授权再原子消费与提交”是目标P，不是当前事实；当前没有跨invoke与副作用数据库事务。",
        visual_kind="gate",
        visual_title="幂等、审批消费与外部副作用的原子缺口",
        visual_desc="目标事务同时绑定指纹、一次审批、派发意图和结果收据，当前仅内存顺序",
        nodes=(("指纹", "request绑定", "单实例M"), ("审批", "in-memory set", "顺序M"), ("副作用", "Adapter call", "不可rollback"), ("收据", "outcome cache", "持久化P")),
        risk="把内存set和dict写成跨调用原子事务或exactly-once",
        footer="Java：synchronized不能回滚远端动作；需DB约束与outbox",
        code_label="参考实现Approval消费与结果缓存的关键顺序；只证明当前容器行为",
        code_lang="python",
        code=(
            ('if approval.approval_id in self._consumed_approval_ids:', "当前先查进程内集合，顺序重放可识别已消费Approval。", "无锁时并发请求可能同时通过检查。"),
            ('    return self._terminal_code("APPROVAL_ALREADY_CONSUMED")', "重复审批在派发前停止，并给出稳定原因码。", "这不证明跨进程或重启后仍能识别消费。"),
            ('self._consumed_approval_ids.add(approval.approval_id)', "当前在内存标记消费，没有数据库条件更新或撤销记录。", "若随后派发失败，内存状态与外部副作用没有事务rollback。"),
            ('outcome = self._dispatch_and_inspect(mission)', "真实副作用发生在消费之后，但不属于同一可提交事务。", "进程崩溃会留下消费成功、结果收据缺失的不确定窗口。"),
            ('self._outcomes[mission.request_id] = outcome', "当前最后缓存结果以支持同实例重放。", "把这行称为原子提交会掩盖跨invoke、DB与远端动作缺口。"),
        ),
        java_rows=(("消费集合", "set", "数据库unique/CAS"), ("结果缓存", "dict", "receipt table"), ("副作用", "Adapter调用", "outbox+saga"), ("不等价", "顺序M", "不是exactly-once")),
        experiments=("顺序重放Approval和request_id，保存dispatch累计1与结果码", "在消费后、收据前注入崩溃，登记不确定窗口并保持原子合同P"),
    ),
)
D02_UNITS += (
    Unit(
        n=8,
        title="Audit关联、原因码与可观测性边界",
        metaphor="可观测性像机场塔台，能关联每次起降，也要知道雷达目前只在模拟屏",
        actual="核心审计测试确认所有事件mission_id/request_id一致；demo为10条事件。参考实现没有生产metrics、health/readiness端点或持久化sink。",
        proves="证明已测Fallback事件关联与顺序快照为M，AuditEvent形状为S。",
        not_proves="不证明生产日志摄取、trace传播、指标基数、告警、SLO、readiness、敏感数据治理或防篡改；均为P。",
        teaches="日志回答发生了什么，指标回答频率与趋势，健康端点回答能否接流量；三者不能相互冒充。",
        progression="结构化event → correlation → reason_code → counters/histogram目标 → health/readiness目标。",
        summary="十条内存审计不是完整可观测性；metrics与health在参考实现中不存在，必须保持P。",
        visual_kind="compare",
        visual_title="Audit、Metrics、Health与Trace四个观察面",
        visual_desc="现有内存事件与三个生产目标并列分账，避免用日志替代健康和指标",
        nodes=(("Audit", "10 events", "内存M"), ("Metrics", "attempt/latency", "当前P"), ("Health", "ready/live", "当前P"), ("Trace", "跨服务", "当前P")),
        risk="用audit_events数量宣称metrics、health和trace已完成",
        footer="Java：日志Appender不等于Micrometer、Actuator与OpenTelemetry",
        code_label="核心回归对关联ID的明确断言；只覆盖事件关联观察面",
        code_lang="python",
        code=(
            ('events = outcome.audit_events', "从Outcome取得本次编排的结构化快照，不扫描混杂控制台。", "如果使用全局文本搜索会把并发任务日志拼错。"),
            ('assert events', "至少一条事件是后续关联检查的前提。", "空列表上的all会真值通过，形成假绿。"),
            ('assert all(item.mission_id == mission.mission_id for item in events)', "每条事件必须绑定同一Mission，保证任务级追踪。", "漏一条关联会让状态轨迹无法可靠重建。"),
            ('assert all(item.request_id == mission.request_id for item in events)', "request_id把重放、冲突与原请求串在一起。", "只查mission_id会混淆同任务下不同调用。"),
            ('# metrics, readiness, persistence, and trace propagation remain P', "目标观察面显式保持P，不从事件列表数量推断。", "删掉边界会诱导把单进程测试升级成生产可观测性。"),
        ),
        java_rows=(("Audit", "AuditEvent list", "structured logger"), ("Metrics", "当前无", "Micrometer"), ("Health", "当前无", "Actuator probes"), ("Trace", "当前无", "OpenTelemetry")),
        experiments=("运行成功、耗尽和冲突路径，按request_id聚合reason_code", "要求metrics/readiness端点raw；当前不存在时让验收保持红/P"),
    ),
    Unit(
        n=9,
        title="核心8项回归、全量39项与静态Gate",
        metaphor="回归套件像安全网，网眼清单比只报一张总分更重要",
        actual="fresh核心8/8用时0.001s、全量39/39统一账本0.003s、failure/error/skip=0；static 8 files全零，compileall exit0。",
        proves="证明八条冻结可靠性用例和全量常规样本在本次参考环境通过；动态为M、静态/编译为S。",
        not_proves="不证明六个fresh主链反例已修复、真实框架已运行、未列异常全覆盖，或Career动态3/静态3已关闭；均不能放行。",
        teaches="核心回归要逐名冻结，测试总数、失败/错误/跳过、命令、环境和红探针必须一起进入Gate。",
        progression="核心8 → 全量39 → static/compile → fresh red probes → 真实运行观察面。",
        summary="39项全绿与6个可复现主链红灯可以同时为真；Gate必须让红灯拥有否决权。",
        visual_kind="gate",
        visual_title="核心回归Gate的动态、静态与红探针分账",
        visual_desc="八项核心、全量、静态和反例共同进入审查，任何红灯不被平均",
        nodes=(("核心", "8/8", "M"), ("全量", "39/39", "M"), ("静态", "8 files/0", "S"), ("否决", "fresh red", "当前6")),
        risk="只展示39/39而隐藏未纳入套件的六个反例",
        footer="Java：Surefire全绿也需单独security regression suite",
        code_label="导师核心Gate示例；八项名字与六个反例均应进入机器可读报告",
        code_lang="python",
        code=(
            ('core_ok = report.core_tests == 8 and report.core_failures == 0', "核心集合单列，防止全量其他测试稀释可靠性回归。", "只看39总数无法确认八条关键路径是否仍在。"),
            ('full_ok = report.tests == 39 and report.failures == report.errors == report.skips == 0', "总数与failure/error/skip共同合取，避免假绿。", "省略skip会把未执行关键测试当成通过。"),
            ('static_ok = report.python_files == 8 and report.static_issues == report.compile_exit == 0', "静态和编译保持S标签，不伪装动态运行。", "AST未发现危险名不等于部署不存在控制旁路。"),
            ('red_ok = report.future_approval + report.empty_approver + report.extra_scope + report.bool_confidence + report.negation + report.deadline_equal == 0', "六个fresh主链反例逐项进入硬否决，不能用总分平均。", "漏任一项都会让已复现缺口在39/39后被隐藏。"),
            ('return core_ok and full_ok and static_ok and red_ok', "合取结果当前为False，诚实表达参考链仍有P0。", "改成多数票会允许安全红灯被大量普通绿测盖住。"),
        ),
        java_rows=(("核心套件", "8 named tests", "JUnit tag core"), ("全量", "unittest discover", "test task"), ("静态", "AST checker", "SpotBugs/ArchUnit"), ("硬否决", "red_ok", "quality gate blocker")),
        experiments=("按精确八项命令重跑并保存逐项ok与exit0", "临时从Gate删除deadline_equal，令Gate完整性测试变红后恢复"),
    ),
    Unit(
        n=10,
        title="D02发布判定、英语口述与停止条件",
        metaphor="交接清单像夜班钥匙柜，已验、红灯和未接通都要有固定格子",
        actual="英语任务卡资源已生成但未本地播放或验证字幕，状态P；3到5分钟复述和80到120词日志未执行，状态N。真实LangGraph/API/ROS仍P。",
        proves="证明教程、测试入口和英语任务模板可用；不证明学习者已经完成表达或真实系统可发布。",
        not_proves="不证明主链六红、Career动态3/静态3已修复，也不证明真实cancel/UNKNOWN对账、生产观测、真实机器人闭环或英语产出。",
        teaches="交付结论写成条件式：只有核心/全量/红探针/真实运行/英语各自达到目标等级才升级，当前明确不放行真实发布。",
        progression="证据快照 → blocker清单 → 条件Gate → 英语复述 → 保存hash → 停止扩张。",
        summary="今天可交付的是M/S参考教程和清晰红灯，不是R级机器人系统；下一步只先修90秒与审批/输入合同。",
        visual_kind="timeline",
        visual_title="D02收尾：证据、红灯、复述与停止",
        visual_desc="时间线先冻结测试证据，再登记红灯、英语状态并停止范围扩张",
        nodes=(("Evidence", "8/8+39/39", "M/S"), ("Blockers", "6+D3+S3", "RED/GAP"), ("English", "播放P/输出N", "不升级"), ("Stop", "hash+handoff", "real release P")),
        risk="把教程完成、英语卡生成或Fallback演示写成真实发布完成",
        footer="Java：Definition of Done要引用artifact与blocker，不靠口头完成",
        code_label="发布判定目标函数；当前输入应返回False并列出缺口",
        code_lang="python",
        code=(
            ('checks = {"core": core_ok, "full": full_ok, "red": red_ok, "runtime": runtime_ok}', "把关键观察面命名，失败时能返回具体补救方向。", "一个裸布尔会诱导反复重跑而不知道缺哪类证据。"),
            ('missing = tuple(name for name, ok in checks.items() if not ok)', "收集全部缺口而不是只报第一个，让交接不丢红灯。", "只返回首错会让后续P0在修复后才突然出现。"),
            ('english_status = {"playback": "P", "speaking": "N", "log": "N"}', "英语输入与输出分别记账，卡片存在不等于任务完成。", "把generated写completed会伪造学习者行为。"),
            ('release_real_system = not missing and all(value == "R" for value in runtime_levels)', "真实发布要求所有目标运行观察面为R且无缺口。", "Fallback M或静态S都不能替代真实Action、API与模型。"),
            ('return release_real_system, missing, english_status', "同时交付结论、缺口和英语状态，支持下一日复核。", "只写PASS会掩盖红灯、P和N的边界。"),
        ),
        java_rows=(("检查表", "dict", "Map<String,Boolean>"), ("缺口", "tuple", "immutable List"), ("英语状态", "P/N map", "enum task status"), ("不等价", "tutorial done", "不等于real release")),
        experiments=("把当前核心绿、六红、runtime P和英语P/N输入判定，确认release=False", "故意把M当R或generated当completed，令证据等级测试先红再恢复"),
    ),
)

D02_HEADER = """# W09-D02 导师逐单元指导版：有限重试、可观测性与核心回归

> **配套文档**：W09-D02主题、三向迁移、英语卡、终审、参考实现/测试、W08-D07对照
> **指导方式**：每单元按N.0～N.5证据驱动拆解，先分类再预算再失败实验
> **学员画像**：Java背景，正在迁移到Python/C++与工业机器人Agent工程
> **硬性规则**：十单元、逐行四列表、三案例、Java表、双实验、十张680×300 SVG
> **今日主题**：有限重试、可观测性与核心回归，红探针拥有硬否决权

> 对照材料：写作宪法1.1、D02主题、三向迁移、英语任务卡、W09终审、完整参考实现/测试与W08-D07正式导师版。
>
> 分级：R=目标真实运行；M=本机动态Mock/Fallback；S=静态/编译；P=待验证；N=未执行。测试绿不覆盖未纳入测试的反例。

## Fresh证据总览（2026-08-11）

| 观察面 | fresh结果 | 等级 | 限制 |
|---|---|---|---|
| D02核心回归 | 8/8，0.001s，exit0 | M | 单进程Fake Adapter |
| 全量回归 | 39/39，0.003s，failure/error/skip=0，exit0 | M | 含Career常规样本 |
| static | 8 files，passed=true，failure/unsafe全零 | S | 只检查冻结AST规则 |
| compileall | exit0 | S | 只证明可编译 |
| demo | OK、dispatch1、audit10、replay=true | M | ROS/Nav2/HW=P |
| 90秒边界 | transient恰好90秒后以timeout0再派发并OK，dispatch2 | RED/M | 91秒测试未覆盖等号 |
| 其他主链反例 | future、空approver、extra scope、bool confidence、否定句均误放行 | RED/M | 必须各自进Gate |
| 英语任务 | 卡片生成；播放/字幕P，口述/日志N | P/N | 无学习者raw |

**核心8项：** 同请求重放、同键冲突、瞬态成功、重试耗尽、总时限、取消映射、UNKNOWN失败关闭、审计关联。真实cancel握手、同Goal对账、metrics/health、LangGraph、API与ROS Action没有业务raw，保持P。"""

D02_QUICK = """# 速查卡：W09-D02有限重试与可观测性

## 1. 重试公式

attempts含首次调用；retries=attempts-1。默认max_attempts=3，所以最多三次派发，不是三次重试。

## 2. 可重试矩阵

| 结果 | 普通重试 | 处理 |
|---|---|---|
| SUCCEEDED | 否 | 进入Inspection |
| TRANSIENT_FAILURE | 预算内是 | 下一attempt |
| FAILED | 否 | FAILED |
| TIMED_OUT | 否 | TIMED_OUT并对账 |
| CANCELED | 否 | 仅最终回执后CANCELED |
| UNKNOWN | 否 | freeze、同Goal查询、HITL |

## 3. Deadline铁律

调用前要求remaining严格大于0；回执后elapsed大于等于budget即超时。当前等号红灯会产生timeout0的第二次派发。

## 4. Cancel与UNKNOWN

cancel request、accepted、final CANCELED、物理E-stop是四件事。UNKNOWN不自动重派、不宣称已停；目标是冻结编排、保留Goal ID、同Goal对账与HITL。

## 5. 幂等与原子性

同键同指纹可重放；同键异指纹冲突且第二次副作用增量0。内存set/dict只证明单实例顺序M，不证明DB事务、rollback或exactly-once。

## 6. 可观测性三分

Audit记录事件，Metrics记录频率/延迟，Health回答是否接流量；参考实现只有内存Audit，后两者和跨服务Trace为P。

## 7. Fresh Gate

核心8/8与全量39/39为M，static/compile为S；主链六红、Career动态3（倒序日期READY、SAMPLE直登、第6条）和静态3（bool显式类型门、trusted attestation、private receipt）拥有硬否决权。真实LangGraph/API/ROS/Nav2/HW为P，英语播放P、输出N。

## 8. 下一步与停止条件

先固化90秒等号测试，要求TOTAL_TIMEOUT、dispatch1、第二次delta0；再修future/空身份/精确scope/bool confidence/否定语义。保存raw、validator、hash后停止扩张。"""

if __name__ == "__main__":
    write_document("W09_D01_agent_draft.md", D01_HEADER, D01_UNITS, D01_QUICK, 1)
    write_document("W09_D02_agent_draft.md", D02_HEADER, D02_UNITS, D02_QUICK, 2)
