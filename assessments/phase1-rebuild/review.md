# Phase 1 rebuild review

- Start / stop：14:00 / 16:57（3 小时，未延时）
- AI usage during assessment：0
- Raw commit：<补：git rev-parse HEAD 输出>
- Raw tests：Ran 0 tests（test_phase1_rebuild.py 未完成）→ 致命项「无任何可运行测试」
- Completed requirements：
  - phase1_rebuild.py 338 行独立骨架（领域 / Repository / 幂等 / HTTP / 异步五层齐全）
  - fingerprint：canonical JSON（sort_keys + separators + allow_nan=False）+ SHA-256
  - 状态机 ALLOWED 表、aware 检查、deadline 顺序检查
  - async run 的 RUNNING → failed/completed 闭环（2 事件序列正确）
- Repaired after raw（超出"只修 1 个 P0"计划，如实记录）：
  1. Task.status 默认值（`status: Status = Status.PENDING`）— 实测通过
  2. workstation_id strip 落盘（object.__setattr__）— 实测通过
  3. save_transition `Task.status` → `task.status` — 实测通过
  4. Event.task_id 类型对齐 UUID — 实测通过
  5. create_once if/else 二分支（首次创建在 else）— 实测首次/重放/冲突三态通过
  6. HTTP handle：POST return 缩进 + task_to_dict — 实测 POST 201 / GET 200 通过
  7. Event 构造参数对齐 — 实测通过
  8. submit 改用 _parse_aware_datetime（拒绝 naive deadline）— 实测通过
- Missing requirements：
  - 15 项测试全部缺失（致命项，未写 test_phase1_rebuild.py）
  - HTTP handle 无异常翻译（404/422/409 不返回，异常直接冒泡）— 测试 11/12/13 会挂
  - `import industrial_task_service.http_adapter` 依赖主工程包（独立目录会 import 失败）
- Documentation queries：<填>
- Debugger use：<填>
- Score：~65/100（修复后实测重评：时间/AI 8 + 领域 13 + Repo 14 + 幂等 14 + HTTP 5 + 异步 9 + 测试 0 + 证据 2）
- Fatal item：无任何可运行测试
- Phase 1 result：NOT YET（致命项未除；能力分已从 27 修复至 ~65）
- One repaired P0：create_once 首次返回 None → if/else 二分支
- Remaining backlog：
  1. 写 15 项测试（最大差距，致命项）
  2. HTTP handle 异常翻译（ValueError→422 / TaskNotFound→404 / IdempotencyConflict→409）
  3. 移除对主工程 industrial_task_service 的 import 依赖（独立空目录可跑）
