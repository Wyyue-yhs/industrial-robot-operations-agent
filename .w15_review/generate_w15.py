from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from html import escape
from pathlib import Path
import re


ROOT = Path("/mnt/c/Users/Administrator/.codex/visualizations/2026/08/10/019fea36-8d46-7153-a742-904d87b73cd1")
W15 = ROOT / "w10_w16_inputs" / "W15_技术面试"
BT = chr(96)

TITLES = {
    1: "Python、后端与Agent面试",
    2: "C++17与ROS 2面试",
    3: "传感器、数据生命周期与工业系统面试",
    4: "LLM、VLM、VLA与Sim-to-Real面试",
    5: "英文系统设计模拟",
    6: "技术与Behavioral模拟面试",
    7: "技术面试证据只读周审计",
}
FILES = {d: f"W15_D{d:02d}_C++_Java_Python三向迁移版详细教程.md" for d in range(1, 8)}

BOUND = {
    1: "参考Python/Agent代码与测试可运行，但没有学习者20分钟独立首版、35～60分钟计时录音、追问或改错raw；这些保持P/N。",
    2: "参考C++示例不等于学习者独立编译；共享环境没有学习者ROS 2 CLI、仿真节点、真实AMR或物理急停证据，均保持P/N。",
    3: "题卡与纯函数只能证明合同；没有学习者五个工业场景回答、协议故障raw、真实传感器、ONNX provider或边缘部署证据，均保持P/N。",
    4: "Phase5链接与VLM/VLA边界是教材和参考合同；Gate B仍0/12，没有真实VLM、VLA训练、Sim-to-Real或真机证据。",
    5: "SD-01/SD-02模板不是学习者设计；没有35～55分钟录音、转写、图、scorecard及各自SHA，因此两次系统设计为P/N。",
    6: "参考题库、fixture与STAR模板不是本人答案或经历；没有混合技术录音、Behavioral录音、五条真实STAR与changed+improved复测。",
    7: "D07只读复盘不生成新证据；W15 fixture仍PARTIAL 0/7，Gate C fixture仍PARTIAL 0/12，不能由教材完成自动升级。",
}

TESTS = {
    1: "tests.test_interview、tests.test_python_agent_interview_reference",
    2: "tests.test_interview_r5与examples/cpp_raii_worker.cpp；ROS CLI本轮未运行",
    3: "tests.test_interview_r5中的RunnableExercise与题库合同",
    4: "tests.test_interview_r5中的STAR、runnable与边界合同",
    5: "tests.test_interview_r5中的SystemDesignAttempt合同",
    6: "tests.test_interview与tests.test_interview_r5中的录音、STAR、复测合同",
    7: "Phase6全量107项、W15 fixture与Gate C fixture",
}

JAVA = {
    1: ("dataclass/asyncio/事务", "record/CompletableFuture/事务模板", "Future取消同样不保证远端副作用撤销"),
    2: ("context manager/Protocol", "try-with-resources/interface", "GC不是确定性RAII，ROS executor也不是线程池同义词"),
    3: ("frozen record/状态机", "record/enum状态机", "连接在线不代表测量fresh，hash不证明数据无泄漏"),
    4: ("policy gate/typed result", "sealed result/policy service", "模型输出不是授权，软件stop不是物理E-stop"),
    5: ("exact dict/tuple", "record/EnumMap/List.copyOf", "schema通过不代表英语表达、图或追问真实发生"),
    6: ("immutable artifact", "record/不可变集合", "模板字段完整不证明STAR事实或录音本人性"),
    7: ("只读快照", "unmodifiable view", "旧PASSED字段与文件存在不能替代重算hash和子evaluator"),
}


@dataclass(frozen=True)
class Unit:
    title: str
    labels: tuple[str, str, str, str]
    slogan: str
    risk: str
    viz: str


META: dict[tuple[int, int], tuple[tuple[str, str, str, str], str, str]] = {
    (1,1): (("题卡合同","答案锚点","追问树","证据任务"), "回答要能被追问和复现，不是背一段标准答案", "flow"),
    (1,2): (("总期限","单次等待","取消清理","远端UNKNOWN"), "本地timeout只结束等待，不能宣称远端副作用已撤销", "timeline"),
    (1,3): (("请求身份","payload摘要","UNIQUE","冲突拒绝"), "幂等键必须绑定同一请求语义，重复键不同载荷要冲突", "decision"),
    (1,4): (("瞬时错误","重试预算","UNKNOWN","对账终态"), "只有确定未产生副作用的瞬时错误才可重试", "state"),
    (1,5): (("工具白名单","策略门","人工审批","审计回执"), "Agent只能提出受控工具调用，不能把模型输出当授权", "gate"),
    (1,6): (("端到端P99","连接池等待","依赖耗时","Trace分段"), "先定位延迟预算落在哪一段，再谈扩容或重试", "stack"),
    (1,7): (("Outbox提交","至少一次投递","Inbox去重","Checkpoint"), "投递至少一次不等于业务副作用至少一次", "flow"),
    (1,8): (("Python语义","Java映射","C++所有权","失败等价"), "迁移的是合同与失败语义，不是逐字翻译语法", "compare"),
    (1,9): (("正常路径","超时路径","冲突路径","UNKNOWN路径"), "故障矩阵要固定输入、终态、调用次数和raw", "matrix"),
    (1,10): (("35至60分钟","至少五题","七维评分","证据四件套"), "未来模拟必须由学习者计时、录制、评分和改错", "gate"),
    (2,1): (("构造获得","作用域持有","析构释放","异常安全"), "RAII把资源生命周期绑定对象作用域，而不是靠记得释放", "timeline"),
    (2,2): (("唯一所有者","不可复制","允许移动","观察者不持有"), "所有权要能从类型和特殊成员函数看出来", "compare"),
    (2,3): (("锁的作用域","异常展开","线程收束","一次释放"), "并发资源必须在异常和提前返回时仍确定回收", "state"),
    (2,4): (("Executor","回调组","Lifecycle合法转换","线程安全"), "回调组约束并发语义，不等于每个回调独占线程", "matrix"),
    (2,5): (("Topic流","Service短请求","Action长任务","取消反馈"), "通信原语按交互语义选，不按名字熟悉度选", "decision"),
    (2,6): (("Publisher offer","Subscriber request","可靠性兼容","Durability兼容"), "QoS要比较offered与requested，节点在线不代表能收消息", "matrix"),
    (2,7): (("source frame","target frame","时间戳","新鲜度"), "坐标变换必须同时回答从哪到哪以及何时有效", "flow"),
    (2,8): (("L1图与节点","L2 TF与时间","L3传感与QoS","L4代价地图"), "Nav2排障从最小可观察层开始，不直接调参数", "ladder"),
    (2,9): (("源码SHA","编译运行raw","ROS CLI raw","失败前后对照"), "C++本地运行和ROS CLI是两条独立证据，不能互相代替", "compare"),
    (2,10): (("CR题卡","计时回答","Runnable证据","W15子项"), "参考答案不是学习者C++或ROS能力证据", "gate"),
    (3,1): (("题目身份","限时","三点锚点","追问证据"), "工业题回答要从测量假设落到可执行最小检查", "flow"),
    (3,2): (("Camera纹理","IMU漂移","LiDAR几何","时间融合"), "传感器互补来自不同测量模型和失败模式", "compare"),
    (3,3): (("时间偏差","frame错误","玻璃反射","最小验证"), "先分离时间、坐标和材质反射，再改融合参数", "decision"),
    (3,4): (("采集身份","manifest","按序列切分","版本冻结"), "随机帧切分会把同一序列泄漏到训练和评测", "flow"),
    (3,5): (("泄漏检查","漂移窗口","有限数值","阈值版本"), "指标必须有限、可复算并绑定数据版本", "gate"),
    (3,6): (("PLC权限边界","SCADA监控","OPC UA只读","MQTT传输"), "协议位置与读写权限必须跨IT与OT边界讲清", "stack"),
    (3,7): (("连接在线","消息时间","fresh阈值","STALE阻断"), "MQTT在线只证明连接，不证明数据仍新鲜", "state"),
    (3,8): (("模型哈希","输入合同","provider","回滚条件"), "ONNX文件存在不等于目标provider能正确运行", "gate"),
    (3,9): (("四轨各两题","七维有限分","mistake-action","复测缺口"), "混合面试需要配额、改错和changed-question复测", "matrix"),
    (3,10): (("track","kind","命令raw","scenario子项"), "Runnable记录合同不执行命令，Gate必须回查真实输出", "gate"),
    (4,1): (("LLM建议","VLM观察","VLA动作","Policy授权"), "模型能力层次不同，但任何输出都不能绕过权限和安全门", "stack"),
    (4,2): (("观测","动作空间","token","action chunk"), "动作表示必须绑定频率、范围、坐标系和执行边界", "flow"),
    (4,3): (("示范数据","BC监督","RL奖励","安全约束"), "会描述VLA不等于训练或部署过VLA", "compare"),
    (4,4): (("data版本","train配置","eval门槛","deploy反馈"), "模型生命周期每一步都要绑定不可变身份与回滚点", "cycle"),
    (4,5): (("VLM输出","schema gate","policy gate","仅记录检查"), "Phase5 guarded chain禁止视觉结果直接产生机器人运动", "gate"),
    (4,6): (("VLM建议","PLC权威","时间偏差","HITL仲裁"), "冲突时以授权源和新鲜度为准，不能让模型投票胜出", "decision"),
    (4,7): (("感知差距","动力学差距","延迟差距","安全后果"), "Sim-to-Real先列差距、检测和回退，再谈上线", "matrix"),
    (4,8): (("offline","replay","simulation","shadow"), "证据按风险逐级提升，低等级成功不能跳到真机", "ladder"),
    (4,9): (("VV固定题","混合配额","改错动作","换题提升"), "复测必须换题且至少一维提升，同时阻断维度清零", "timeline"),
    (4,10): (("诚实边界","Phase5链接","Runnable矩阵","W15七项"), "局部VLM练习不能自证W15 Gate或Gate B通过", "gate"),
    (5,1): (("SD-01","SD-02","模板fixture","本人录音"), "固定题目提供可比性，但模板不能冒充本人设计", "compare"),
    (5,2): (("QuestionCard九字段","QuestionBank四字段","唯一ID","六轨最低数"), "题库解析必须exact，参考29张不是永恒数量合同", "gate"),
    (5,3): (("需求澄清","合同与架构","故障与安全","权衡总结"), "35至55分钟需要显式节奏，避免只画快乐路径", "timeline"),
    (5,4): (("attempt身份","起止时间","八节内容","三份hash证据"), "SystemDesignAttempt十字段只描述工件，不自动证明表现", "gate"),
    (5,5): (("八节exact","七维exact","阻断三维","平均至少3.5"), "schema与评分要双重核验，不能只信一个passed布尔值", "matrix"),
    (5,6): (("任务合同","命令身份","边缘适配","操作员接管"), "SD-01要把云端意图与OT执行边界拆开", "stack"),
    (5,7): (("lease","fencing token","UNKNOWN","reconcile"), "split-brain用租约和栅栏阻断旧所有者，超时后先对账", "state"),
    (5,8): (("VLM schema","置信与fresh","HITL","禁止直控"), "SD-02中VLM只能给结构化建议，不能直接写PLC或导航", "gate"),
    (5,9): (("IT入口","OT边界","fallback","canary与drift"), "上线策略必须写降级、回滚和漂移检测", "flow"),
    (5,10): (("恰好两题","各35至55分钟","各三份hash","七维人工复核"), "两题集合要分别验收，不能一份泛化证据覆盖两题", "gate"),
    (6,1): (("技术mixed","Behavioral","motivation","retest"), "四类活动的题量、时长、事实与通过条件不同", "compare"),
    (6,2): (("exact十二字段","七维finite","三个阻断维","mistake-action"), "平均分不能掩盖correctness、evidence或honest_boundary低分", "gate"),
    (6,3): (("attempt","question IDs","duration","四份媒体hash"), "录音工件九字段仍需验证本人性、时长和本地文件hash", "stack"),
    (6,4): (("Python两题","C++两题","工业两题","VLM两题"), "TECHNICAL_MIXED至少八题且四轨各两题，需要人工增强核验", "matrix"),
    (6,5): (("真实情境","个人任务","至少三动作","可核结果"), "StarFact十二字段要链接Claim与证据，禁止编数字", "flow"),
    (6,6): (("事故","冲突","失败学习","领导协作"), "五类STAR要去重事实、审计隐私并保持同一经历口径", "compare"),
    (6,7): (("25至45分钟","至少五题","追问一致","事实不漂移"), "Behavioral录音要经得起连续追问，不能只验模板字段", "timeline"),
    (6,8): (("Siemens版本","Robotics版本","岗位事实","占位符清零"), "动机答案可定制但不能虚构岗位、客户或部署经历", "decision"),
    (6,9): (("完成action","换题集","至少一维提升","阻断维过线"), "复测必须changed并improved，不是重录同一答案", "state"),
    (6,10): (("Behavioral工件","retest报告","honest scope","D07入口"), "局部evaluator不能自证W15 Gate，七项必须逐项回查", "gate"),
    (7,1): (("教材完成","参考测试","本人证据","当前0比7"), "教材质量与学习者完成度必须分账", "compare"),
    (7,2): (("独立首版","总预算","UNKNOWN","录音改错"), "D01只读审查必须看到学习者raw，不能拿参考答案补洞", "gate"),
    (7,3): (("RAII raw","编译退出码","ROS CLI raw","证据等级"), "D02的C++和ROS证据分别核验，仿真不冒充真机", "gate"),
    (7,4): (("传感对比","split防泄漏","工业场景","故障前后"), "D03场景必须有观察、假设、最小检查和修复复跑", "matrix"),
    (7,5): (("VLM边界","Phase5链接","证据阶梯","真实缺口"), "D04说明力不等于真实VLM、VLA或Sim-to-Real经验", "ladder"),
    (7,6): (("SD-01","SD-02","八节覆盖","两份独立hash"), "D05两题不可互相覆盖，模板或一份图不能计两次", "compare"),
    (7,7): (("五条STAR","混合录音","Behavioral录音","changed复测"), "D06事实、媒体和提升要分别重算证据", "flow"),
    (7,8): (("七项exact","最低等级","文件hash","报告复算"), "只读W15 Gate不信旧status，逐项核验后仍以证据为准", "gate"),
    (7,9): (("W15缺口","W16入口","Gate C十二项","不自动升级"), "进入下一周不等于W15或Gate C已经通过", "decision"),
    (7,10): (("英文周报","一个动作","owner与日期","90分钟停止"), "复盘只选择最小下一步，到点停止而不是周日补作业", "timeline"),
}


def load(day: int) -> list[Unit]:
    text = (W15 / FILES[day]).read_text(encoding="utf-8")
    titles = [m.group(2).strip() for line in text.splitlines() if (m := re.match(r"^## 知识单元 (\d+)：(.+)$", line))]
    if len(titles) != 10:
        raise RuntimeError((day, len(titles)))
    units = []
    for number, title in enumerate(titles, 1):
        labels, slogan, viz = META[(day, number)]
        risk = f"把“{title}”的参考题卡、fixture、静态字段或旧status冒充学习者本人的计时回答与运行证据"
        units.append(Unit(title, labels, slogan, risk, viz))
    return units


ANCHORS: dict[tuple[int, int], str] = {
    (1, 1): """def d01_u01_question_card(row):
    expected = {'question_id','track','difficulty','prompt','time_limit_seconds','answer_anchor','follow_ups','failure_signals','evidence_task'}
    if set(row) != expected:
        return {'status':'INVALID','reason':'question_card_exact_9'}
    if len(row['answer_anchor']) < 3 or len(row['follow_ups']) < 2:
        return {'status':'INVALID','reason':'followable_answer_missing'}
    if not 60 <= row['time_limit_seconds'] <= 3000:
        return {'status':'INVALID','reason':'time_limit'}
    return {'status':'READY_FOR_LEARNER_ATTEMPT','question_id':row['question_id']}""",
    (1, 2): """def d01_u02_timeout_budget(total_seconds, elapsed_seconds, per_attempt_seconds, remote_state):
    numbers = (total_seconds,elapsed_seconds,per_attempt_seconds)
    finite = all(isinstance(value,(int,float)) and not isinstance(value,bool) and value == value and abs(value) != float('inf') for value in numbers)
    if not finite or total_seconds <= 0 or elapsed_seconds < 0 or per_attempt_seconds <= 0:
        return {'local':'INVALID_BUDGET','remote':remote_state,'next':'STOP'}
    remaining = total_seconds - elapsed_seconds
    if remaining <= 0:
        return {'local':'TIMED_OUT','remote':remote_state,'next':'RECONCILE'}
    attempt_timeout = min(remaining,per_attempt_seconds)
    return {'local':'WAITING','remote':remote_state,'attempt_timeout':attempt_timeout}""",
    (1, 3): """def d01_u03_idempotency(existing, request_id, payload_sha256, actual_payload_sha256):
    if payload_sha256 != actual_payload_sha256:
        return {'status':'INVALID_HASH','writes':0}
    previous = existing.get(request_id)
    if previous is None:
        return {'status':'CREATE','writes':1,'identity':(request_id,payload_sha256)}
    if previous != payload_sha256:
        return {'status':'IDEMPOTENCY_CONFLICT','writes':0}
    return {'status':'REPLAY_EXISTING','writes':0,'identity':(request_id,payload_sha256)}""",
    (1, 4): """def d01_u04_retry(outcome, attempt, max_attempts, idempotency_confirmed):
    if isinstance(attempt,bool) or not isinstance(attempt,int) or isinstance(max_attempts,bool) or not isinstance(max_attempts,int) or attempt < 1 or max_attempts < 1:
        return {'next':'STOP','retry':False,'reason':'attempt_budget_invalid'}
    if outcome == 'UNKNOWN':
        return {'next':'RECONCILE','retry':False,'reason':'remote_effect_unknown'}
    if idempotency_confirmed is not True:
        return {'next':'STOP','retry':False,'reason':'idempotency_unproven'}
    if outcome not in {'TIMEOUT_BEFORE_SEND','UNAVAILABLE'}:
        return {'next':'STOP','retry':False,'reason':'non_retryable'}
    allowed = attempt < max_attempts
    return {'next':'RETRY' if allowed else 'EXHAUSTED','retry':allowed,'reason':'budget_checked'}""",
    (1, 5): """def d01_u05_tool_proposal(actor_role, tool_name, arguments, approval):
    allowlist = {'record_inspection','get_mission_status'}
    if actor_role != 'SERVICE' or tool_name not in allowlist:
        return {'status':'DENIED','dispatches':0,'reason':'identity_or_allowlist'}
    if tool_name == 'record_inspection' and approval != 'APPROVED':
        return {'status':'HITL_REQUIRED','dispatches':0,'audit':(tool_name,arguments)}
    return {'status':'AUTHORIZED_TOOL_CALL','dispatches':0,'audit':(tool_name,arguments,approval)}""",
    (1, 6): """def d01_u06_latency(samples_ms, pool_wait_ms, dependency_ms):
    if not samples_ms or any(value < 0 for value in samples_ms):
        return {'status':'INVALID','reason':'samples'}
    ordered = sorted(samples_ms)
    index = min(len(ordered)-1, max(0, (99*len(ordered)+99)//100-1))
    p99 = ordered[index]
    known = pool_wait_ms + dependency_ms
    return {'status':'MEASURED','p99_ms':p99,'known_segment_ms':known,'unattributed_ms':max(0,p99-known)}""",
    (1, 7): """def d01_u07_delivery(outbox_committed, message_id, inbox_seen, checkpoint):
    if not outbox_committed:
        return {'status':'BLOCKED','effect_count':0,'checkpoint':checkpoint}
    if message_id in inbox_seen:
        return {'status':'DUPLICATE_ACK','effect_count':0,'checkpoint':checkpoint}
    updated = tuple(sorted(set(inbox_seen) | {message_id}))
    return {'status':'APPLY_ONCE','effect_count':1,'inbox':updated,'checkpoint':message_id}""",
    (1, 8): """def d01_u08_semantic_port(source_contract, target_contract, failure_map):
    required = {'identity','state','timeout','unknown','evidence'}
    if set(source_contract) != required or set(target_contract) != required:
        return {'status':'INVALID','reason':'contract_shape'}
    drift = tuple(name for name in sorted(required) if source_contract[name] != target_contract[name])
    if set(failure_map) != {'TIMEOUT','CONFLICT','UNKNOWN'}:
        return {'status':'INVALID','reason':'failure_map'}
    return {'status':'EQUIVALENT' if not drift else 'PARTIAL','drift':drift,'failure_map':failure_map}""",
    (1, 9): """def d01_u09_fault_matrix(rows, expected_cases, actual_hashes, evidence_root_prefix):
    by_case = {row['case_id']:row for row in rows if set(row) == {'case_id','terminal','dependency_calls','next_started','raw'}}
    if len(rows) != len(by_case) or set(by_case) != set(expected_cases):
        return {'status':'INVALID','reasons':('missing_duplicate_or_shape',)}
    reasons = []
    for case_id,expected in expected_cases.items():
        row = by_case[case_id]
        reference = row['raw']
        path = reference.get('path','') if isinstance(reference,dict) else ''
        inside = path.startswith(evidence_root_prefix.rstrip('/') + '/') and '..' not in path.split('/')
        if row['terminal'] != expected or row['next_started'] or not inside or set(reference) != {'path','sha256'} or actual_hashes.get(path) != reference.get('sha256'):
            reasons.append(case_id)
    return {'status':'PASSED' if not reasons else 'PARTIAL','reasons':tuple(reasons)}""",    (1, 10): """def d01_u10_local_mock_review(artifact, actual_hashes, evidence_root_prefix):
    expected = {'attempt','question_ids','duration_seconds','recording','transcript','scorecard','corrected_answers','evidence_level','source_kind'}
    reasons = []
    if not isinstance(artifact,dict) or set(artifact) != expected:
        reasons.append('recorded_artifact_exact_9')
    else:
        duration = artifact['duration_seconds']
        if artifact['source_kind'] != 'LEARNER_RECORDING' or isinstance(duration,bool) or not isinstance(duration,int) or not 2100 <= duration <= 3600:
            reasons.append('learner_or_duration')
        if len(set(artifact['question_ids'])) < 5 or artifact['evidence_level'] not in {'E2','E3','E4','E5'}:
            reasons.append('question_count_or_level')
        for field in ('recording','transcript','scorecard','corrected_answers'):
            reference = artifact[field]
            path = reference.get('path','') if isinstance(reference,dict) else ''
            inside = path.startswith(evidence_root_prefix.rstrip('/') + '/') and '..' not in path.split('/')
            if not inside or set(reference) != {'path','sha256'} or actual_hashes.get(path) != reference.get('sha256'):
                reasons.append(field + '_reference_unverified')
    return {'evaluator':'LOCAL_PYTHON_AGENT_TIMED_MOCK','status':'PASSED' if not reasons else 'PARTIAL','reasons':tuple(reasons)}""",
}

ANCHORS.update({
    (2, 1): """def d02_u01_raii(events, acquired, used, released):
    expected = ('acquire','use','release')
    observed = tuple(events)
    if observed != expected:
        return {'status':'INVALID_ORDER','observed':observed}
    if acquired != 1 or used < 1 or released != 1:
        return {'status':'INVALID_COUNT','counts':(acquired,used,released)}
    return {'status':'RESOURCE_LIFETIME_VERIFIED','counts':(acquired,used,released)}""",
    (2, 2): """def d02_u02_move_owner(owner_before, owner_after, observer, copy_attempted):
    if copy_attempted:
        return {'status':'REJECT_COPY','owner':owner_before}
    if owner_before == owner_after or not owner_after:
        return {'status':'INVALID_MOVE','owner':owner_before}
    if observer != owner_before:
        return {'status':'INVALID_OBSERVER','owner':owner_before}
    return {'status':'MOVED','old_owner':'EMPTY','new_owner':owner_after,'observer':observer}""",
    (2, 3): """def d02_u03_exception_cleanup(lock_events, worker_joined, resource_releases):
    reasons = []
    if tuple(lock_events) != ('lock','unlock'):
        reasons.append('lock_scope')
    if worker_joined is not True:
        reasons.append('worker_not_joined')
    if resource_releases != 1:
        reasons.append('resource_release_count')
    return {'status':'SAFE_UNWIND' if not reasons else 'PARTIAL','reasons':tuple(reasons)}""",
    (2, 4): """def d02_u04_callback_group(group_kind, callbacks, shared_state_guarded):
    if group_kind not in {'MUTUALLY_EXCLUSIVE','REENTRANT'}:
        return {'status':'INVALID_GROUP','callbacks':tuple(callbacks)}
    if len(callbacks) != len(set(callbacks)):
        return {'status':'INVALID_CALLBACKS','callbacks':tuple(callbacks)}
    if group_kind == 'REENTRANT' and shared_state_guarded is not True:
        return {'status':'RACE_RISK','callbacks':tuple(callbacks)}
    return {'status':'CONCURRENCY_CONTRACT_READY','callbacks':tuple(callbacks)}""",
    (2, 5): """def d02_u05_ros_primitive(interaction, needs_feedback, cancellable):
    if interaction == 'STREAM' and not needs_feedback and not cancellable:
        return 'TOPIC'
    if interaction == 'SHORT_REQUEST' and needs_feedback and not cancellable:
        return 'SERVICE'
    if interaction == 'LONG_RUNNING' and needs_feedback and cancellable:
        return 'ACTION'
    return 'CONTRACT_UNCLEAR'""",
    (2, 6): """def d02_u06_qos(offered_reliability, requested_reliability, offered_durability, requested_durability):
    rank = {'BEST_EFFORT':0,'RELIABLE':1}
    durability = {'VOLATILE':0,'TRANSIENT_LOCAL':1}
    if offered_reliability not in rank or requested_reliability not in rank:
        return {'compatible':False,'reason':'unknown_reliability'}
    if offered_durability not in durability or requested_durability not in durability:
        return {'compatible':False,'reason':'unknown_durability'}
    compatible = rank[offered_reliability] >= rank[requested_reliability] and durability[offered_durability] >= durability[requested_durability]
    return {'compatible':compatible,'reason':'matched' if compatible else 'offered_below_requested'}""",
    (2, 7): """def d02_u07_transform(source_frame, target_frame, stamp_age_ms, maximum_age_ms):
    if not source_frame or not target_frame or source_frame == target_frame:
        return {'status':'INVALID_FRAME','lookup':None}
    if stamp_age_ms < 0 or stamp_age_ms > maximum_age_ms:
        return {'status':'STALE','lookup':(source_frame,target_frame)}
    return {'status':'LOOKUP_READY','lookup':(source_frame,target_frame),'age_ms':stamp_age_ms}""",
    (2, 8): """def d02_u08_nav2_triage(observations):
    layers = ('GRAPH_NODE','TF_TIME','SENSOR_QOS','COSTMAP','PLANNER_CONTROLLER')
    if set(observations) != set(layers):
        return {'status':'INVALID_MATRIX','first_failure':None}
    for layer in layers:
        if observations[layer] != 'OK':
            return {'status':'BLOCKED','first_failure':layer}
    return {'status':'STACK_HEALTHY','first_failure':None}""",
    (2, 9): """def d02_u09_runnable_evidence(cpp, ros_cli, actual_hashes, evidence_root_prefix):
    expected = {'command','exit_code','raw','source','environment','subject'}
    reasons = []
    for name,row in (('cpp',cpp),('ros_cli',ros_cli)):
        if not isinstance(row,dict) or set(row) != expected or row['subject'] != 'LEARNER' or row['exit_code'] != 0:
            reasons.append(name + '_shape_subject_or_exit')
            continue
        for role in ('raw','source'):
            reference = row[role]
            path = reference.get('path','') if isinstance(reference,dict) else ''
            inside = path.startswith(evidence_root_prefix.rstrip('/') + '/') and '..' not in path.split('/')
            if not inside or set(reference) != {'path','sha256'} or actual_hashes.get(path) != reference.get('sha256'):
                reasons.append(name + '_' + role + '_reference')
    return {'status':'PASSED' if not reasons else 'PARTIAL','reasons':tuple(reasons),'tracks':('CPP_COMPILE_RUN','ROS_CLI')}""",
    (2, 10): """def d02_u10_local_cpp_ros(item, child_reports, actual_hashes):
    reasons = []
    if not isinstance(item,dict) or set(item) != {'name','status','evidence_level','evidence','detail'} or item.get('name') != 'cpp_ros2_runnable_and_cli_evidence':
        reasons.append('gate_item_exact_5')
    elif item['evidence_level'] not in {'E2','E3','E4','E5'} or item['status'] != 'PASSED':
        reasons.append('minimum_or_status')
    else:
        for reference in item['evidence']:
            if not isinstance(reference,dict) or set(reference) != {'path','sha256'} or actual_hashes.get(reference.get('path')) != reference.get('sha256'):
                reasons.append('gate_reference_unverified')
    required = {'cpp_compile_run','ros_cli_attempt'}
    if set(child_reports) != required:
        reasons.append('child_report_identity')
    for name in required:
        child = child_reports.get(name,{})
        if set(child) != {'status','artifact_ids','evidence_results'} or child.get('status') != 'PASSED' or not child.get('artifact_ids'):
            reasons.append(name + '_child_shape')
        elif not child['evidence_results'] or any(value != 'ok' for value in child['evidence_results'].values()):
            reasons.append(name + '_child_evidence')
    return {'evaluator':'LOCAL_CPP_ROS2_ITEM','status':'PASSED' if not reasons else 'PARTIAL','reasons':tuple(reasons)}""",
})

ANCHORS.update({
    (3, 1): """def d03_u01_sensor_card(card, elapsed_seconds):
    expected = {'question_id','track','difficulty','prompt','time_limit_seconds','answer_anchor','follow_ups','failure_signals','evidence_task'}
    if set(card) != expected or card.get('track') != 'SENSOR_INDUSTRIAL':
        return {'status':'INVALID_CARD','remaining':0}
    remaining = card['time_limit_seconds'] - elapsed_seconds
    if remaining < 0:
        return {'status':'TIMEBOX_EXCEEDED','remaining':remaining}
    return {'status':'ANSWERING','remaining':remaining,'anchors':tuple(card['answer_anchor'])}""",
    (3, 2): """def d03_u02_sensor_choice(texture, motion_rate, geometry_range, clock_synced):
    reasons = []
    if texture == 'LOW':
        reasons.append('camera_texture_risk')
    if motion_rate == 'HIGH':
        reasons.append('imu_bias_and_integration')
    if geometry_range == 'REFLECTIVE':
        reasons.append('lidar_return_risk')
    if clock_synced is not True:
        reasons.append('fusion_clock_unsynced')
    return {'status':'READY' if not reasons else 'MITIGATE','reasons':tuple(reasons)}""",
    (3, 3): """def d03_u03_fault_tree(timestamp_delta_ms, frame_matches, reflective_surface, threshold_ms):
    if abs(timestamp_delta_ms) > threshold_ms:
        return {'branch':'TIME','next_check':'compare_source_and_ros_clocks'}
    if frame_matches is not True:
        return {'branch':'FRAME','next_check':'inspect_tf_tree_and_header'}
    if reflective_surface is True:
        return {'branch':'MATERIAL','next_check':'capture_incidence_angle_returns'}
    return {'branch':'UNRESOLVED','next_check':'record_minimal_synchronized_sample'}""",
    (3, 4): """def d03_u04_sequence_split(rows, manifest):
    expected = {'dataset_id','version','source_sha256','split_policy','created_at'}
    if set(manifest) != expected or manifest['split_policy'] != 'BY_SEQUENCE':
        return {'status':'INVALID_MANIFEST','leakage':None}
    by_sequence = {}
    for row in rows:
        by_sequence.setdefault(row['sequence_id'],set()).add(row['split'])
    leaked = tuple(sorted(key for key, splits in by_sequence.items() if len(splits) > 1))
    return {'status':'PASSED' if not leaked else 'LEAKAGE','leaked_sequences':leaked}""",
    (3, 5): """def d03_u05_metrics(baseline, current, threshold, data_version):
    values = tuple(baseline) + tuple(current) + (threshold,)
    finite = all(isinstance(value,(int,float)) and not isinstance(value,bool) and value == value and abs(value) != float('inf') for value in values)
    if not data_version or not finite or not baseline or not current or threshold < 0:
        return {'status':'INVALID','drift':None}
    drift = abs(sum(current)/len(current) - sum(baseline)/len(baseline))
    return {'status':'DRIFT' if drift > threshold else 'STABLE','drift':drift,'data_version':data_version}""",
    (3, 6): """def d03_u06_it_ot(actor, protocol, operation, zone):
    allowed = {('PLC','MODBUS','WRITE','OT'),('SCADA','OPC_UA','READ','OT'),('EDGE','MQTT','PUBLISH','DMZ')}
    request = (actor,protocol,operation,zone)
    if request not in allowed:
        return {'status':'DENIED','request':request,'reason':'it_ot_policy'}
    return {'status':'AUTHORIZED_CONTRACT','request':request,'physical_write':request[:3] == ('PLC','MODBUS','WRITE')}""",
    (3, 7): """def d03_u07_freshness(connected, observed_at_ms, message_at_ms, maximum_age_ms):
    if connected is not True:
        return {'state':'OFFLINE','age_ms':None}
    age = observed_at_ms - message_at_ms
    if age < 0:
        return {'state':'CLOCK_ERROR','age_ms':age}
    if age > maximum_age_ms:
        return {'state':'ONLINE_STALE','age_ms':age}
    return {'state':'ONLINE_FRESH','age_ms':age}""",
    (3, 8): """def d03_u08_onnx_preflight(model_sha, manifest_sha, requested_provider, available_providers):
    if len(model_sha) != 64 or model_sha != manifest_sha:
        return {'status':'BLOCKED','reason':'model_identity'}
    if requested_provider not in set(available_providers):
        return {'status':'BLOCKED','reason':'provider_unavailable'}
    return {'status':'SESSION_MAY_BE_CREATED','provider':requested_provider,'runtime_proven':False}""",
    (3, 9): """def d03_u09_mixed_quota(question_ids, card_tracks, scores, action_items):
    required_tracks = {'PYTHON_AGENT','CPP_ROS2','SENSOR_INDUSTRIAL','VLM_VLA'}
    counts = {track:0 for track in required_tracks}
    for question_id in question_ids:
        track = card_tracks.get(question_id)
        if track in counts:
            counts[track] += 1
    finite = set(scores) == {'correctness','evidence','trade_off','failure_handling','honest_boundary','english_clarity','time_control'} and all(isinstance(value,(int,float)) and not isinstance(value,bool) and value == value and abs(value) != float('inf') for value in scores.values())
    quota_gaps = tuple(track for track,count in counts.items() if count < 2)
    return {'status':'READY_FOR_REVIEW' if not quota_gaps and finite and action_items else 'PARTIAL','quota_gaps':quota_gaps,'finite_scores':finite}""",
    (3, 10): """def d03_u10_local_scenario(exercise, actual_hashes, evidence_root_prefix):
    expected = {'exercise_id','track','kind','command','attempted_at','status','independent_minutes','ai_assistance_mode','evidence_level','source_file','outputs','failure_and_fix'}
    reasons = []
    if not isinstance(exercise,dict) or set(exercise) != expected or exercise.get('track') != 'SENSOR_INDUSTRIAL':
        reasons.append('runnable_exact_12')
    else:
        if exercise['status'] != 'PASSED' or exercise['independent_minutes'] < 20 or exercise['ai_assistance_mode'] == 'AI_USED_DURING_ATTEMPT' or exercise['evidence_level'] not in {'E1','E2','E3','E4','E5'}:
            reasons.append('attempt_independence_or_level')
        references = (exercise['source_file'],*exercise['outputs'])
        if len(references) < 2:
            reasons.append('source_and_output_required')
        for reference in references:
            path = reference.get('path','') if isinstance(reference,dict) else ''
            inside = path.startswith(evidence_root_prefix.rstrip('/') + '/') and '..' not in path.split('/')
            if not inside or set(reference) != {'path','sha256'} or actual_hashes.get(path) != reference.get('sha256'):
                reasons.append('source_or_output_reference')
    return {'evaluator':'LOCAL_SENSOR_SCENARIO','status':'PASSED' if not reasons else 'PARTIAL','reasons':tuple(reasons)}""",
})

ANCHORS.update({
    (4, 1): """def d04_u01_capability(kind, input_kind, output_kind, requested_effect):
    contracts = {'LLM':('TEXT','ADVICE'),'VLM':('IMAGE_TEXT','OBSERVATION'),'VLA':('OBSERVATION','ACTION_PROPOSAL')}
    if kind not in contracts or contracts[kind] != (input_kind,output_kind):
        return {'status':'INVALID_CAPABILITY','authorized':False}
    if requested_effect in {'ROBOT_MOTION','PLC_WRITE'}:
        return {'status':'POLICY_GATE_REQUIRED','authorized':False}
    return {'status':'NON_ACTUATING_OUTPUT','authorized':False}""",
    (4, 2): """def d04_u02_action_chunk(values, minimum, maximum, frame, frequency_hz):
    if not values or minimum >= maximum or frequency_hz <= 0:
        return {'status':'INVALID','chunk':()}
    if not frame or any(value < minimum or value > maximum for value in values):
        return {'status':'OUT_OF_CONTRACT','chunk':tuple(values)}
    return {'status':'BOUNDED_PROPOSAL','chunk':tuple(values),'frame':frame,'frequency_hz':frequency_hz}""",
    (4, 3): """def d04_u03_learning_claim(method, evidence_level, reward_defined, safety_constraints):
    if method not in {'BEHAVIOR_CLONING','REINFORCEMENT_LEARNING','VLA_INFERENCE'}:
        return {'status':'INVALID_METHOD','claim':'NONE'}
    if method == 'REINFORCEMENT_LEARNING' and not reward_defined:
        return {'status':'INVALID_RL','claim':'NONE'}
    if not safety_constraints:
        return {'status':'UNSAFE_SCOPE','claim':'NONE'}
    claim = 'IMPLEMENTED' if evidence_level in {'E3','E4','E5'} else 'STUDIED_ONLY'
    return {'status':'SCOPED','claim':claim,'method':method}""",
    (4, 4): """def d04_u04_model_lifecycle(data_id, train_id, eval_report, deploy_id, feedback_id):
    stages = (data_id,train_id,eval_report.get('model_id'),deploy_id,feedback_id)
    if any(not value for value in stages):
        return {'status':'INVALID_CHAIN','stages':stages}
    if train_id != eval_report.get('train_id') or deploy_id != eval_report.get('model_id'):
        return {'status':'IDENTITY_DRIFT','stages':stages}
    if eval_report.get('status') != 'PASSED':
        return {'status':'BLOCK_DEPLOY','stages':stages}
    return {'status':'ELIGIBLE_FOR_GUARDED_DEPLOY','stages':stages}""",
    (4, 5): """def d04_u05_guarded_vlm(vlm_result, schema_report, policy_report, requested_tool):
    reasons = []
    if set(vlm_result) != {'label','confidence','observed_at','model_id'}:
        reasons.append('vlm_result_shape')
    if schema_report.get('status') != 'PASSED':
        reasons.append('schema_gate')
    if policy_report.get('status') != 'PASSED':
        reasons.append('policy_gate')
    if requested_tool != 'record_inspection':
        reasons.append('actuating_tool_forbidden')
    return {'status':'RECORD_ONLY' if not reasons else 'BLOCKED','robot_dispatches':0,'reasons':tuple(reasons)}""",
    (4, 6): """def d04_u06_conflict(vlm, plc, maximum_age_ms, hitl_decision):
    reasons = []
    if plc.get('age_ms',maximum_age_ms+1) > maximum_age_ms:
        reasons.append('plc_stale')
    if vlm.get('age_ms',maximum_age_ms+1) > maximum_age_ms:
        reasons.append('vlm_stale')
    if vlm.get('state') != plc.get('state'):
        reasons.append('authoritative_conflict')
    if reasons and hitl_decision not in {'HOLD','REJECT','CONFIRM_PLC'}:
        reasons.append('hitl_missing')
    return {'status':'HOLD' if reasons else 'CONSISTENT','authority':'PLC','reasons':tuple(reasons)}""",
    (4, 7): """def d04_u07_sim2real_risk(rows):
    expected = {'gap','detection','mitigation','fallback','severity'}
    reasons = []
    for index,row in enumerate(rows):
        if set(row) != expected or row['severity'] not in {'LOW','MEDIUM','HIGH','CRITICAL'}:
            reasons.append('row_' + str(index))
        elif row['severity'] in {'HIGH','CRITICAL'} and (not row['detection'] or not row['fallback']):
            reasons.append('uncontrolled_' + str(index))
    return {'status':'REVIEW_READY' if rows and not reasons else 'PARTIAL','reasons':tuple(reasons)}""",
    (4, 8): """def d04_u08_evidence_ladder(current_level, requested_level, reports):
    order = ('OFFLINE','REPLAY','SIMULATION','SHADOW','CONSTRAINED_REAL')
    if current_level not in order or requested_level not in order:
        return {'status':'INVALID_LEVEL','next':current_level}
    if order.index(requested_level) != order.index(current_level) + 1:
        return {'status':'NO_SKIP','next':current_level}
    required = current_level + '_REPORT'
    if reports.get(required) != 'PASSED':
        return {'status':'EVIDENCE_PENDING','next':current_level}
    return {'status':'NEXT_LEVEL_ELIGIBLE','next':requested_level}""",
    (4, 9): """def d04_u09_retest(previous, current):
    reasons = []
    if previous['track'] != current['track'] or previous['question_set_id'] == current['question_set_id']:
        reasons.append('track_or_questions_not_changed')
    if current['attempt_number'] != previous['attempt_number'] + 1:
        reasons.append('attempt_sequence')
    improved = tuple(name for name in previous['scores'] if current['scores'][name] > previous['scores'][name])
    blockers = tuple(name for name in ('correctness','evidence','honest_boundary') if current['scores'][name] < 3)
    if not improved or blockers or not previous['action_items']:
        reasons.append('not_improved_or_blocked')
    return {'status':'PASSED' if not reasons else 'PARTIAL','improved':improved,'blockers':blockers,'reasons':tuple(reasons)}""",
    (4, 10): """def d04_u10_local_vlm_item(item, phase5_report, exercise_report, boundary_report, actual_hashes):
    reasons = []
    if not isinstance(item,dict) or set(item) != {'name','status','evidence_level','evidence','detail'} or item.get('name') != 'vlm_vla_boundary_and_phase5_link':
        reasons.append('gate_item_exact_5')
    elif item['status'] != 'PASSED' or item['evidence_level'] not in {'E1','E2','E3','E4','E5'} or not item['evidence']:
        reasons.append('status_level_or_evidence')
    else:
        for reference in item['evidence']:
            if not isinstance(reference,dict) or set(reference) != {'path','sha256'} or actual_hashes.get(reference.get('path')) != reference.get('sha256'):
                reasons.append('gate_reference_unverified')
    for name, report in (('phase5',phase5_report),('exercise',exercise_report),('boundary',boundary_report)):
        if set(report) != {'status','artifact_ids','evidence_results'} or report.get('status') != 'PASSED' or not report.get('artifact_ids'):
            reasons.append(name + '_child_shape')
        elif not report['evidence_results'] or any(value != 'ok' for value in report['evidence_results'].values()):
            reasons.append(name + '_child_evidence')
    return {'evaluator':'LOCAL_VLM_VLA_ITEM','status':'PASSED' if not reasons else 'PARTIAL','reasons':tuple(reasons),'w15_gate_decided':False}""",
})

ANCHORS.update({
    (5, 1): """def d05_u01_attempt_source(prompt_id, source_kind, evidence_level, references, actual_hashes, evidence_root_prefix):
    reasons = []
    if prompt_id not in {'SD-01','SD-02'}:
        reasons.append('invalid_prompt')
    if source_kind != 'LEARNER_RECORDING' or evidence_level not in {'E2','E3','E4','E5'}:
        reasons.append('learner_subject_or_level')
    if not isinstance(references,list) or len(references) != 3:
        reasons.append('exact_three_references')
    else:
        for reference in references:
            path = reference.get('path','') if isinstance(reference,dict) else ''
            inside = path.startswith(evidence_root_prefix.rstrip('/') + '/') and '..' not in path.split('/')
            if not inside or set(reference) != {'path','sha256'} or actual_hashes.get(path) != reference.get('sha256'):
                reasons.append('reference_outside_root_or_hash')
    return {'status':'LEARNER_SOURCE_VERIFIED' if not reasons else 'PARTIAL','learner_attempt':not reasons,'prompt_id':prompt_id,'reasons':tuple(reasons)}""",
    (5, 2): """def d05_u02_question_bank(bank):
    if set(bank) != {'bank_id','version','reviewed_at','cards'}:
        return {'status':'INVALID','reason':'bank_exact_4'}
    ids = []
    counts = {'PYTHON_AGENT':0,'CPP_ROS2':0,'SENSOR_INDUSTRIAL':0,'VLM_VLA':0,'SYSTEM_DESIGN':0,'BEHAVIORAL':0}
    exact_card = {'question_id','track','difficulty','prompt','time_limit_seconds','answer_anchor','follow_ups','failure_signals','evidence_task'}
    for card in bank['cards']:
        if set(card) != exact_card or card['track'] not in counts:
            return {'status':'INVALID','reason':'card_exact_9'}
        ids.append(card['question_id'])
        counts[card['track']] += 1
    minimums = {'PYTHON_AGENT':6,'CPP_ROS2':6,'SENSOR_INDUSTRIAL':5,'VLM_VLA':5,'SYSTEM_DESIGN':2,'BEHAVIORAL':5}
    gaps = tuple(name for name in counts if counts[name] < minimums[name])
    return {'status':'VALID' if len(ids)==len(set(ids)) and not gaps else 'INVALID','counts':counts,'gaps':gaps}""",
    (5, 3): """def d05_u03_timebox(start_seconds, checkpoints, completed_seconds):
    expected = {'requirements':600,'contracts_architecture':1500,'failures_security':2400,'tradeoffs_close':3300}
    reasons = []
    for name,latest in expected.items():
        if name not in checkpoints or checkpoints[name] - start_seconds > latest:
            reasons.append(name)
    duration = completed_seconds - start_seconds
    if not 2100 <= duration <= 3300:
        reasons.append('duration_35_to_55_minutes')
    return {'status':'ON_TIME' if not reasons else 'PARTIAL','duration_seconds':duration,'reasons':tuple(reasons)}""",
    (5, 4): """def d05_u04_design_attempt(row, duration_seconds, actual_hashes, evidence_root_prefix):
    expected = {'attempt_id','prompt_id','started_at','completed_at','sections','diagram','transcript','scorecard','evidence_level','source_kind'}
    sections = {'requirements','api_and_data_contracts','architecture','failure_handling','security_and_it_ot','observability','trade_offs','honest_boundaries'}
    reasons = []
    if not isinstance(row,dict) or set(row) != expected:
        reasons.append('system_design_exact_10')
    else:
        if set(row['sections']) != sections:
            reasons.append('sections_exact_8')
        if row['source_kind'] != 'LEARNER_RECORDING' or row['evidence_level'] not in {'E2','E3','E4','E5'}:
            reasons.append('learner_subject_or_level')
        if isinstance(duration_seconds,bool) or not isinstance(duration_seconds,int) or not 2100 <= duration_seconds <= 3300:
            reasons.append('duration_35_to_55_minutes')
        for field in ('diagram','transcript','scorecard'):
            reference = row[field]
            path = reference.get('path','') if isinstance(reference,dict) else ''
            inside = path.startswith(evidence_root_prefix.rstrip('/') + '/') and '..' not in path.split('/')
            if not inside or set(reference) != {'path','sha256'} or actual_hashes.get(path) != reference.get('sha256'):
                reasons.append(field + '_reference_unverified')
    return {'status':'SCHEMA_AND_FILES_OK' if not reasons else 'PARTIAL','reasons':tuple(reasons)}""",
    (5, 5): """def d05_u05_design_score(sections, scores):
    section_names = {'requirements','api_and_data_contracts','architecture','failure_handling','security_and_it_ot','observability','trade_offs','honest_boundaries'}
    score_names = {'correctness','evidence','trade_off','failure_handling','honest_boundary','english_clarity','time_control'}
    if set(sections) != section_names or set(scores) != score_names:
        return {'status':'INVALID','average':None,'blockers':('exact_keys',)}
    finite = all(isinstance(value,(int,float)) and not isinstance(value,bool) and value == value and abs(value) != float('inf') and 0 <= value <= 5 for value in scores.values())
    if not finite:
        return {'status':'INVALID','average':None,'blockers':('finite_range',)}
    average = sum(scores.values())/len(scores)
    blockers = tuple(name for name in ('correctness','evidence','honest_boundary') if scores[name] < 3)
    return {'status':'PASSED' if average >= 3.5 and not blockers else 'PARTIAL','average':average,'blockers':blockers}""",
    (5, 6): """def d05_u06_sd01_contract(task, command, edge_adapter, operator):
    required_task = {'task_id','request_id','payload_sha256','deadline','state'}
    required_command = {'command_id','task_id','fencing_token','operation','issued_at'}
    reasons = []
    if set(task) != required_task:
        reasons.append('task_contract')
    if set(command) != required_command or command.get('task_id') != task.get('task_id'):
        reasons.append('command_identity')
    if not edge_adapter or not operator:
        reasons.append('edge_or_operator_missing')
    return {'status':'DESIGN_CONTRACT_READY' if not reasons else 'PARTIAL','reasons':tuple(reasons)}""",
    (5, 7): """def d05_u07_fencing(current_owner, lease_valid, presented_token, latest_token, outcome):
    if current_owner is None or lease_valid is not True:
        return {'status':'NO_OWNER','dispatch':False}
    if presented_token != latest_token:
        return {'status':'STALE_OWNER_FENCED','dispatch':False}
    if outcome == 'UNKNOWN':
        return {'status':'RECONCILE','dispatch':False}
    if outcome != 'READY':
        return {'status':'BLOCKED','dispatch':False}
    return {'status':'DISPATCH_ELIGIBLE','dispatch':True,'owner':current_owner}""",
    (5, 8): """def d05_u08_sd02_vlm(result, maximum_age_ms, hitl, requested_effect):
    expected = {'label','confidence','age_ms','model_id','schema_version'}
    reasons = []
    if set(result) != expected:
        reasons.append('schema')
    elif result['age_ms'] < 0 or result['age_ms'] > maximum_age_ms:
        reasons.append('stale')
    if requested_effect in {'PLC_WRITE','ROBOT_MOTION'}:
        reasons.append('direct_actuation_forbidden')
    if hitl not in {'APPROVED_RECORD','REJECTED','PENDING'}:
        reasons.append('hitl')
    return {'status':'RECORD_ONLY' if not reasons and hitl=='APPROVED_RECORD' else 'HOLD','reasons':tuple(reasons)}""",
    (5, 9): """def d05_u09_release_plan(it_boundary, ot_boundary, fallback, canary, drift):
    parts = {'it_boundary':it_boundary,'ot_boundary':ot_boundary,'fallback':fallback,'canary':canary,'drift':drift}
    missing = tuple(name for name,value in parts.items() if not value)
    if missing:
        return {'status':'PARTIAL','missing':missing,'rollout':'NONE'}
    if fallback.get('tested') is not True or canary.get('rollback_threshold') is None or drift.get('window') is None:
        return {'status':'PARTIAL','missing':('operational_detail',),'rollout':'NONE'}
    return {'status':'REVIEW_READY','missing':(),'rollout':'CANARY_ONLY'}""",
    (5, 10): """def d05_u10_two_designs(attempts, reports, durations_seconds, actual_hashes, evidence_root_prefix):
    attempt_fields = {'attempt_id','prompt_id','started_at','completed_at','sections','diagram','transcript','scorecard','evidence_level','source_kind'}
    report_fields = {'attempt_id','status','evidence_results','gaps'}
    reasons = []
    by_prompt = {row.get('prompt_id'):row for row in attempts if isinstance(row,dict)}
    if len(attempts) != 2 or len(by_prompt) != 2 or set(by_prompt) != {'SD-01','SD-02'}:
        reasons.append('exact_unique_two_prompts')
    report_by_id = {row.get('attempt_id'):row for row in reports if isinstance(row,dict)}
    used_paths = set()
    for prompt in ('SD-01','SD-02'):
        attempt = by_prompt.get(prompt,{})
        attempt_id = attempt.get('attempt_id')
        report = report_by_id.get(attempt_id,{})
        if set(attempt) != attempt_fields or attempt.get('source_kind') != 'LEARNER_RECORDING' or attempt.get('evidence_level') not in {'E2','E3','E4','E5'}:
            reasons.append(prompt + '_attempt_exact_10')
            continue
        if not 2100 <= durations_seconds.get(attempt_id,-1) <= 3300:
            reasons.append(prompt + '_duration')
        for field in ('diagram','transcript','scorecard'):
            reference = attempt[field]
            path = reference.get('path','') if isinstance(reference,dict) else ''
            inside = path.startswith(evidence_root_prefix.rstrip('/') + '/') and '..' not in path.split('/')
            if not inside or set(reference) != {'path','sha256'} or actual_hashes.get(path) != reference.get('sha256'):
                reasons.append(prompt + '_' + field + '_reference')
            elif reference['path'] in used_paths:
                reasons.append('cross_prompt_file_reuse:' + reference['path'])
            else:
                used_paths.add(reference['path'])
        if set(report) != report_fields or report.get('status') != 'PASSED' or report.get('gaps'):
            reasons.append(prompt + '_report_shape')
        elif set(report['evidence_results']) != {'diagram','transcript','scorecard'} or any(value != 'ok' for value in report['evidence_results'].values()):
            reasons.append(prompt + '_report_evidence')
    return {'evaluator':'LOCAL_TWO_SYSTEM_DESIGNS','status':'PASSED' if not reasons else 'PARTIAL','reasons':tuple(reasons)}""",
})

ANCHORS.update({
    (6, 1): """def d06_u01_session_contract(track, duration_seconds, question_count, source_kind):
    limits = {'TECHNICAL_MIXED':(2700,4500,8),'BEHAVIORAL':(1500,2700,5),'SYSTEM_DESIGN':(2100,3300,1)}
    if track not in limits:
        return {'status':'INVALID_TRACK','source_kind':source_kind}
    lower,upper,minimum = limits[track]
    if source_kind != 'LEARNER_RECORDING':
        return {'status':'FIXTURE_ONLY','source_kind':source_kind}
    valid = lower <= duration_seconds <= upper and question_count >= minimum
    return {'status':'TIME_AND_COUNT_OK' if valid else 'PARTIAL','source_kind':source_kind}""",
    (6, 2): """def d06_u02_interview_attempt(row):
    expected = {'attempt_id','track','question_set_id','question_set_version','attempt_number','started_at','completed_at','scorer','scores','mistakes','action_items','retest_due'}
    score_names = {'correctness','evidence','trade_off','failure_handling','honest_boundary','english_clarity','time_control'}
    if set(row) != expected or set(row.get('scores',{})) != score_names:
        return {'status':'INVALID','reasons':('attempt_exact_12_or_scores',)}
    finite = all(isinstance(value,(int,float)) and not isinstance(value,bool) and value == value and abs(value) != float('inf') and 0 <= value <= 5 for value in row['scores'].values())
    average = sum(row['scores'].values())/7 if finite else None
    blockers = tuple(name for name in ('correctness','evidence','honest_boundary') if finite and row['scores'][name] < 3)
    if row['mistakes'] and not row['action_items']:
        blockers += ('mistakes_without_action',)
    return {'status':'PASSED' if finite and average >= 3.5 and not blockers else 'PARTIAL','average':average,'blockers':blockers}""",
    (6, 3): """def d06_u03_recording(row, timestamp_duration, actual_hashes, evidence_root_prefix):
    expected = {'attempt','question_ids','duration_seconds','recording','transcript','scorecard','corrected_answers','evidence_level','source_kind'}
    reasons = []
    if not isinstance(row,dict) or set(row) != expected:
        reasons.append('recorded_exact_9')
    else:
        if row['source_kind'] != 'LEARNER_RECORDING' or row['evidence_level'] not in {'E2','E3','E4','E5'}:
            reasons.append('learner_source_or_level')
        limits = {'PYTHON_AGENT':(2100,3600,5),'CPP_ROS2':(2100,3600,5),'TECHNICAL_MIXED':(2700,4500,8),'SYSTEM_DESIGN':(2100,3300,1),'BEHAVIORAL':(1500,2700,5)}
        attempt = row['attempt'] if isinstance(row['attempt'],dict) else {}
        track = attempt.get('track')
        lower,upper,minimum = limits.get(track,(-1,-1,999))
        duration = row['duration_seconds']
        if isinstance(duration,bool) or not isinstance(duration,int) or isinstance(timestamp_duration,bool) or not isinstance(timestamp_duration,int) or abs(duration-timestamp_duration) > 5 or not lower <= duration <= upper:
            reasons.append('duration_or_timestamp')
        if len(set(row['question_ids'])) < minimum:
            reasons.append('track_question_minimum')
        for field in ('recording','transcript','scorecard','corrected_answers'):
            reference = row[field]
            path = reference.get('path','') if isinstance(reference,dict) else ''
            inside = path.startswith(evidence_root_prefix.rstrip('/') + '/') and '..' not in path.split('/')
            if not inside or set(reference) != {'path','sha256'} or actual_hashes.get(path) != reference.get('sha256'):
                reasons.append(field + '_reference_unverified')
    return {'status':'PASSED' if not reasons else 'PARTIAL','reasons':tuple(reasons)}""",
    (6, 4): """def d06_u04_mixed_tracks(question_ids, card_tracks):
    required = {'PYTHON_AGENT':2,'CPP_ROS2':2,'SENSOR_INDUSTRIAL':2,'VLM_VLA':2}
    counts = {name:0 for name in required}
    reasons = []
    if len(question_ids) != len(set(question_ids)):
        reasons.append('duplicate_questions')
    for question_id in question_ids:
        track = card_tracks.get(question_id)
        if track in counts:
            counts[track] += 1
        else:
            reasons.append('unknown_or_wrong_track:' + question_id)
    reasons.extend(name + '_quota' for name in required if counts[name] < required[name])
    return {'status':'QUOTA_MET' if not reasons else 'PARTIAL','counts':counts,'reasons':tuple(reasons)}""",
    (6, 5): """def d06_u05_star_fact(row, known_claim_ids, actual_hashes, evidence_root_prefix):
    expected = {'story_id','title','situation','task','actions','result','claim_ids','suitable_questions','evidence','evidence_level','honest_boundary','source_kind'}
    reasons = []
    if not isinstance(row,dict) or set(row) != expected:
        reasons.append('star_exact_12')
    else:
        if len(row['actions']) < 3 or not row['claim_ids'] or not set(row['claim_ids']).issubset(set(known_claim_ids)):
            reasons.append('actions_or_claims')
        if row['source_kind'] != 'LEARNER_RECORDING' or row['evidence_level'] not in {'E1','E2','E3','E4','E5'} or not row['evidence']:
            reasons.append('learner_fact_evidence')
        for reference in row['evidence']:
            path = reference.get('path','') if isinstance(reference,dict) else ''
            inside = path.startswith(evidence_root_prefix.rstrip('/') + '/') and '..' not in path.split('/')
            if not inside or set(reference) != {'path','sha256'} or actual_hashes.get(path) != reference.get('sha256'):
                reasons.append('evidence_reference_unverified')
    return {'status':'FACT_REVIEW_READY' if not reasons else 'PARTIAL','reasons':tuple(reasons)}""",
    (6, 6): """def d06_u06_star_set(facts, required_categories, private_tokens):
    reasons = []
    by_category = {}
    story_ids = []
    for fact in facts:
        story_ids.append(fact['story_id'])
        for category in fact['suitable_questions']:
            by_category.setdefault(category,[]).append(fact['story_id'])
        combined = ' '.join((fact['situation'],fact['task'],*fact['actions'],fact['result']))
        if any(token in combined for token in private_tokens):
            reasons.append('privacy:' + fact['story_id'])
    if len(story_ids) != len(set(story_ids)):
        reasons.append('duplicate_story_id')
    reasons.extend('missing:' + category for category in required_categories if category not in by_category)
    return {'status':'SET_READY' if not reasons else 'PARTIAL','coverage':by_category,'reasons':tuple(reasons)}""",
    (6, 7): """def d06_u07_behavioral(duration_seconds, question_ids, transcript_claims, star_claims):
    reasons = []
    if not 1500 <= duration_seconds <= 2700:
        reasons.append('duration_25_to_45_minutes')
    if len(set(question_ids)) < 5:
        reasons.append('five_unique_questions')
    for claim_id,value in transcript_claims.items():
        if claim_id not in star_claims or star_claims[claim_id] != value:
            reasons.append('claim_drift:' + claim_id)
    return {'status':'CONSISTENT' if not reasons else 'PARTIAL','reasons':tuple(reasons)}""",
    (6, 8): """def d06_u08_motivation(siemens_answer, robotics_answer, job_facts, placeholders):
    reasons = []
    if any(token in siemens_answer or token in robotics_answer for token in placeholders):
        reasons.append('placeholder_remaining')
    for fact in job_facts:
        if fact not in siemens_answer and fact not in robotics_answer:
            reasons.append('unsupported_or_unused_fact:' + fact)
    if siemens_answer == robotics_answer:
        reasons.append('variants_not_tailored')
    return {'status':'REVIEW_READY' if not reasons else 'PARTIAL','reasons':tuple(reasons)}""",
    (6, 9): """def d06_u09_changed_improved(previous, current):
    reasons = []
    if previous['question_set_id'] == current['question_set_id'] or set(previous['question_ids']) == set(current['question_ids']):
        reasons.append('question_set_not_changed')
    if current['attempt_number'] != previous['attempt_number'] + 1 or not previous['action_items']:
        reasons.append('sequence_or_action')
    improved = tuple(name for name in previous['scores'] if current['scores'][name] > previous['scores'][name])
    blockers = tuple(name for name in ('correctness','evidence','honest_boundary') if current['scores'][name] < 3)
    if not improved or blockers:
        reasons.append('not_improved_or_blocked')
    return {'status':'PASSED' if not reasons else 'PARTIAL','improved':improved,'blockers':blockers,'reasons':tuple(reasons)}""",
    (6, 10): """def d06_u10_local_behavioral(behavioral_artifact, behavioral_report, star_facts, star_reports, retest_report, honest_scope, actual_hashes, evidence_root_prefix):
    reasons = []
    artifact_fields = {'attempt','question_ids','duration_seconds','recording','transcript','scorecard','corrected_answers','evidence_level','source_kind'}
    if not isinstance(behavioral_artifact,dict) or set(behavioral_artifact) != artifact_fields or behavioral_artifact.get('source_kind') != 'LEARNER_RECORDING':
        reasons.append('behavioral_artifact_exact_9')
    else:
        attempt = behavioral_artifact['attempt'] if isinstance(behavioral_artifact['attempt'],dict) else {}
        duration = behavioral_artifact['duration_seconds']
        if attempt.get('track') != 'BEHAVIORAL' or isinstance(duration,bool) or not isinstance(duration,int) or not 1500 <= duration <= 2700 or len(set(behavioral_artifact['question_ids'])) < 5:
            reasons.append('behavioral_track_duration_or_count')
        for field in ('recording','transcript','scorecard','corrected_answers'):
            reference = behavioral_artifact[field]
            path = reference.get('path','') if isinstance(reference,dict) else ''
            inside = path.startswith(evidence_root_prefix.rstrip('/') + '/') and '..' not in path.split('/')
            if not inside or set(reference) != {'path','sha256'} or actual_hashes.get(path) != reference.get('sha256'):
                reasons.append('behavioral_' + field + '_reference')
    if set(behavioral_report) != {'attempt_id','status','average','evidence_results','gaps'} or behavioral_report.get('status') != 'PASSED' or behavioral_report.get('gaps'):
        reasons.append('behavioral_report_mismatch')
    star_by_id = {fact.get('story_id'):fact for fact in star_facts if isinstance(fact,dict)}
    report_by_id = {report.get('story_id'):report for report in star_reports if isinstance(report,dict)}
    if len(star_facts) < 5 or len(star_by_id) != len(star_facts) or set(report_by_id) != set(star_by_id):
        reasons.append('five_unique_star_facts')
    for story_id,fact in star_by_id.items():
        if fact.get('source_kind') != 'LEARNER_RECORDING' or not fact.get('evidence'):
            reasons.append('star_subject:' + str(story_id))
            continue
        for reference in fact['evidence']:
            path = reference.get('path','') if isinstance(reference,dict) else ''
            inside = path.startswith(evidence_root_prefix.rstrip('/') + '/') and '..' not in path.split('/')
            if not inside or set(reference) != {'path','sha256'} or actual_hashes.get(path) != reference.get('sha256'):
                reasons.append('star_reference:' + str(story_id))
        report = report_by_id.get(story_id,{})
        if set(report) != {'story_id','status','evidence_results','gaps'} or report.get('status') != 'PASSED' or report.get('gaps'):
            reasons.append('star_report:' + str(story_id))
    retest_fields = {'status','previous_attempt_id','current_attempt_id','improved_categories','unresolved_blockers','previous_actions_recorded'}
    if set(retest_report) != retest_fields or retest_report.get('status') != 'PASSED' or retest_report.get('previous_attempt_id') == retest_report.get('current_attempt_id') or not retest_report.get('improved_categories') or retest_report.get('unresolved_blockers') or retest_report.get('previous_actions_recorded') is not True:
        reasons.append('changed_improved_retest')
    scope_path = honest_scope.get('path','') if isinstance(honest_scope,dict) else ''
    scope_inside = scope_path.startswith(evidence_root_prefix.rstrip('/') + '/') and '..' not in scope_path.split('/')
    if not scope_inside or set(honest_scope) != {'text','path','sha256'} or actual_hashes.get(scope_path) != honest_scope.get('sha256') or 'production robot expert' in honest_scope.get('text','').casefold():
        reasons.append('honest_scope_reference')
    return {'evaluator':'LOCAL_BEHAVIORAL_RETEST','status':'PASSED' if not reasons else 'PARTIAL','reasons':tuple(reasons),'w15_gate_decided':False}""",
})

ANCHORS.update({
    (7, 1): """def d07_u01_current_state(reference_tests, static_errors, learner_artifacts, fixture_passed):
    if reference_tests != (107,107) or static_errors != 0:
        return {'reference':'RED','learner':'NOT_INFERRED','w15_fixture':fixture_passed}
    learner = 'PRESENT_FOR_REVIEW' if learner_artifacts else 'NOT_EXECUTED'
    return {'reference':'GREEN_R_WITH_M_E1_SCOPE','learner':learner,'w15_fixture':fixture_passed}""",
    (7, 2): """def d07_u02_python_review(source, test_raw, recording, unknown_cases, actual_hashes, evidence_root_prefix):
    expected = {'path','sha256','command','exit_code','subject'}
    reasons = []
    for name,row in (('source',source),('test_raw',test_raw),('recording',recording)):
        path = row.get('path','') if isinstance(row,dict) else ''
        inside = path.startswith(evidence_root_prefix.rstrip('/') + '/') and '..' not in path.split('/')
        if not inside or set(row) != expected or row['subject'] != 'LEARNER' or row['exit_code'] != 0 or actual_hashes.get(path) != row['sha256']:
            reasons.append(name + '_unverified')
    if not unknown_cases or any(set(case) != {'request_id','next','dependency_calls','raw_path','raw_sha256'} or case['next'] != 'RECONCILE' or not case['raw_path'].startswith(evidence_root_prefix.rstrip('/') + '/') or '..' in case['raw_path'].split('/') or actual_hashes.get(case['raw_path']) != case['raw_sha256'] for case in unknown_cases):
        reasons.append('unknown_semantics_or_raw')
    return {'status':'PASSED' if not reasons else 'PARTIAL','reasons':tuple(reasons)}""",
    (7, 3): """def d07_u03_cpp_ros_review(cpp_report, ros_report, claimed_level, actual_hashes, evidence_root_prefix):
    expected = {'command','exit_code','raw','source','environment_kind','subject'}
    reasons = []
    for name,report in (('cpp',cpp_report),('ros',ros_report)):
        if not isinstance(report,dict) or set(report) != expected or report['subject'] != 'LEARNER' or report['exit_code'] != 0:
            reasons.append(name + '_shape_subject_or_exit')
            continue
        for role in ('raw','source'):
            reference = report[role]
            path = reference.get('path','') if isinstance(reference,dict) else ''
            inside = path.startswith(evidence_root_prefix.rstrip('/') + '/') and '..' not in path.split('/')
            if not inside or set(reference) != {'path','sha256'} or actual_hashes.get(path) != reference.get('sha256'):
                reasons.append(name + '_' + role + '_reference')
    if claimed_level not in {'E2','E3','E4','E5'}:
        reasons.append('minimum_E2')
    if claimed_level in {'E4','E5'} and ros_report.get('environment_kind') not in {'REAL_SENSOR','REAL_ROBOT'}:
        reasons.append('level_environment_mismatch')
    return {'status':'PASSED' if not reasons else 'PARTIAL','reasons':tuple(reasons)}""",
    (7, 4): """def d07_u04_industrial_review(scenarios, expected_ids, actual_hashes, evidence_root_prefix):
    reasons = []
    by_id = {row.get('scenario_id'):row for row in scenarios if isinstance(row,dict)}
    if len(scenarios) != len(by_id) or set(by_id) != set(expected_ids):
        reasons.append('scenario_identity')
    for scenario_id in expected_ids:
        row = by_id.get(scenario_id,{})
        if set(row) != {'scenario_id','observation','hypothesis','next_check','fix','rerun','raw'} or row.get('rerun') != 'PASSED_AFTER_FIX':
            reasons.append(scenario_id + '_shape_or_rerun')
            continue
        reference = row['raw']
        path = reference.get('path','') if isinstance(reference,dict) else ''
        inside = path.startswith(evidence_root_prefix.rstrip('/') + '/') and '..' not in path.split('/')
        if not inside or set(reference) != {'path','sha256'} or actual_hashes.get(path) != reference.get('sha256'):
            reasons.append(scenario_id + '_raw_reference')
    return {'status':'PASSED' if not reasons else 'PARTIAL','reasons':tuple(reasons)}""",
    (7, 5): """def d07_u05_vlm_review(boundary, phase5_link, ladder, runtime_claim):
    reasons = []
    if boundary.get('robot_dispatches') != 0 or boundary.get('status') != 'PASSED':
        reasons.append('visual_boundary')
    if phase5_link.get('status') != 'PASSED' or phase5_link.get('gate_b') != 'PENDING_0_OF_12':
        reasons.append('phase5_link')
    if ladder.get('highest_verified') not in {'OFFLINE','REPLAY','SIMULATION','SHADOW','CONSTRAINED_REAL'}:
        reasons.append('evidence_ladder')
    if runtime_claim not in {'PENDING','VERIFIED_WITH_RAW'}:
        reasons.append('runtime_claim_shape')
    return {'status':'PASSED' if not reasons else 'PARTIAL','reasons':tuple(reasons)}""",
    (7, 6): """def d07_u06_design_pair(pair_evaluator, pair_inputs):
    reasons = []
    if not callable(pair_evaluator) or not isinstance(pair_inputs,dict) or set(pair_inputs) != {'args','kwargs'}:
        reasons.append('pair_evaluator_contract')
        result = {}
    else:
        try:
            result = pair_evaluator(*tuple(pair_inputs['args']),**dict(pair_inputs['kwargs']))
        except Exception:
            result = {'status':'ERROR'}
    if set(result) != {'evaluator','status','reasons'} or result.get('evaluator') != 'LOCAL_TWO_SYSTEM_DESIGNS' or result.get('status') != 'PASSED' or result.get('reasons'):
        reasons.append('pair_rerun_failed')
    return {'status':'PASSED' if not reasons else 'PARTIAL','reasons':tuple(reasons)}""",    (7, 7): """def d07_u07_behavioral_review(child_evaluators, child_inputs):
    expected = {'star_set','technical_mixed','behavioral_mock','changed_retest'}
    reasons = []
    if set(child_evaluators) != expected or set(child_inputs) != expected:
        return {'status':'PARTIAL','reasons':('child_mapping',)}
    for name in sorted(expected):
        evaluator = child_evaluators[name]
        spec = child_inputs[name]
        if not callable(evaluator) or not isinstance(spec,dict) or set(spec) != {'args','kwargs'}:
            reasons.append(name + '_call_contract')
            continue
        try:
            result = evaluator(*tuple(spec['args']),**dict(spec['kwargs']))
        except Exception:
            result = {'status':'ERROR'}
        if result.get('status') != 'PASSED' or result.get('reasons') or result.get('gaps'):
            reasons.append(name + '_rerun_failed')
        if name == 'changed_retest' and not (result.get('improved') or result.get('improved_categories')):
            reasons.append('retest_not_improved')
    return {'status':'PASSED' if not reasons else 'PARTIAL','reasons':tuple(reasons)}""",    (7, 8): """def d07_u08_readonly_w15_gate(items, requirements, actual_hashes, evidence_root_prefix, child_evaluators, child_inputs, report, bundle):
    rows = tuple(items)
    expected_requirements = {'python_agent_timed_mock':'E2','cpp_ros2_runnable_and_cli_evidence':'E2','sensor_industrial_scenario_set':'E1','vlm_vla_boundary_and_phase5_link':'E1','two_system_design_attempts':'E2','behavioral_star_and_mock':'E2','retest_and_honest_scope':'E2'}
    expected_item_fields = {'name','status','evidence_level','evidence','detail'}
    level_order = {'E0':0,'E1':1,'E2':2,'E3':3,'E4':4,'E5':5}
    reasons = []
    child_names = set(child_evaluators) if isinstance(child_evaluators,dict) else set()
    input_names = set(child_inputs) if isinstance(child_inputs,dict) else set()
    if requirements != expected_requirements or not isinstance(actual_hashes,dict) or not isinstance(evidence_root_prefix,str) or not evidence_root_prefix or child_names != set(expected_requirements) or input_names != set(expected_requirements):
        reasons.append('frozen_requirements_or_child_mapping')
    names = [row.get('name') if isinstance(row,dict) else None for row in rows]
    if len(rows) != 7 or len(names) != len(set(names)) or set(names) != set(expected_requirements):
        reasons.append('exact_unique_seven_items')
    verified_names = set()
    path_owners = {}
    for row in rows:
        if not isinstance(row,dict) or set(row) != expected_item_fields or row.get('name') not in expected_requirements:
            reasons.append('item_shape_or_name')
            continue
        name = row['name']
        row_valid = True
        if row['status'] != 'PASSED' or level_order.get(row['evidence_level'],-1) < level_order[expected_requirements[name]]:
            reasons.append('status_or_level:' + name)
            row_valid = False
        spec = child_inputs.get(name)
        evaluator = child_evaluators.get(name)
        if not callable(evaluator) or not isinstance(spec,dict) or set(spec) != {'args','kwargs'}:
            reasons.append('child_call_contract:' + name)
            row_valid = False
        else:
            try:
                child = evaluator(*tuple(spec['args']),**dict(spec['kwargs']))
            except Exception:
                child = {'status':'ERROR'}
            if not isinstance(child,dict) or child.get('status') != 'PASSED' or child.get('gaps'):
                reasons.append('child_rerun_failed:' + name)
                row_valid = False
        if not isinstance(row['evidence'],list) or not row['evidence']:
            reasons.append('evidence_missing:' + name)
            row_valid = False
        else:
            for reference in row['evidence']:
                path = reference.get('path','') if isinstance(reference,dict) else ''
                inside = path.startswith(evidence_root_prefix.rstrip('/') + '/') and '..' not in path.split('/')
                if not inside or set(reference) != {'path','sha256'} or actual_hashes.get(path) != reference.get('sha256'):
                    reasons.append('reference_unverified:' + name)
                    row_valid = False
                    continue
                owner = path_owners.get(path)
                if owner is not None and owner != name:
                    reasons.append('generic_evidence_reused:' + path)
                    row_valid = False
                path_owners[path] = name
        if row_valid:
            verified_names.add(name)
    expected_report_fields = {'schema_version','gate','status','passed','total','items','gaps'}
    report_items = report.get('items',[]) if isinstance(report,dict) else []
    report_by_name = {entry.get('name'):entry for entry in report_items if isinstance(entry,dict)}
    if not isinstance(report,dict) or set(report) != expected_report_fields or report.get('gate') != 'PHASE6_W15_INTERVIEW' or report.get('total') != 7:
        reasons.append('report_shape')
    if len(report_items) != 7 or len(report_by_name) != 7 or set(report_by_name) != set(expected_requirements):
        reasons.append('report_exact_unique_items')
    item_by_name = {row.get('name'):row for row in rows if isinstance(row,dict)}
    for name,entry in report_by_name.items():
        results = entry.get('evidence_results',[])
        expected_paths = {reference['path'] for reference in item_by_name.get(name,{}).get('evidence',[]) if isinstance(reference,dict) and 'path' in reference}
        result_paths = {result.get('path') for result in results if isinstance(result,dict)}
        if entry.get('status') != 'PASSED' or not results or result_paths != expected_paths:
            reasons.append('report_item_mismatch:' + name)
        elif any(set(result) != {'path','result'} or result['result'] != 'ok' for result in results):
            reasons.append('report_item_reference:' + name)
    report_gaps = report.get('gaps') if isinstance(report,dict) else ('invalid_report',)
    expected_status = 'PASSED' if len(verified_names) == 7 and not report_gaps else 'PARTIAL'
    if not isinstance(report,dict) or report.get('passed') != len(verified_names) or report.get('status') != expected_status:
        reasons.append('report_not_recomputed')
    if not isinstance(bundle,dict) or set(bundle) != {'report','items','honest_scope'}:
        reasons.append('bundle_exact_three')
    else:
        for role,reference in bundle.items():
            path = reference.get('path','') if isinstance(reference,dict) else ''
            inside = path.startswith(evidence_root_prefix.rstrip('/') + '/') and '..' not in path.split('/')
            if not inside or set(reference) != {'path','sha256'} or actual_hashes.get(path) != reference.get('sha256'):
                reasons.append('bundle_reference:' + role)
    return {'review':'READ_ONLY_W15_GATE','status':'PASSED' if not reasons else 'PARTIAL_OR_INVALID','verified':tuple(sorted(verified_names)),'reasons':tuple(reasons)}""",    (7, 9): """def d07_u09_w16_entry(w15_report, gate_c_report, open_gaps):
    reasons = []
    if w15_report.get('status') != 'PASSED' or w15_report.get('passed') != 7:
        reasons.append('w15_not_passed')
    if gate_c_report.get('status') != 'PASSED' or gate_c_report.get('passed') != 12:
        reasons.append('gate_c_not_passed')
    if open_gaps:
        reasons.append('open_gaps_remain')
    return {'schedule':'ENTER_W16' if not reasons else 'ENTER_WITH_BLOCKERS','gates_auto_upgraded':False,'reasons':tuple(reasons)}""",
    (7, 10): """def d07_u10_next_action(gaps, elapsed_minutes, weekly_report):
    if elapsed_minutes >= 90:
        return {'status':'STOP_AND_REST','next_action':None,'weekly_report':weekly_report}
    if not gaps:
        return {'status':'NO_REMEDIATION','next_action':None,'weekly_report':weekly_report}
    required = {'id','severity','owner','date','next_action'}
    valid = [gap for gap in gaps if set(gap) == required]
    if len(valid) != len(gaps):
        return {'status':'INVALID_GAP_ROWS','next_action':None,'weekly_report':weekly_report}
    chosen = sorted(valid,key=lambda gap:(gap['severity'],gap['id']))[0]
    return {'status':'ONE_FUTURE_ACTION','next_action':chosen,'weekly_report':weekly_report}""",
})



# Non-author cross-review overrides. Files live in the shared review root so the
# original author generator remains readable while corrected contracts win last.
for _override_name in (
    "w15_cross_overrides.py",
    "w15_cross_overrides_2.py",
    "w15_cross_overrides_3.py",
    "w15_cross_overrides_4.py",
    "w15_cross_overrides_5.py",
    "w15_cross_overrides_6.py",
):
    _override_namespace = {}
    _override_path = ROOT / _override_name
    exec(compile(_override_path.read_text(encoding="utf-8"), str(_override_path), "exec"), _override_namespace)
    _override_namespace["apply"](ANCHORS)

def code(day: int, number: int) -> list[str]:
    return ANCHORS[(day, number)].splitlines()


def why(line: str, unit: Unit) -> tuple[str, str]:
    stripped = line.strip()
    if stripped.startswith('def '):
        return (f"把“{unit.title}”压成显式输入与可断言输出。", "若依赖全局状态，学习者无法说明调用边界，也无法复现失败。")
    if stripped.startswith('if ') or stripped.startswith('elif '):
        return (f"在副作用前执行fail-closed守卫，阻断“{unit.risk}”。", "删除或后移会让缺字段、错等级或旧状态先进入下一层。")
    if stripped.startswith('for '):
        return ("逐项核验而不是相信集合摘要或旧PASSED。", "只抽查一项会漏掉重复、缺项、配额或某个文件hash失败。")
    if stripped.startswith('return '):
        return ("返回具名状态和原因，保留PASSED、PARTIAL、INVALID与P/N差异。", "若只返回布尔值，会吞掉失败原因并诱发Gate自证。")
    if stripped.startswith('raise '):
        return ("对不可恢复的本地合同错误立即停止。", "继续运行会把坏输入变成更难定位的下游错误。")
    if any(token in stripped for token in ('expected', 'required', 'limits', 'minimums', 'score_names', 'sections')):
        return ("冻结exact字段、时长、配额或最低等级。", "宽松包含判断会接受多字段、少字段、错误题量或证据降级。")
    if 'reasons' in stripped or 'blockers' in stripped or 'gaps' in stripped:
        return ("累积具名缺口，让复测只修真正的红项。", "压成一个False会丢失owner、下一步和changed+improved依据。")
    return ("保存本单元的中间身份、计数、时间或证据结果。", f"删掉或换序会使“{unit.slogan}”无法由raw复算。")


COLORS = (
    ('#E6F1FB','#185FA5','#0C447C'),
    ('#EAF3DE','#3B6D11','#27500A'),
    ('#FAEEDA','#BA7517','#633806'),
    ('#EEEDFE','#534AB7','#3C3489'),
)


def box(x: int, y: int, w: int, h: int, label: str, color_index: int, subtitle: str) -> list[str]:
    bg, stroke, ink = COLORS[color_index % 4]
    return [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{bg}" stroke="{stroke}" stroke-width="0.7"/>',
        f'<text x="{x+w/2:g}" y="{y+24}" text-anchor="middle" font-size="10" font-weight="500" fill="{ink}">{escape(label)}</text>',
        f'<text x="{x+w/2:g}" y="{y+45}" text-anchor="middle" font-size="10" fill="{stroke}">{escape(subtitle)}</text>',
    ]


def arrow(x1: int, y1: int, x2: int, y2: int, marker: str) -> str:
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#888780" stroke-width="1.4" marker-end="url(#{marker})"/>'


def svg(day: int, number: int, unit: Unit) -> str:
    marker = f'w15-{day}-{number}-arrow'
    relationship = {
        'flow':'按真实处理顺序从左向右推进',
        'timeline':'按真实时间顺序从左向右推进',
        'cycle':'部署反馈回到下一版数据，只表示生命周期闭环',
        'compare':'四项并列比较，不表示先后关系',
        'matrix':'四项是同一审查矩阵的并列维度',
        'decision':'先检查输入，再按条件进入不同结论',
        'state':'状态只能沿合法条件迁移',
        'gate':'三类独立证据汇入同一门禁结论',
        'stack':'四层按职责上下分层，不表示调用必然成功',
        'ladder':'证据等级只能逐级提升，禁止跳级',
    }[unit.viz]
    z = [
        '<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">',
        f'<title>{escape(unit.title)}</title>',
        f'<desc>{escape(unit.title)}：{escape(unit.slogan)}；图中关系：{escape(relationship)}</desc>',
        f'<defs><marker id="{marker}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>',
        f'<text x="34" y="27" font-size="14" font-weight="500" fill="#2C2C2A">W15-D{day:02d} 单元{number}：{escape(unit.labels[0])}</text>',
    ]
    if unit.viz in {'compare','matrix','stack'}:
        z = [line for line in z if '<defs>' not in line]
    labels = unit.labels
    if unit.viz in {'flow','timeline','cycle','ladder'}:
        xs = (34,198,362,526)
        subtitles = ('起点','第二步','第三步','受控结论') if unit.viz != 'ladder' else ('当前证据','下一等级','再下一等级','最高受控级')
        for index,(x,label) in enumerate(zip(xs,labels)):
            z.extend(box(x,54,120,66,label,index,subtitles[index]))
            if index < 3:
                z.append(arrow(x+124,87,xs[index+1]-6,87,marker))
        if unit.viz == 'cycle':
            z += ['<path d="M586 124 C586 145 94 145 94 124" fill="none" stroke="#888780" stroke-width="1.2"/>', '<text x="340" y="143" text-anchor="middle" font-size="10" fill="#5F5E5A">反馈进入下一版本，不回写历史版本</text>']
    elif unit.viz in {'compare','matrix'}:
        positions = ((46,48),(358,48),(46,126),(358,126))
        subtitles = ('对照项一','对照项二','对照项三','对照项四') if unit.viz == 'compare' else ('审查维度一','审查维度二','审查维度三','审查维度四')
        for index,((x,y),label) in enumerate(zip(positions,labels)):
            z.extend(box(x,y,276,62,label,index,subtitles[index]))
    elif unit.viz in {'decision','state'}:
        z.extend(box(250,45,180,60,labels[0],0,'先检查这一项'))
        z.extend(box(52,137,170,60,labels[1],1,'条件一'))
        z.extend(box(255,137,170,60,labels[2],2,'条件二'))
        z.extend(box(458,137,170,60,labels[3],3,'受控结论'))
        z += [arrow(300,108,137,133,marker),arrow(340,108,340,133,marker),arrow(380,108,543,133,marker)]
    elif unit.viz == 'gate':
        evidence_subtitles = ('独立证据一','独立证据二','独立证据三')
        for index,(x,label) in enumerate(zip((34,226,418),labels[:3])):
            z.extend(box(x,48,170,62,label,index,evidence_subtitles[index]))
            z.append(arrow(x+85,112,340,174,marker))
        z.extend(box(220,180,240,62,labels[3],3,'全部满足才放行'))
    elif unit.viz == 'stack':
        layer_subtitles = ('职责层一','职责层二','职责层三','职责层四')
        for index,(y,label) in enumerate(zip((45,90,135,180),labels)):
            z.extend(box(155,y,370,38,label,index,layer_subtitles[index]))
    else:
        raise RuntimeError(unit.viz)
    z += [
        '<rect x="34" y="252" width="612" height="34" rx="9" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.6"/>',
        '<text x="52" y="273" font-size="11" font-weight="500" fill="#633806">缺学习者raw时保持P/N；参考fixture、题卡和旧status不能替代本人证据</text>',
        '</svg>',
    ]
    return '\n'.join(z)


def intro(day: int) -> str:
    return f"""## 0. 本机fresh实测与诚实边界

### 0.1 记录主体

{BT*3}text
主体：指导者对共享Phase6参考资产fresh对账
环境：Ubuntu 24.04 WSL / /usr/bin/python3 3.12
日期：2026-08-11（Asia/Shanghai）
{BT*3}

### 0.2 本轮真实命令与结果

{BT*3}bash
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 -m unittest discover -s tests
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/validate_static.py
/usr/bin/python3 w15_fixture_demo.py --output-dir /tmp/w15-agent-20260811/v1
/usr/bin/python3 gate_c_fixture_demo.py --output-dir /tmp/gatec-agent-20260811/v1
{BT*3}

- 单元测试：107/107，1.096s，failure/error/skip=0，exit 0。命令执行是R；其中Fake/fixture语义上限仍为M/E1。
- 静态：python_files=46、static_errors=0，S。
- W15 fixture：PARTIAL 0/7，R地证明fail-closed；不是学习者成绩。
- Gate C fixture：PARTIAL 0/12，R地证明fail-closed；不是Phase 6完成。
- 参考题库29张、6轨最低覆盖通过M/S合同；不证明学习者答过题。\n- 已知源码缺口：`InterviewAttempt.validate()` 当前没有 `math.isfinite`；`NaN` 可穿过字段校验但 `evaluate_attempt()` 不会把它判为通过，`+Inf` 会被0..5范围拒绝。107/107没有覆盖NaN字段校验缺口，本导师锚点的finite/拒bool属于更严格的S级教学增强，修生产源码前不得称已修复。
- Phase5 Gate B仍pending 0/12；学习者录音、计时attempt、ROS CLI、系统设计、STAR、复测为P/N。

### 0.3 当日边界

{BOUND[day]}

| 对象 | 当前结果 | R/M/S/P/N | 可以证明 | 不可以证明 |
|---|---|---|---|---|
| Phase6测试 | 107/107 | R，语义上限M/E1 | 参考合同可运行 | 学习者能力或真实面试 |
| 静态检查 | 46/0 | S | 参考字段与结构 | 录音本人性和执行语义 |
| W15 fixture | PARTIAL 0/7 | R/M | 缺证据不放行 | 学习者0分或已尝试 |
| Gate C fixture | PARTIAL 0/12 | R/M | Phase6门禁fail-closed | Gate C已通过 |
| 学习者证据 | 未提供 | P/N | 无 | 不得由教材或fixture代填 |
"""


def cases(day: int, number: int, unit: Unit) -> tuple[str, str, str]:
    simple = f"用最小合法输入解释“{unit.labels[0]}”与“{unit.labels[1]}”的边界；只声明合同READY，不写学习者已经完成。"
    medium = f"加入“{unit.labels[2]}”并保存具名状态、题目身份、时长或文件SHA；让reviewer能从raw复算，而不是相信口头总结。"
    hard = f"故意制造“{unit.labels[3]}”相关的缺项、重复、错等级、旧hash或UNKNOWN；结果必须PARTIAL/INVALID且不得触发下一步。"
    overrides = {
        (1,2): ("总预算还剩8秒、单次上限5秒，实际等待只能取5秒。", "等待超时后查询request_id，远端状态未知则进入RECONCILE。", "证明本地协程取消已清理，但远端无回执；必须保留UNKNOWN，禁止盲重发。"),
        (2,9): ("编译C++示例，单独保存源码SHA、命令、exit code与raw。", "在已source Jazzy且仿真启动的未来环境运行ROS CLI脚本，逐条记录失败。", "C++通过但ROS CLI缺失时，局部子项仍PARTIAL；软件Action cancel不写成物理急停。"),
        (3,7): ("连接断开返回OFFLINE。", "连接在线且消息年龄低于阈值返回ONLINE_FRESH。", "连接在线但消息过旧返回ONLINE_STALE并阻断消费；不能用connected布尔量伪绿。"),
        (4,5): ("VLM结构化输出通过schema，只允许record_inspection。", "policy拒绝navigate或PLC写入，robot_dispatches保持0。", "VLM与PLC冲突或时间过旧时进入HITL HOLD；模型不能自我授权。"),
        (5,10): ("分别核验SD-01的图、转写、评分三份hash。", "分别核验SD-02的三份不同文件，并确认各35至55分钟。", "复用同一图或只通过一题时局部集合PARTIAL，不能生成W15 Gate PASSED。"),
        (6,9): ("第2次attempt_number递增且换question_set_id。", "完成上一轮action后使用changed question IDs，至少一维分数提高。", "重录同一题或仍有三项阻断分低于3时必须PARTIAL。"),
        (7,8): ("读取七个名称唯一、exact-5且满足最低等级的item。", "逐个重算EvidenceReference path/hash并回查七个子evaluator。", "重复名称、篡改文件或伪造report PASSED时只读复核返回PARTIAL_OR_INVALID且不改文件。"),
    }
    return overrides.get((day,number),(simple,medium,hard))


def one(day: int, number: int, unit: Unit) -> str:
    lines = code(day,number)
    rows = []
    for line_number,line in enumerate(lines,1):
        purpose,failure = why(line,unit)
        safe = escape(line).replace('|','&#124;')
        rows.append(f'| {line_number} | <code>{safe}</code> | {purpose} | {failure} |')
    simple,medium,hard = cases(day,number,unit)
    experiment = (
        f"只读选择一份既有{unit.labels[0]}raw，手工复算字段、时长或SHA并记录差异；不运行新题、不改工件。",
        f"只读构造纸面反例：删去{unit.labels[2]}或降低等级，写出应出现的PARTIAL原因；90分钟到点停止。",
    ) if day == 7 else (
        f"关闭AI完成20分钟以上首版，用临时副本运行{TESTS[day]}中相关最小测试；保存命令、环境、exit code、raw与源文件SHA。",
        f"在临时副本破坏{unit.labels[2]}合同，确认对应负测红、原因具名且下一步调用为0；恢复后确认参考目录hash不变。",
    )
    scope = ""
    if (day,number) in {(1,10),(2,10),(3,10),(4,10),(5,10),(6,10)}:
        scope = "> **门禁范围**：本单元只产出一个局部evaluator或集合review，不裁决完整W15 Gate；完整Gate必须exact七项逐项复算。\n"
    if (day,number) == (7,8):
        scope = "> **只读完整复核**：不相信旧status；exact七项、最低等级、子evaluator、真实path/hash和report/items一致性缺一不可。\n"
    return f"""
# 知识单元 {number}：{unit.title}——“{unit.slogan}”

## {number}.0 运行验证（本机实测输出）

**实际发生了什么：** fresh 107/107包含{TESTS[day]}的参考合同；静态46/0。W15与Gate C fixture分别真实运行出PARTIAL 0/7与0/12。

**证明了什么：** 参考工程执行为R，Fake/fixture语义为M/E1，字段审查为S。

**没有证明什么：** {BOUND[day]}

## {number}.1 开篇点题

**本单元教什么：** 从“{unit.risk}”倒推exact合同、失败终态、证据主体和最小复测。

**递进：** 先说清概念 → 写成可断言合同 → 加入学习者raw → 注入失败并确认不自证通过。

**一句总结：** {unit.slogan}。

{scope}
{svg(day,number,unit)}

> 图中真实关系：{unit.slogan}。不同框若为并列比较，不暗示调用或时间顺序；有箭头时只表示实际处理、升级或汇入门禁的方向。

## {number}.2 逐行拆解

#### 本单元代码锚点

这是与本单元直接相关的教学核心片段；它不是参考源码逐字摘录，也不冒充学习者运行。

{BT*3}python
{chr(10).join(lines)}
{BT*3}

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---:|---|---|---|
{chr(10).join(rows)}

### 简单案例

{simple}

> **这一段想教会我什么**：我能用一句状态与一份证据解释{unit.labels[0]}，不把参考材料写成本人表现。

### 中等案例

{medium}

> **这一段想教会我什么**：我能把{unit.labels[1]}与{unit.labels[2]}连到可复算的时间、计数、退出码或SHA。

### 困难案例

{hard}

> **这一段想教会我什么**：我能在失败时保留具名原因、阻断下一步，并要求changed+improved或真实raw后再升级。

## {number}.3 知识点总结

- {unit.slogan}。
- 首要风险：{unit.risk}。
- 参考测试通过只证明参考实现；学习者录音、计时、事实和真实环境仍需本人完成。
- hash证明字节完整，不证明本人、连续、无稿、无AI voice、命令语义或现场经验。
- PASSED不能由裸布尔、旧status、文件存在、泛化evidence或局部evaluator自证。

## {number}.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 主要抽象 | {JAVA[day][0]} | {JAVA[day][1]}；{JAVA[day][2]} |
| exact集合 | tuple、frozenset、dict exact keys | record、Set.of、EnumMap；类型存在不自动验证JSON、finite、SHA和时长 |
| 失败关闭 | 返回具名PARTIAL/INVALID | 领域Result或受检验异常；不要压成一个boolean |
| 证据引用 | path与SHA分离 | Path与digest value object；digest正确仍不证明主体和语义 |

## {number}.5 动手实验

1. **正常/边界实验：** {experiment[0]}
2. **破坏实验：** {experiment[1]}
"""


def quick(day: int, units: list[Unit]) -> str:
    rows = '\n'.join(f'| {index} | {unit.title} | {unit.slogan} |' for index,unit in enumerate(units,1))
    stop = "D07只读80分钟建议、90分钟硬停止，不补作业、不录新题。" if day == 7 else "D01至D06先关闭AI完成独立首版；全天关闭AI目标180分钟，raw与review分离。"
    return f"""
# 速查卡：W15-D{day:02d} {TITLES[day]}

## 1. 今日证据底线

{BT*3}text
Phase6 reference tests=107/107 R；Fake/fixture语义上限=M/E1
static=46 files / 0 errors S
W15 fixture=PARTIAL 0/7 R/M；Gate C fixture=PARTIAL 0/12 R/M
learner recording/timed attempt/ROS CLI/system design/STAR/retest=P/N
Phase5 Gate B=PENDING 0/12
{BT*3}

## 2. 十单元风险地图

| 单元 | 主题 | 一句话合同 |
|---:|---|---|
{rows}

## 3. 冻结合同

- QuestionCard exact-9；QuestionBank exact-4，参考29张满足6轨最低数，但29不是永恒exact数量。
- InterviewAttempt exact-12；导师增强要求七维exact、finite且拒bool；参考源码尚有Inf/NaN盲点。correctness/evidence/honest_boundary低于3直接阻断。
- RecordedInterviewArtifact exact-9；按track核时长和题量；四份媒体引用逐个验path/hash。
- RunnableExerciseEvidence exact-12；PASSED需20分钟独立首版、非AI during、至少E1和输出证据；evaluator本身不执行command。
- SystemDesignAttempt exact-10与八节exact；SD-01和SD-02分别35至55分钟、三份独立hash。
- StarFact exact-12，至少三项个人动作、Claim ID与真实证据；模板不是本人经历。
- EvidenceReference exact-2；W15GateItem exact-5；完整W15 Gate恰好7项、名称唯一、满足最低等级并回查子evaluator。

## 4. 七维评分

correctness / evidence / trade_off / failure_handling / honest_boundary / english_clarity / time_control

平均至少3.5；correctness、evidence、honest_boundary各至少3；mistake必须有action；复测必须changed并improved。

## 5. 五条禁止

1. 不把reference、fixture、题库或模板当学习者答案。
2. 不把hash当本人性、无稿、无AI voice或执行语义证明。
3. 不把C++运行当ROS CLI，不把仿真当真机，不把software cancel当physical E-stop。
4. 不让局部evaluator或裸boolean自证W15 Gate。
5. 不让W15完成自动升级Gate C、真实面试结果或招聘结果。

## 6. 技术英语

> The reference suite passed, but the learner-owned recording is still pending. A timeout does not prove that the remote side effect was cancelled. The retest must use changed questions and show measurable improvement.

英语卡的视频可用性、字幕或oEmbed不等于学习者已观看、理解或口述；没有音频raw时保持P/N。

## 7. 导师追问

1. 这份证据的主体是谁？
2. 哪个exact字段或最低等级最容易漏？
3. hash能证明什么，不能证明什么？
4. 哪个局部evaluator必须回查？
5. 复测如何同时满足changed与improved？
6. 为什么fixture 0/7不是学习者0分？

## 8. 停止条件

{stop}

{BOUND[day]}
"""


def build(day: int) -> str:
    units = load(day)
    rule = "只读60至90分钟；不运行新题、不录音、不复测；90分钟硬停止" if day == 7 else "先关闭AI独立实现；参考答案只能在首版raw之后核对；全天关闭AI合计180分钟"
    header = f"""# W15_D{day:02d} 导师逐单元指导版（Java工程背景 × 大白话 × fresh实测对账）

> **配套文档**：W15_D{day:02d}主题文档、三向迁移版、YouTube双轨英语卡、W15 R5补强、终审报告、Phase6参考资产
> **指导方式**：证据先行；风险倒推；简单→中等→困难；逐行解释；Java迁移；changed+improved复测
> **学员画像**：有Java工程背景，正在迁移到Python、C++、ROS 2、工业系统与具身智能面试
> **硬性规则**：{rule}；参考题库、fixture、模板与旧status不得冒充学习者本人证据
> **今日主题**：{TITLES[day]}
"""
    return header + intro(day) + ''.join(one(day,index,unit) for index,unit in enumerate(units,1)) + quick(day,units)


if __name__ == '__main__':
    for day in range(1,8):
        document = build(day)
        path = ROOT / f'W15_D{day:02d}_agent_draft.md'
        path.write_text(document,encoding='utf-8')
        print(path.name,len(document.encode('utf-8')),sha256(document.encode('utf-8')).hexdigest())
