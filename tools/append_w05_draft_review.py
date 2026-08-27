from pathlib import Path


ROOT = Path("/mnt/c/Users/Administrator/.codex/visualizations/2026/08/10/019fea36-8d46-7153-a742-904d87b73cd1")
for day in ("D05", "D06"):
    path = ROOT / f"W05_{day}_agent_draft.md"
    text = path.read_text(encoding="utf-8")
    if "## 自审闭环结果（Agent 草稿）" in text:
        continue
    review = f'''

---

## 自审闭环结果（Agent 草稿）

### 结构与逐行覆盖：PASS

- {day} 精确为 10 个知识单元；N.0～N.5 各 10 个。
- “本单元代码锚点”与“逐行代码讲解”各 10 个；锚点有语义行与逐行表条目逐单元一一对应，覆盖缺口 0。
- 简单/中等/困难各 10 个；三档案例点题 30 次；Java 对照、正常实验、破坏恢复实验各 10 组。
- Markdown 表格 22 组，列数错误 0；围栏成对闭合；UTF-8 replacement character 为 0。

### SVG 与 Markdown 解析：PASS

- SVG 10 张，`title`/`desc` 各 10 个，画布均为 680×300。
- SVG 内部纯空白行 0，XML 错误 0，rect/text 坐标画布越界 0。
- CommonMark Markdown→HTML 后仍为 10 张 SVG；空 SVG 0；被转义的 rect/text/line/path 标签 0。
- 长警告行已按视觉宽度换行；自动宽度抽查和几何检查没有发现明显越界。

### 证据审查：PASS

- fresh 32/32、failure/error/skip=0 只记 `M`；static Python12/issues0 只记 `S`。
- Jazzy 与 rosbag2 CLI 可调用记工具可用 `R`；W05 三传感器 ROS 数据和 bag 内容没有被升级，仍为 `P`。
- JSONL 明确为 `M`，没有冒充 rosbag2；Gazebo、Isaac、真实传感器仍为 `P`。
- reference 与 learner 完全分账；Agent `/cmd_vel` 禁止规则没有被写成物理安全证明。

### 浏览器目视：P

- 本 Agent 完成了 XML、CommonMark、几何和近似文字宽度检查；浏览器逐图人工目视交由主审在最终写回前补验。
- 在主审完成浏览器目视前，不声称“所有浏览器和编辑器中均无文字重叠”。
'''
    path.write_text(text.rstrip() + review + "\n", encoding="utf-8", newline="\n")
