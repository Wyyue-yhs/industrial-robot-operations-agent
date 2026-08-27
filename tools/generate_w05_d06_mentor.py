from generate_w05_d05_d06_mentor import OUT, Unit, document


D06 = (
    Unit("Evidence Header、Payload 与来源", "统一的是身份证，不是把三类传感器都压成一串浮点数", "contracts、JSONL 与三传感器 Gate 相关测试已在 32/32 中通过。", "固定 Topic/Frame 和最小 Evidence Header 能被标准库模型检查。", "不证明 ROS sensor_msgs Payload、Bridge 或真机来源。", "简单层统一 Header；中等层用封闭联合保留专用 Payload；困难层把 R-ROS 与 R-SIM 分成两列而非一个等级。", (("Header", "通用元数据"),("Payload", "保留专有语义"),("Provenance", "来源可追溯"),("Evidence", "不等于健康")), "把 Camera、IMU、LiDAR 都塞进 float[]，或用 evidence_tag 代替 payload_valid", "合同=M；ROS来源=P", "python", ("@dataclass(frozen=True)", "class EvidenceHeader:", "    sensor: str", "    topic: str", "    frame_id: str", "    source_ns: int", "    run_id: str", "    evidence_tag: str"), (("冻结 Header，生成报告后不原地改变。","去掉 frozen 会让证据在判定后漂移。"),("独立值对象建立跨传感器边界。","散落参数易换序。"),("sensor 只标种类，不替代 payload 类型。","删掉会无法核三类完整性。"),("Topic 冻结通信合同。","用仿真原生名会污染业务层。"),("Frame 冻结空间语义。","只有 Topic 无 Frame 无法变换。"),("采集时间用于同步与新鲜度。","改成 receive 会伪造同步。"),("run_id 阻止混用昨天 bag 与今天仿真。","删除会放过 mixed session。"),("证据来源独立记录，不当健康分。","用 hardware 自由字符串会越级。")), (("构造三种 Header，各保留自己的 Payload。","统一接口不等于抹平语义。"),("Gazebo 经 ROS Bridge 的消息同时记录 R-SIM 与 R-ROS 两个事实。","证据维度不能互相替代。"),("payload_ref 加 hash；找不到或 hash 不符时 Gate 关闭。","可追溯性也是输入合同。")), ("Header 统一 kind/topic/frame/time/run/evidence。","Payload 使用三种专有类型。","evidence tag 与质量状态分字段。","同一次消费必须 run_id 一致。"), (("封闭联合","Union/dataclass","sealed interface + record"),("不可变头","frozen dataclass","record"),("差异","Python Union 仍需运行时校验","sealed 层次仍要校验反序列化输入")), ("为 Camera/IMU/LiDAR 构造同 run_id Header，核 topic/frame 冻结值。","删除 run_id 或让 LiDAR 使用旧 run，预期新增 mixed-session 测试红；恢复。")),
    Unit("Camera Image 与 CameraInfo 双合同", "能看到画面，只证明眼睛看见了，不证明标定和字节布局正确", "共享 32 项没有 sensor_msgs/Image 的真实 Payload 测试；冻结 Camera Topic/Frame 静态检查为 S。", "接口名称和 camera_link 合同已冻结。", "不证明 Image/CameraInfo 同步、encoding、step、标定 K/D/R/P 或图像内容。", "简单层核尺寸与 encoding；中等层配对 CameraInfo；困难层检查旧标定版本和乘法溢出。", (("Image", "像素与采集stamp"),("CameraInfo", "标定与尺寸"),("Frame", "两者必须一致"),("Buffer", "step×height")), "只看 RViz 截图就宣布 Camera 合同通过", "Topic/Frame=S；Image runtime=P", "python", ("def image_errors(width: int, height: int, step: int, data_size: int) -> list[str]:", "    errors: list[str] = []", "    if width <= 0 or height <= 0 or step <= 0:", "        errors.append(\"image_dimensions_invalid\")", "    if data_size < step * height:", "        errors.append(\"image_size_mismatch\")", "    return errors"), (("输入尺寸、行跨度和真实字节数。","写死 channel 数会误判 padding/encoding。"),("收集所有原因而非首错。","立即 raise 会遮住第二个合同错误。"),("先拒绝非正尺寸。","删除会允许空图像或负数乘积。"),("稳定 reason 供 Gate 和测试。","只打印文本不便机器判定。"),("至少保证每行可访问。","改为 width*3 会对非 rgb8 错误。"),("字节不足独立报告。","删除会造成越界读取风险。"),("返回完整错误列表。","返回 bool 会丢诊断。")), (("640×480、step=1920、data=921600 通过。","图像内存布局必须可计算。"),("Image 与 CameraInfo 的 frame、width、height、stamp window 一致。","双 Topic 到达不等于成对。"),("CameraInfo 来自旧分辨率：标 uncertain/BLOCK，并保存 calibration hash。","旧标定可让视觉测量系统性错误。")), ("Image stamp 表示采集时刻。","step 不能简单写成 width×3。","Image 与 CameraInfo 至少 Frame/尺寸/时间一致。","标定版本属于证据。"), (("字节缓冲","bytes/memoryview","byte[]/ByteBuffer"),("溢出","Python int 不溢出但应限制大小","Math.multiplyExact"),("差异","动态 encoding 需运行时表","Java 数组类型也不知道像素语义")), ("新增合法 rgb8 和 data-size 不足两例，保留 error list。","把 `data_size < step*height` 删除，预期坏缓冲测试红；恢复。")),
    Unit("IMU 观测与 covariance", "全零 covariance 不是绝对准确，-1 也不是普通方差", "共享 Gate 仅有 Header/valid 布尔合同；没有 sensor_msgs/Imu Payload 实跑。", "IMU Topic/Frame 在静态配置和合同测试中冻结。", "不证明四元数、角速度、线加速度、单位和噪声模型。", "简单层检查 finite；中等层解释三组 covariance；困难层拒绝把仿真零噪声外推真机精度。", (("Orientation", "四元数"),("Angular vel", "rad/s"),("Linear acc", "m/s²"),("Covariance", "未知≠零噪声")), "orientation 不可用仍使用默认四元数，或把全零 covariance 当完美", "Header=M/S；IMU Payload=P", "python", ("def orientation_status(covariance: tuple[float, ...]) -> str:", "    if len(covariance) != 9:", "        return \"covariance_size_invalid\"", "    if covariance[0] == -1.0:", "        return \"orientation_unavailable\"", "    return \"covariance_unknown\" if all(v == 0.0 for v in covariance) else \"available\""), (("输入冻结为 3×3 covariance。","接收任意长度会错读语义。"),("先检查长度，避免访问第一个元素出界。","删除会对空数组崩溃。"),("稳定错误码关闭 Gate。","补零会伪造数据。"),("首元素 -1 是 ROS 的不可用约定。","当普通负方差会误用 orientation。"),("不可用与未知分开。","合并会让消费者无法选择策略。"),("全零表示 covariance 未知，否则可用；仍需 finite 检查。","把全零当零噪声会过度信任 IMU。")), (("cov[0]=-1：不消费 orientation。","协议中的哨兵值要按阶段解释。"),("三组 covariance 分别对应 orientation/angular/linear，不能共用。","每个观测的噪声语义不同。"),("仿真 orientation 完美且 covariance 全零：报告 R-SIM 限制，不宣称真机精度。","仿真运行不覆盖现实噪声风险。")), ("IMU 三组观测量分开。","NaN/Inf 必须拒绝。","-1 表示对应估计不可用。","全零表示未知，而非绝对准确。"), (("有限数","math.isfinite","Double.isFinite"),("固定数组","tuple 长度校验","double[9] + 校验"),("差异","None/哨兵需显式策略","Optional 也不能表达 ROS covariance 全部语义")), ("为 -1、全零、非零 covariance 分别断言状态。","把 -1 分支删除，预期 unavailable 测试红；恢复。")),
    Unit("LiDAR LaserScan 角度、量程与时间", "Inf 不是零米障碍，清洗后也必须留下坏点计数", "共享参考只冻结 `/industrial/amr/scan` 与 `base_scan`，未运行 LaserScan Payload。", "Topic/Frame、10Hz/age 合同存在 M/S 证据。", "不证明 angle、ranges、NaN/Inf、time_increment 或真实扫描。", "简单层过滤有限量程；中等层核 ray count；困难层承认未做运动畸变补偿。", (("Angles", "min/max/increment"),("Ranges", "保留invalid数"),("Timing", "scan与beam不同"),("Deskew", "本日不实现")), "把 Inf 改成 0 米，或只返回清洗数组而丢 invalid count", "scan合同=M/S；LaserScan runtime=P", "python", ("def usable_range(value: float, minimum: float, maximum: float) -> bool:", "    if not math.isfinite(value):", "        return False", "    if minimum > maximum:", "        raise ValueError(\"range policy invalid\")", "    return minimum <= value <= maximum"), (("输入单束值与冻结量程。","只传 value 会把范围硬编码。"),("NaN/Inf 在比较前显式拒绝。","隐式比较行为不构成清晰合同。"),("无穷不是近障碍，也不是有效远距。","改成 True 会污染地图。"),("策略自身先满足 min<=max。","删除会让所有样本错误失败。"),("错误策略抛稳定异常而非当传感器坏。","返回 False 会混淆配置与数据故障。"),("最后接受闭区间边界。","用严格不等会改变量程边界。")), (("2.0m 在 [0.1,30] 内通过；Inf/NaN 拒绝。","特殊浮点值必须先分类。"),("按角跨度/增量估 ray count，并核 ranges 长度。","Topic 可见不证明每帧结构正确。"),("移动中一帧扫描跨时间；没做 deskew 就明确限制，不能称高精地图输入。","知道未实现边界也是能力。")), ("Inf 不等于 0 米。","量程外与非有限分别计数。","scan_time 与 time_increment 不互换。","清洗视图不能替代原始失败统计。"), (("finite","math.isfinite","Double.isFinite"),("索引保留","enumerate + mask","index list"),("差异","Python list 易静默过滤","Java stream 同样可能丢原始索引")), ("构造边界值、NaN、Inf 和量程外值，断言 usable 与 invalid count。","把 Inf 转成 0 再判断，预期安全测试红；恢复。")),
    Unit("TF 树与变换时刻", "Frame 名字都对，也可能在消息时刻根本变不过去", "`test_tf_tree.py` 六项全部通过：正常、缺边、多父、未知 Frame、静态模式、环。", "冻结树的结构合同在标准库模型中为 M。", "不证明 tf2 buffer、/tf、/tf_static、extrapolation 或 view_frames 运行。", "简单层核五条边；中等层核唯一父与静/动态；困难层按消息 stamp 查询而非 latest 掩盖时间错位。", (("Tree", "唯一父无环"),("Static", "base到sensor"),("Dynamic", "map/odom/base"),("Runtime", "stamp需可查询")), "用 tf2 latest 让历史消息假装可变换，或给 child 两个 parent", "结构=M；tf2 runtime=P", "python", ("EXPECTED_EDGES = (", "    TransformEdge(\"map\", \"odom\", False),", "    TransformEdge(\"odom\", \"base_link\", False),", "    TransformEdge(\"base_link\", \"base_scan\", True),", "    TransformEdge(\"base_link\", \"imu_link\", True),", "    TransformEdge(\"base_link\", \"camera_link\", True),", ")"), (("冻结期望边集合。","无集合会让任意图形都被接受。"),("map→odom 是动态定位关系。","反向或静态会破坏树语义。"),("odom→base_link 是动态里程关系。","改 static 会固定机器人不动。"),("LiDAR 外参是静态刚性安装。","高频动态发布浪费且可能冲突。"),("IMU 外参同样静态。","删掉会造成 Gate TF error。"),("Camera 外参静态且必须存在。","未知 parent 会断树。"),("闭合集合，额外边需单独报 unexpected。","无限接纳额外边会漏多父/环。")), (("冻结树五条边通过离线 validator。","结构证据是必要条件。"),("给 camera_link 再加 odom parent，multiple_parents 红。","每个 child 只能有一个父。"),("结构完整但 bag 历史 stamp 超出 tf buffer：仍 BLOCK，诊断 clock→buffer range。","结构正确不等于运行时可变换。")), ("map 是唯一根。","sensor 外参静态，定位边动态。","多父、环、缺边均失败。","消息时刻的变换是额外运行门。"), (("图校验","dict/set","HashMap/HashSet"),("环检测","parent chain","DFS/parent chain"),("差异","离线 Python 不含 tf2 buffer","Java 图算法也不产生 ROS runtime 证据")), ("运行完整 `tests.test_tf_tree`，保存 6/6。","删掉 camera 边，预期 `test_missing_sensor_edge_fails` 先红；恢复并重跑。")),
    Unit("同步窗口与 max skew", "三种频率不要求时间戳相等，只要求落进有依据的窗口", "共享三传感器 Gate 用固定 freshness 样本通过，但没有独立 max-skew 字段测试。", "三种固定样本的 source 时间可做基本比较。", "不证明 500ms 阈值适合 AMR，也不证明真实同步 authority。", "简单层计算 max-min；中等层要求同 Clock/run；困难层拒绝用 publish-now 伪造 0ms 同步。", (("Camera", "约15Hz合同"),("IMU", "约50Hz合同"),("LiDAR", "约10Hz合同"),("Max skew", "max stamp-min")), "把三类 stamp 都覆盖成 now，得到假同步 0ms", "固定样本=M；真实同步=P", "python", ("def max_skew_ms(stamps: tuple[int, ...]) -> float:", "    if len(stamps) != 3:", "        raise ValueError(\"three sensor stamps required\")", "    if any(value < 0 for value in stamps):", "        raise ValueError(\"stamp invalid\")", "    return (max(stamps) - min(stamps)) / 1_000_000"), (("输入 source stamp 快照。","改用 receive 会把调度误差混入采集同步。"),("D06 Gate 明确三类必选。","允许两类会破坏周门槛。"),("稳定错误码阻止缺类计算。","返回 0 会把缺数据伪装同步。"),("负时间先失败。","abs 会掩盖时钟异常。"),("配置故障与数据偏斜分开。","删除会让负值参与 max/min。"),("用 max-min 得到窗口跨度并换算 ms。","只比较相邻到达可能漏最远两点。")), (("1.000、1.020、1.080s 得 80ms。","公式与单位必须能手算。"),("三类 Clock domain/run_id 相同后才计算。","数值接近不能替代可比性。"),("全部写 publish time 得 0ms：Gate 仍因 stamp authority 不可信而关闭。","漂亮指标不能覆盖输入来源错误。")), ("不同频率不要求同 timestamp。","max skew 阈值来自消费者需求。","先检查同域/同 run，再算数。","publish now 不是 acquisition time。"), (("min/max","内建 min/max","summaryStatistics"),("同步缓存","deque","ArrayDeque"),("差异","动态 tuple 长度需校验","泛型集合也不能保证三类齐全")), ("新增 80ms、恰好阈值和 2s 三组，冻结等号规则。","把 source stamp 换 receive stamp，注入排队差异，预期 basis 测试红；恢复。")),
    Unit("每流质量与三流聚合", "先给每条河验水，再决定三条河能不能一起进工厂", "stream quality 10 项与三传感器 Gate 多项均在 32/32 fresh 通过。", "per-stream 质量和三类完整性在固定模型中可组合。", "不证明真实 Camera/IMU/LiDAR 的频率、延迟或丢帧。", "简单层每流独立 report；中等层加传感器前缀合并 reasons；困难层拒绝用 LiDAR 高分抵消 Camera 完全缺失。", (("Per stream", "各自阈值"),("Qualified reason", "camera:stale"),("Aggregate", "三类AND"),("Policy", "上层决定降级")), "用一个平均健康分掩盖某一流完全缺失", "per-stream/Gate=M；runtime=P", "python", ("REQUIRED = {\"camera\", \"imu\", \"lidar\"}", "def missing_sensors(present: set[str]) -> list[str]:", "    missing = REQUIRED - present", "    return [", "        f\"missing_sensor:{name}\"", "        for name in sorted(missing)", "    ]"), (("冻结必选三类集合。","删一类会把周门槛静默降低。"),("函数只接受存在集合，不做动作。","加入 cmd_vel 会职责越界。"),("集合差得到缺失，不用多数表决。","改成长度>=2 会放过缺 Camera。"),("开始构造稳定原因列表。","直接 set 输出顺序不稳定。"),("原因带传感器名便于定位。","只写 missing_sensor 无法排错。"),("排序确保重复运行一致。","依赖 hash 顺序会让报告抖动。"),("闭合列表，交给统一 Gate。","在此处 ALLOW 会绕过 TF/time。")), (("三类都 present，missing=[]。","完整性是聚合第一门。"),("Camera stale 输出 camera:stale，IMU/LiDAR 指标仍保留。","聚合不抹掉单流报告。"),("Camera 缺失但 LiDAR 完美：视觉巡检 Gate BLOCK；是否降级由显式上层策略。","多数表决不能绕过硬门槛。")), ("各流频率/age 阈值可不同。","原因必须带传感器前缀。","三类完整是 AND 门。","聚合器输出事实，不执行机器人动作。"), (("按种类 map","dict","EnumMap"),("完整性","set difference","EnumSet"),("差异","`all()` 空集合会 True，需先查数量","`allMatch` 空流同样真")), ("运行 fresh-three-sensor 和 missing-sensor 两项，核 reasons。","把 REQUIRED 删除 camera，预期缺 Camera 用例红；恢复。")),
    Unit("三传感器 Safety Gate", "缺一类、过期、未来、Frame错或TF错，任何一项都关门", "fresh Gate、missing、stale/invalid、TF error 与 `/cmd_vel` 禁止测试真实通过。", "固定模型在这些失败面上采用 fail-closed。", "不证明物理急停、制动或真实导航停止。", "简单层 reasons 空才 ALLOW；中等层合并 Header/TF/time；困难层阻止 mixed run 与 Agent 越权。", (("Completeness", "三类唯一"),("Time/Frame", "fresh且可变换"),("TF errors", "必须为空"),("Permission", "Agent无cmd_vel")), "先触发动作再异步校验，或 score>=80 绕过硬失败", "Safety Gate=M/S；物理安全=P", "python", ("decision = evaluate_inspection_gate(evidence, now_ns, max_age_ms, tf_errors)", "permission_errors = validate_agent_publish_topics(agent_topics)", "reasons = decision.reasons + permission_errors", "allowed = not reasons", "if allowed:", "    return \"READY_FOR_EXPLICIT_POLICY\"", "return \"BLOCKED\""), (("先用纯函数评估三类 evidence 与 TF。","先执行动作会造成校验竞态。"),("Agent 发布权限是独立硬门。","只写文档不检查会被配置绕过。"),("合并原因，不让后一次覆盖前一次。","赋值而非加法会漏 TF 或权限错误。"),("唯一 ALLOW 条件是原因为空。","用分数会让硬失败被补偿。"),("分支只在全部通过后进入候选状态。","提前 return 会越 Gate。"),("仍只交给显式策略，不直接发 cmd_vel。","改成 EXECUTE 会让质量层越权。"),("任何原因都稳定 BLOCK。","返回 degraded 并自动继续会扩大权限。")), (("三类 fresh、TF 无错、agent_topics 空：进入显式上层策略。","数据 Gate 只产生候选资格。"),("Camera stale 与 TF 缺边同时出现：两个 reasons 全保留。","多故障不能只报首错。"),("三类 ROS 可 echo 但 run_id 混合、Agent 配置含 /cmd_vel：仍 BLOCK。","通信存在不能覆盖 session 与权限。")), ("硬门槛是 AND，不是加权分。","默认 allowed=False 更安全。","混 run/session 必须拒绝。","软件 BLOCK 不是物理 E-stop。","Agent/VLM/业务 API 不得发 `/cmd_vel`。"), (("决策 DTO","frozen dataclass","record"),("硬门合取","not reasons","reasons.isEmpty"),("差异","Python tuple 拼接需保持顺序","Java List 也要防可变别名")), ("运行 Gate 与 agent cmd_vel 相关全部测试，保存 reasons。","把 `allowed=not reasons` 改成 True，预期 missing/stale/TF 测试红；恢复。")),
    Unit("Bridge 与证据分层", "Bridge 是翻译员，翻译成功不等于传感器内容正确", "Jazzy 和 rosbag2 CLI 可用为 R；Gazebo/Isaac Bridge、三类 Topic 本次未启动。", "能证明工具入口存在和冻结 ROS 侧名字。", "不证明 Gazebo/Isaac 场景、Bridge 方向、QoS、频率或传感器来源。", "简单层固定 simulator→ROS 方向；中等层核 Topic/type/info/hz；困难层不让 Gazebo 证据冒充 Isaac 或真机。", (("Simulator", "生成原生数据"),("Bridge", "类型与方向映射"),("ROS", "冻结Topic/Frame"),("Consumer", "复用同一Gate")), "ROS echo 一条就宣称仿真稳定，或 Gazebo 成果写 Isaac Sim", "ROS CLI=R；Bridge/SIM=P", "yaml", ("bridges:", "- ros_topic_name: /industrial/amr/scan", "  gz_topic_name: /scan", "  ros_type_name: sensor_msgs/msg/LaserScan", "  gz_type_name: gz.msgs.LaserScan", "  direction: GZ_TO_ROS"), (("列表键封闭 Bridge 映射集合。","删连字符会改变 YAML 结构。"),("ROS 侧使用冻结业务 Topic。","用 /scan 会让消费者兼容多套名字。"),("Gazebo 原生侧可以不同，但只在适配层出现。","泄漏到业务层会绑死仿真器。"),("固定 ROS 消息类型。","类型错会发现端点但无法通信。"),("固定 Gazebo 类型，以安装版本支持表为准。","照抄不支持类型仍不会运行。"),("方向明确 simulator→ROS。","反向会没有传感器发布或产生错误注入。")), (("静态审查 scan 映射的两侧名称和方向。","配置正确只是 S。"),("实际运行后保存 type/info/hz/Frame，才形成 R-ROS。","端点名字不是样本行为。"),("Gazebo 通过只标 R-SIM(gazebo)+R-ROS；Isaac 仍 P。","证据来源不能横向冒充。")), ("Bridge 只做协议/名字转换。","业务 Gate 不识别仿真器原生 Topic。","R-SIM 与 R-ROS 分列。","Gazebo、Isaac、真机互不替代。"), (("接口注入","Protocol/ABC","interface"),("配置","YAML","typed config 类比"),("差异","Java 经验不产生 ROS Bridge client","配置被解析不等于 Bridge 已连通")), ("对 YAML 做静态白名单检查，明确只记 S。","把 direction 改 ROS_TO_GZ，预期配置检查红；恢复。")),
    Unit("周 Demo、Gate A/B 与英语交付", "Demo 要展示一次关门，不是只录一段成功动画", "fresh Gate A 为 32/32=M、static issues=0=S；三类 ROS+TF+bag 内容没有 raw，Gate B=P。英语本地播放、3～5分钟 Demo 和日志未执行。", "参考 Gate A 可通过，周结论公式可执行。", "不证明学习者闭卷能力、W05 Gate B、仿真、硬件或 Phase 3 完成。", "简单层 5 分钟展示冻结合同；中等层注入 stale/Frame 错；困难层给出 partial/P 并主动说安全边界。", (("Gate A", "32M + static S"),("Gate B", "3 Topic+TF+bag R"),("Demo", "正常+失败"),("W05", "当前partial/P")), "用 Gate A 高分覆盖 Gate B，或让 Agent 在 Demo 中发 cmd_vel", "Gate A=pass；Gate B=P", "python", ("def weekly_status(gate_a: bool, gate_b: bool) -> str:", "    if not gate_a:", "        return \"not_ready\"", "    if not gate_b:", "        return \"partial/P\"", "    return \"passed\""), (("输入两个独立 Gate，禁止一个总分。","只传 score 会丢硬门。"),("Gate A 失败优先 not_ready。","先看 Gate B 会掩盖合同基线。"),("返回明确未准备状态。","叫 failed 会抹掉证据有效性区分。"),("Gate B 任一运行项 P 即 partial/P。","改成 passed 会越级声明。"),("保留已完成 Gate A 与未完成运行门。","返回 not_ready 会丢已有成果。"),("仅两个 Gate 都通过才 passed。","passed 也不等于 Phase 3 全部完成。")), (("Gate A 32/32+static0，Gate B P：输出 partial/P。","正确结论可以同时有成果与缺口。"),("Demo 先正常 ALLOW，再注入 stale Camera，屏幕显示 BLOCK reasons。","失败路径是演示主体之一。"),("英语 3～5 分钟按 Problem→Design→Evidence→Failure→Limit；明确 reference≠learner、software Gate≠E-stop。","表达必须服从证据。")), ("Gate A=M/S，Gate B=R-ROS/R-SIM。","Gate A 通过不能覆盖 Gate B。","W05 passed 也不等于 Phase 3 passed。","Demo 必含固定输入、正常、失败、限制。","当前诚实结论是 W05 partial/P。"), (("放行函数","纯函数/Enum","static policy + enum"),("测试报告","unittest raw","JUnit/Surefire raw"),("差异","Python 绿色不产生 ROS R","BUILD SUCCESS 同样不证明外部设备")), ("按当前矩阵调用 weekly_status(True,False)，并录制带限制的 3～5 分钟脚本草稿。","把 `not gate_b` 分支删掉，预期 Gate 判定测试红；恢复后 diff 为 0。")),
)


CARD = '''# 速查卡：D06 三传感器 Gate 与 W05 周 Demo

## 1. 最诚实的证据状态

```text
Gate A reference：32/32=M；static issues=0=S
ROS 2 Jazzy/rosbag2 CLI：R（工具可用性）
Camera/IMU/LiDAR ROS Topic：P
TF runtime 与消息时刻变换：P
三类 rosbag2 内容与回放消费者：P
Gazebo Harmonic / Isaac Sim / 真实传感器：P
W05 Gate B：P
W05 结论：partial/P
Agent/VLM/业务 API `/cmd_vel` 路径：静态配置为0，S；这不是物理安全证据
```

## 2. 核心风险与防线

| 风险 | 防线 |
|---|---|
| Header 统一后 Payload 丢失 | variant/sealed 三类专用 Payload |
| Camera 看得见但标定错 | Image+CameraInfo 双合同 |
| IMU 未知 covariance 当完美 | -1/全零/finite 分开 |
| LiDAR Inf 变零米 | invalid 分类和计数 |
| TF 图完整但时刻不可变换 | 按 message stamp 查询 buffer |
| 假同步 | acquisition stamp authority + max skew |
| 一流高分抵消缺流 | per-stream 后三类 AND Gate |
| Bridge/仿真证据冒充 | R-ROS/R-SIM/R-HW 分列 |
| Agent 越权 | `/cmd_vel` 禁止规则 + 测试 |

## 3. 五条工程铁律

1. 三类传感器必须唯一、完整、同 run_id；不能多数表决。
2. Frame 名正确不等于消息时刻可变换。
3. 每流先做 D05 质量报告，再做三流聚合。
4. 任一 stale/future/Frame/TF/payload/evidence 错误都失败关闭。
5. Gate A 通过但 Gate B 为 P 时，W05 必须写 partial/P。

## 4. 关键命令

```bash
python3 -m unittest discover -s tests -v
python3 scripts/static_check.py
ros2 topic type /industrial/amr/camera/image_raw
ros2 topic hz /industrial/amr/imu
ros2 topic hz /industrial/amr/scan
ros2 run tf2_tools view_frames
ros2 bag info evidence/w05_d06/three_sensors
```

没有真实发布端、bag 和 consumer raw 时，后五条只是待执行验收，不是本稿结果。

## 5. 导师最后追问

1. Header 统一哪些字段，Payload 为什么不能统一成 float[]？
2. Image 与 CameraInfo 至少要对账什么？
3. IMU covariance 的 -1 与全零分别表示什么？
4. 为什么不能把 Inf 改成 0 米？
5. TF 结构通过为什么仍可能 extrapolation？
6. 不同频率的三流如何定义同步窗口？
7. Camera 缺失能否由 LiDAR 正常抵消？
8. R-SIM 与 R-ROS 为什么要分列？
9. 当前 W05 为什么还是 partial/P？

## 6. 5 分钟 Demo 骨架

```text
0:00 Problem + frozen Topics/TF
0:40 three per-stream reports
1:30 normal three-sensor Gate
2:20 inject stale Camera or TF missing edge
3:10 BLOCK reasons and no /cmd_vel authority
4:00 JSONL=M; ROS/SIM/bag=P
4:40 W05 partial/P and next bounded validation
```

## 7. 尚未证明

- sensor_msgs 三类 Payload 的真实运行和 QoS；
- tf2 runtime、同步 authority 与真实失效注入；
- W05 三类白名单 bag 的 record/info/play/consumer；
- Gazebo/Isaac/真机来源；
- 学习者闭卷集成、3～5 分钟英语 Demo 与日志。
'''


def main() -> None:
    rows = '''| W05 Gate A Fallback | 1～8、10 | `M` | fresh 32/32，skip=0；reference owner |
| 静态 Topic/Frame/权限 | 1、5、8、9 | `S` | Python12，issues0；不证明运行 |
| 三类 Payload 合同 | 2～4 | `P + S` | 名称/Frame冻结；真实 Image/Imu/LaserScan 未跑 |
| TF 离线树 | 5 | `M` | 6项结构测试；tf2 runtime仍P |
| max skew/per-stream/Gate | 6～8 | `M + P` | 纯函数/固定样本M；真实三流P |
| Jazzy/rosbag2 CLI | 9 | `R` | 工具可调用；没有 W05 bag 内容 |
| Gazebo/Isaac/真实三传感器 | 9、10 | `P` | 无场景/Bridge/硬件 raw |
| W05 Gate B | 10 | `P` | 三类 ROS+TF+bag/失效证据不齐 |
| 英语 Demo | 10 | `P` | 任务卡存在，输出未执行'''
    text = document("D06", "Camera、IMU、LiDAR 三类传感器集成与周 Demo", "W05_D06_三类传感器集成与周Demo.md", "三类缺一即 Gate 关闭；TF/时间/质量/evidence 同时合格；Gate A 不覆盖 Gate B；Agent 不发 `/cmd_vel`；不冒充仿真或真机", rows, D06, CARD, "tests.test_replay_gate / tests.test_tf_tree / tests.test_contracts")
    OUT.joinpath("W05_D06_agent_draft.md").write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
