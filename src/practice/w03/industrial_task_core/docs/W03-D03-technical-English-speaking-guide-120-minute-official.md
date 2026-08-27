# W03-D03 技术英语及口语训练手册（120 分钟正式运行版）

> Primary Topic: W03-D03-CPP-RAII-OWNERSHIP-DETERMINISTIC-CLEANUP
> Block A：20 分钟 D02 D+1 复习
> Block B：70 分钟 D03 技术英语
> Block C：30 分钟生活与技术视频
> 休息：Block A 后5分钟，Block B 后10分钟；不计入120分钟主动训练
> 硬上限：120分钟主动训练，约135分钟墙钟时间

## 0. 正式依据与证据边界

本手册继承 W03-D02 120分钟正式结构，并服从 W03-D03 正式计划、三向迁移教程、导师版和双轨英语任务卡。

冻结契约：

~~~text
ExecutionSession(task_id, SessionAudit&)
task_id() / active() / close()
not copyable and not movable
close() is idempotent
the destructor is noexcept and delegates to close()
~~~

实际工程证据：

~~~text
BRANCH: learning/w03-d03
COMPILER: g++ 13.3.0
CMAKE: 3.28.3
SESSION_CTEST: 5/5 passed
FULL_REGRESSION: 10/10 passed
NORMAL_DEMO: acquired=1 released=1
ERROR_DEMO: acquired=1 released=1
CANCEL_DEMO: acquired=1 released=1
MANUAL_ALLOCATION_EXPRESSIONS: 0
~~~

证据只覆盖本地 C++ 软件行为，不证明 ROS 2、并发、硬件、急停、PLC、安全认证或真实机器人安全。软件取消只是 early return 路径。

视频本地播放、英文字幕、口述和日志仍需亲自执行：

~~~text
LIFE_PLAYBACK/CAPTIONS: PENDING / PENDING
TECHNICAL_PLAYBACK/CAPTIONS: PENDING / PENDING
SPEAKING_OUTPUT: NOT_STARTED
ENGLISH_LOG: NOT_STARTED
ENGLISH_MODULE: NOT_VERIFIED
~~~

## 1. 今日唯一英语目标

> Explain how RAII and explicit ownership provide deterministic, exactly-once cleanup across normal, exceptional, explicit-close, construction-failure, and software-cancellation paths.

完成时必须能解释 owner、observer、释放时点、异常路径、测试证据和限制。

## 2. 120 分钟执行地图

| 阶段 | 主动时长 | 内容 | 输出 |
|---|---:|---|---|
| Block A | 20分钟 | D02 D+1 无提示复习，最多3项 | 三个短回忆结果 |
| Break A | 5分钟 | 离开屏幕 | 不计入主动时间 |
| Block B | 70分钟 | D03术语、所有权、异常、证据、综合口述、日志 | 60–90秒说明 + 100–140词日志 |
| Break B | 10分钟 | 离开屏幕 | 不计入主动时间 |
| Block C | 30分钟 | 生活视频与技术视频 | 两段总结 + 输入记录 |

到120分钟主动时间立即停止，不增加第四个 Block。

## 3. Block A：D02 D+1 复习（20分钟）

第一次回答前关闭 D02 材料。D02 实际英语掌握状态当前未知，必须根据真实材料访问和提示使用记录。

### Review 1：value/reference/pointer（8分钟）

回答：

> Choose between a value, a const reference, and a const pointer for three interface boundaries. State the owner, nullability, and lifetime rule.

检查点：

- value：独立快照；
- const reference：必有、只读、非拥有借用；
- const pointer：可空、只读、非拥有观察；
- 非空不等于生命周期有效。

### Review 2：生活英语回忆（6分钟）

回忆最多3个 D02 生活视频词块，并使用1个词块造一个新的责任句。若记不起来，记录 NOT_RECALLED，不编造视频原句。

### Review 3：技术视频回忆（6分钟）

回答：

> What is one difference between a reference and a pointer, and what lifetime rule applies to both?

20分钟结束后记录 Block A Result，休息5分钟。

## 4. 12个核心术语

### A. RAII

| Term | 含义 | 关系句 |
|---|---|---|
| RAII | 资源责任绑定对象生命周期 | RAII binds cleanup to object lifetime. |
| resource acquisition | 建立资源责任 | Acquisition happens only after validation. |
| constructor | 建立不变量 | The constructor validates before acquisition. |
| destructor | 生命周期结束时兜底 | The destructor performs no-throw fallback cleanup. |

### B. Ownership

| Term | 含义 | 关系句 |
|---|---|---|
| owner | 决定生命周期和释放责任 | One session has one explicit owner. |
| non-owning observer | 观察但不延长寿命 | An observer must not outlive the owner. |
| unique ownership | 一个可转移 owner | unique_ptr expresses one transferable owner. |
| shared ownership | 多个真实 owner | shared_ptr requires multiple real owners. |

### C. Exception and cleanup

| Term | 含义 | 关系句 |
|---|---|---|
| deterministic cleanup | 在定义边界清理 | Cleanup happens at a predictable scope boundary. |
| stack unwinding | 异常传播时销毁局部对象 | Stack unwinding destroys fully constructed locals. |
| idempotent close | 多次调用仍只释放一次 | Repeated close calls still release once. |
| exception safety | 失败后保持不变量 | Construction failure records no acquisition. |

Secondary terms：reference count、weak_ptr、ownership cycle、noexcept、software cancellation、evidence boundary。

## 5. C++ / Java / Python 对照

| 场景 | C++17 | Java | Python |
|---|---|---|---|
| 确定性资源清理 | RAII析构 | try-with-resources | with/context manager |
| 唯一动态 owner | unique_ptr | 类型通常不编码唯一owner | 名称通常不编码唯一owner |
| 共享生命周期 | shared_ptr | GC保活普通对象 | 引用计数/GC |
| 非拥有观察 | reference/raw pointer/weak_ptr | WeakReference或约定 | weakref或约定 |
| 异常离开作用域 | stack unwinding析构 | try/finally或资源块 | context manager退出 |

不要说 RAII 等于垃圾回收。GC 管理可达性；RAII 管理资源责任和确定性释放点。

## 6. 所有权选择表

| 需求 | 起点 | 英语理由 |
|---|---|---|
| 当前作用域唯一负责 | automatic object | The scope is the owner. |
| 动态且唯一转移 | unique_ptr | The type expresses one transferable owner. |
| 多个真实owner共同延寿 | shared_ptr | Several real owners share the lifetime. |
| 观察shared状态但不延寿 | weak_ptr | The observer does not increase the reference count. |
| 调用期间必有且只读 | const T& | The function borrows a required object. |
| 调用期间可缺失且只读 | const T* | The pointer is a nullable observer. |

shared_ptr 不是“不知道 owner”时的默认答案。

## 7. ExecutionSession 英文契约

~~~text
ExecutionSession owns one active software-session responsibility.
The caller owns SessionAudit and must keep it alive longer than the session.
A successful constructor records one acquisition.
An empty task ID fails before acquisition.
close() is idempotent.
The noexcept destructor delegates to the same cleanup path.
Copying and moving are disabled by the frozen exercise contract.
~~~

错误越界：

~~~text
The destructor stops the robot.
RAII releases the emergency stop.
shared_ptr makes the object thread-safe.
The tests prove complete safety.
~~~

## 8. 五条路径

- Normal：scope exit 后 acquired=1、released=1。
- Exception：stack unwinding 仍析构并释放一次。
- Explicit close：close两次再析构，仍只释放一次。
- Construction failure：空ID在取得前失败，两个计数均为0。
- Software cancellation：early return 离开作用域并释放一次，不证明物理安全。

## 9. Block B：D03 技术英语（70分钟）

### B1 术语关系（15分钟）

分别回答：

1. How does object lifetime control resource responsibility in RAII?
2. How do you decide between unique and shared ownership?
3. Why does cleanup still happen during an exception?
4. How do idempotent close and weak_ptr prevent different failures?

### B2 所有权场景（17分钟）

逐个选择并解释：

1. 当前作用域内的 ExecutionSession；
2. 工厂返回一个动态会话；
3. 两个真实组件共同拥有不可变配置；
4. parent拥有child，child观察parent；
5. 一个函数只读借用session。

每题必须说 owner、observer、释放时点和一个被否决方案。

### B3 RAII与异常安全（13分钟）

回答：

- Why validate before acquisition?
- What happens during stack unwinding?
- Why can close and the destructor share one cleanup path?
- Why are copy and move disabled?
- Who owns SessionAudit?

### B4 故障与证据边界（10分钟）

诊断：

- 日志在active状态翻转前抛异常；
- shared_ptr形成强环；
- 一次sanitizer clean run；
- bad_alloc草稿程序终止但未检查计数；
- 本地取消测试通过。

### B5 综合口述（8分钟）

只看结构完成60–90秒：

~~~text
Problem
-> Design
-> Ownership
-> Five-path evidence
-> Limitation
-> Next step
~~~

必须准确说：

~~~text
The formal Session filter passed five out of five tests.
The complete regression passed ten out of ten tests.
This evidence covers local C++ software behavior only.
~~~

### B6 英文日志（7分钟）

写100–140词：

~~~text
Problem:
Design:
Evidence:
Failure path:
Limitation:
Next step:
~~~

至少自然使用5个核心表达。先独立写，再检查词数；不能先复制参考答案。

Block B结束后记录结果，休息10分钟。

## 10. 12道技术问答参考

第一次尝试前不要看答案。

### Q1. What is RAII?

RAII binds a resource responsibility to object lifetime. Successful construction establishes the responsibility, and destruction releases it.

### Q2. Why is RAII different from garbage collection?

Garbage collection mainly manages memory reachability. RAII provides deterministic cleanup for memory and non-memory resources.

### Q3. Why does cleanup happen during an exception?

Stack unwinding destroys fully constructed local objects, so their RAII destructors still run.

### Q4. Why must the destructor be noexcept?

An exception escaping during stack unwinding can terminate the program. Cleanup must contain diagnostic failures.

### Q5. Why is close idempotent?

Explicit close and destructor fallback may both call it. An active-state guard prevents repeated release.

### Q6. What happens when construction fails?

The outer object is not fully constructed, so its destructor does not run. Already constructed members are still destroyed.

### Q7. Why prefer unique_ptr?

It clearly expresses one transferable owner. shared_ptr should be reserved for multiple real owners.

### Q8. What does weak_ptr solve?

It observes shared state without increasing the reference count and can break a strong ownership cycle.

### Q9. Does shared_ptr make the object thread-safe?

No. Its control block does not synchronize mutable pointed-to state.

### Q10. Why disable copy and move here?

The exercise freezes one stable identity and one cleanup responsibility.

### Q11. What did the tests verify?

They verified five local paths plus compile-time ownership and destructor contracts.

### Q12. What remains unverified?

ROS 2, concurrency, hardware, physical safety, certification, and allocation-failure injection remain unverified.

## 11. 60–90秒 GUIDED 参考版

> I needed deterministic cleanup for a software execution session. I designed ExecutionSession as an RAII type with one stable owner. Its constructor validates the task ID before acquisition, and its noexcept destructor delegates to an idempotent close function. The caller owns SessionAudit, while the session borrows it. Five Session tests passed: normal return, exception unwinding, repeated explicit close, construction failure, and software cancellation. The full regression passed ten out of ten tests. I did not use shared_ptr because there are no multiple real owners. These results verify local C++ cleanup only. They do not prove ROS 2 behavior, thread safety, emergency-stop behavior, or robot safety.

查看本段后的当前题最多记为 GUIDED_COMPLETE。

## 12. Block C：双轨输入（30分钟）

### C1 生活视频（10分钟）

- How I take care of myself living alone - rural tiny home
- https://www.youtube.com/watch?v=7AeMhVN-TFA
- 00:00–00:35
- local playback/captions：PENDING / PENDING

三遍法：主旨、最多3个词块、30–60秒shadowing。

回答45–60秒：

> Which routine helps you finish and clean up reliably?

### C2 技术视频（12分钟）

- Smart Pointers | Advanced C++ Programming
- https://www.youtube.com/watch?v=ZImvWF6sKoI
- 00:00–05:00
- official backup：https://en.cppreference.com/w/cpp/memory/unique_ptr.html
- local playback/captions：PENDING / PENDING

最多5个anchors，30–60秒shadowing，然后回答：

> Why is shared_ptr not the default ownership tool?

### C3 两段原创总结（5分钟）

完成一段生活总结和一段技术总结，每段只纠正一个最关键问题。

### C4 输入日志（3分钟）

记录播放、字幕、词块、anchors、shadowing时长、总结、限制和下次复习日期。

## 13. 100–140词参考日志

~~~text
Problem:
I needed deterministic cleanup for a software execution session.

Design:
I used RAII, one stable owner, an idempotent close function, and a noexcept
destructor. The caller owns the audit object, and the session borrows it.

Evidence:
Five Session CTest cases passed, and the complete D01-to-D03 regression passed
ten out of ten tests. Normal, error, and cancel demos each recorded one
acquisition and one release.

Failure path:
Stack unwinding still destroyed the session, while an empty ID failed before
acquisition.

Limitation:
This evidence covers local C++ software cleanup only. It does not verify ROS 2,
thread safety, hardware, or a physical emergency stop.

Next step:
I will complete the speaking practice and preserve the verified limits.
~~~

参考版为116词。第一次提交必须使用自己的表达。

## 14. 实际训练记录

~~~text
SESSION_DATE:
SESSION_STATUS: NOT_STARTED
PLAN_VARIANT: 120_MINUTE_OFFICIAL
BLOCK_A_MINUTES:
BREAK_A: YES / NO
BLOCK_B_MINUTES:
BREAK_B: YES / NO
BLOCK_C_MINUTES:
TOTAL_ACTIVE_MINUTES:
MODE_USED:
MATERIAL_ACCESS:
LIFE_PLAYBACK/CAPTIONS: PENDING / PENDING
TECHNICAL_PLAYBACK/CAPTIONS: PENDING / PENDING
LIFE_RECORDING_PATH:
TECHNICAL_RECORDING_PATH:
ENGLISH_LOG_PATH:
COACH_CORRECTIONS_MAX_3:
MASTERY_STATE_AFTER:
~~~

## 15. 分散复习

| 复习点 | 日期 | 任务 |
|---|---|---|
| D+3 | 2026-08-27 | 解释显式close与析构为何不重复释放 |
| D+7 | 2026-08-31 | 新场景选择unique/shared/weak |
| D+14 | 2026-09-07 | 换一种说法解释stack unwinding |
| D+30 | 2026-09-23 | 无提示完成90秒RAII说明 |

## 16. 交付前自检

- [ ] Block A不超过20分钟。
- [ ] Block B不超过70分钟。
- [ ] Block C不超过30分钟。
- [ ] 完成5分钟和10分钟休息。
- [ ] 两条视频的本地播放和字幕状态真实。
- [ ] 完成生活回答和技术总结。
- [ ] 完成至少两个技术追问。
- [ ] 完成60–90秒综合说明。
- [ ] 日志为100–140词。
- [ ] 正确说5/5和10/10。
- [ ] 没有把bad_alloc写成已通过。
- [ ] 没有把软件清理写成物理安全动作。
- [ ] 未执行项仍为PENDING或NOT_STARTED。
- [ ] 总主动时间不超过120分钟。

## 17. 正式教练入口

使用：

~~~text
W03-D03-compact-technical-English-speaking-coach-prompt-120-minute-official.md
~~~

不得使用已废弃的60分钟 Prompt。

## 18. 当前状态

~~~text
SOURCE_DAY: W03-D03
PLAN_VARIANT: 120_MINUTE_OFFICIAL
GUIDE_CREATED: YES
CODE_EVIDENCE_IMPORTED: YES
LOCAL_VIDEO_PLAYBACK/CAPTIONS: PENDING / PENDING
SPEAKING_OUTPUT: NOT_STARTED
ENGLISH_LOG: NOT_STARTED
ENGLISH_MODULE: NOT_VERIFIED
READY_TO_START_120_MINUTE_SESSION: YES
~~~
