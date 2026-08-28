# W03-D04 STL、优先队列与状态机 evidence

## 主体与来源

- 学员独立实现来源：`F:\study\workbuddy\w03_d04_workspace\d04_task_queue`。
- AI Review 后集成日期：2026-08-27。
- AI-assisted integration：复用仓库现有 `industrial::Task`；隐藏测试后门；
  拆分 CTest 场景；补状态图、直接头文件依赖和严格警告构建。
- 本文件不把 AI 集成改动记录成学员独立编码。学员需要能够逐行解释接受的改动。

## 冻结行为

- 高优先级先出。
- 同优先级按成功入队的 `sequence` FIFO。
- 空队列返回 `std::nullopt`。
- 当前排队 ID 唯一；出队后允许重新入队。
- 入队失败回滚 ID 索引，且不消耗 sequence。
- 状态机只允许白名单转换，终态不可逆，拒绝后状态不变。

## WSL 生成与运行证据

执行环境：WSL2 Ubuntu 24.04，GNU C++ 13.3.0，分支 `learning/w03-d04`。

### 配置

```bash
cmake \
  -S /home/yhs/study/industrial-robot-operations-agent/src/practice/w03/industrial_task_core \
  -B /tmp/w03_d04_integration_build
```

结果：退出码 0；配置和生成成功。

### 严格构建

```bash
cmake --build /tmp/w03_d04_integration_build --parallel 2
```

结果：退出码 0。项目通过 `-Wall -Wextra -Wpedantic -Werror` 构建；
D01～D04 的库、应用和测试目标全部生成。

### CTest 发现

```bash
ctest --test-dir /tmp/w03_d04_integration_build -N
```

结果：共发现 24 项测试，其中：

- D01～D03 回归：10 项；
- D04 队列与状态机：14 项；
- D04 已满足正式任务“至少 8 个测试”的发现数要求。

### D04 目标测试

```bash
ctest \
  --test-dir /tmp/w03_d04_integration_build \
  -R '^core[.](queue|state)_' \
  --output-on-failure
```

结果：14/14 通过，0 失败，退出码 0。

覆盖：正常优先级、同级 FIFO、空队列、重复 ID、重新入队、size 不变量、
失败回滚、成功状态路径、取消、非法跳级、相同状态、拒绝不变异和终态全封闭。

### 全量回归

```bash
ctest --test-dir /tmp/w03_d04_integration_build --output-on-failure
```

结果：24/24 通过，0 失败，退出码 0。

### 最小正常路径

```bash
/tmp/w03_d04_integration_build/queue_check
```

输出：

```text
queue_check: 4/4 assertions passed
```

结果：退出码 0。

## AI Review 后的具体修改

1. 未复制 F 盘第二套 `Task`，改为复用 D01 已冻结的值对象。
2. `std::bad_alloc` 增加直接 `<new>` 依赖，不依赖传递包含。
3. `set_inject_failure()`、`queued()` 和 sequence 观察点从公共 API 移入
   `TaskQueueTestAccess` 友元，避免测试后门污染生产接口。
4. 状态机改为“计算 allowed → 非法抛异常 → 一次赋值”，删除冗余分支。
5. 原先两个粗粒度 CTest 拆为 14 个独立 D04 场景。
6. 失败回滚测试同时验证 size、ID 索引和 sequence 未变化。
7. 新增白名单状态图与真实机器人安全边界说明。

## 尚未验收

- 两个关闭 AI 独立实现块的开始/结束时间与官方查询记录：等待学员补写。
- 学员对 AI Review 改动的逐行解释：等待口头或书面验收。
- 技术英语口述、英文开发日志和视频播放/字幕：PENDING。
- Git add、commit、push：未执行；由学员手动完成。

## 限制

- D04 实现是单线程、单进程、内存内模型。
- 算法复杂度不是硬实时保证。
- D05 才为 queue、ID set、sequence 和状态转换增加同一临界区保护。
- 普通任务队列不承载急停或真实设备安全命令。
- 本地 C++ 测试不能证明 PLC 联锁、制动器、安全门或物理能量安全。

## 技术英语前置事实

口述必须使用“问题—决策—证据—限制”结构，并只引用本文件中已实际验证的结果。
