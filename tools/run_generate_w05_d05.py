from generate_w05_d05_d06_mentor import D05, OUT, document


CARD = '''# 速查卡：D05 时间、流质量与回放证据

## 1. 最诚实的证据状态

```text
指导者参考 Fallback：32/32，failure/error/skip=0，M
静态检查：python_files=12，issues=0，S
ROS 2 Jazzy 与 rosbag2 CLI：可调用，R（工具存在）
W05 Camera/IMU/LiDAR ROS 数据：P
W05 rosbag2 record/info/play/consumer 内容：P
JSONL：6 行、3 Topic，M；绝不是 rosbag2
Gazebo/Isaac/真实传感器：P
学习者独立实现、英语口述：P，必须用本人 raw
```

## 2. 核心风险与实现映射

| 风险 | 防线 |
|---|---|
| Clock 混用 | domain/authority 进入 Schema |
| source 被覆盖 | source/receive/now 分字段 |
| 平均值假绿 | frequency + max gap |
| future/stale | 独立 reasons，fail closed |
| 丢帧根因越界 | sequence gap 只写观察结论 |
| 排序洗事故 | raw order 与分析视图并存 |
| JSONL 冒充 bag | 明确 M 与 R-ROS 的证据门 |
| bag 冒充业务审计 | Topic 内容与业务/安全日志分层 |

## 3. 五条工程铁律

1. 只有同 Clock domain 的时间点才能相减。
2. latency、age、frequency、max-gap、drop 各自回答不同问题。
3. duplicate、gap、reorder、reset、clock jump 不能合并成一个 bad。
4. reasons 非空就关 Gate；质量工具不发布 `/cmd_vel`。
5. JSONL=M；只有真实 record→info→play→consumer 才能形成 W05 bag R。

## 4. 常见错误

- `abs(now-source)`；先 sort 后查乱序；五样本算五间隔；
- 低 latency 推出 fresh；sequence gap 推出网络丢包；
- `ros2 bag --help` 可用就声称录包；只有 info 没有消费者；
- 把 reference 32/32 写成 learner 32/32；
- 用英语 `fully verified` 描述 M/S/P。

## 5. 关键命令

```bash
python3 -m unittest discover -s tests -v
python3 scripts/static_check.py
source /opt/ros/jazzy/setup.bash
ros2 bag record -o evidence/w05_d05/sensor_sample /industrial/amr/scan
ros2 bag info evidence/w05_d05/sensor_sample
ros2 bag play evidence/w05_d05/sensor_sample --clock
```

最后三条只有对 W05 真实数据执行并保存 consumer raw 后，内容证据才从 P 升级。

## 6. 导师最后追问

1. latency 与 age 为什么不能互换？
2. 五条样本为什么只有四个周期？
3. 平均频率合格为何仍需 max gap？
4. 10→13 能证明什么，不能证明什么？
5. 为什么不能先 sort？
6. JSONL 与 rosbag2 的证明面分别是什么？
7. `ros2 bag info` 成功为何不等于消费者正确？
8. 当前 D05 哪些是 R、M、S、P？

## 7. 尚未证明

- ROS Time jump callback、硬件时钟同步与真实 latency；
- W05 三类 Topic 的真实频率/抖动/丢帧；
- W05 bag 的消息数、时长、QoS、回放与消费者；
- Gazebo/Isaac/真机来源；
- 学习者关闭 AI 独立实现与英语输出。
'''


ROWS = '''| Clock/时间值合同 | 1、2 | `M + P` | 标准库边界通过；ROS Clock jump/硬件同步未跑 |
| frequency/latency/freshness | 3～5 | `M` | 固定样本通过；非真实 Topic |
| sequence/drop/reorder | 6、7 | `M` | duplicate、gap、source reorder 有测试；根因不可外推 |
| 确定性报告与 Gate | 8 | `M/S` | reasons/权限规则通过；非物理安全 |
| JSONL 六行三 Topic | 9、10 | `M` | 加载与坏行测试通过；不是 rosbag2 |
| Jazzy/rosbag2 CLI | 9 | `R` | `record/info/play` 子命令可见；无 W05 bag 内容 |
| W05 sensor bag | 9、10 | `P` | 没有 record→info→play→consumer raw |
| Gazebo/Isaac/真实传感器 | 全部 | `P` | 未运行，不冒充 |
| 学习者独立实现与英语 | 10 | `P` | reference 输出不可转移'''


text = document("D05", "时间戳、频率、延迟、丢帧与 rosbag2 证据边界", "W05_D05_时间戳、频率、延迟、丢帧与rosbag2.md", "前 60～90 分钟关闭 AI；JSONL 永远只记 M；未来/过期/重复/乱序/缺口不得触发任务；Agent 不发 `/cmd_vel`", ROWS, D05, CARD, "tests.test_stream_quality / tests.test_replay_gate")
OUT.joinpath("W05_D05_agent_draft.md").write_text(text, encoding="utf-8", newline="\n")
