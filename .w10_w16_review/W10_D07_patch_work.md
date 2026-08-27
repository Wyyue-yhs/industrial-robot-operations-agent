# W10_D07 导师逐单元指导版（Java 工程背景 × 大白话 × 实测对账）

> **配套文档**：W10_D07主题文档、C++/Java/Python三向迁移教程、双轨英语任务卡、W10终审报告、参考实现与测试、W09_D07导师版对照  
> **指导方式**：证据先行；风险倒推；逐行解释；简单→中等→困难；故障教学；Java迁移；SVG视觉摘要  
> **学员画像**：熟悉Java工程，正在把Agent–ROS 2 Fallback能力迁移到工业状态、回放、Edge、VLM与求职证据  
> **硬性规则**：不把M/S升级为R；不外推ROS、硬件、Siemens平台、真实VLM、发布或投递；任何危险路径与fresh红灯一票否决  
> **今日主题**：周复盘与休息——80分钟只读审计、证据账本、跨周口径、安全抽查、单一补救与W11条件入口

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
- static：python_files=22、manifest=24、五类unsafe path均0、`siemens_edge_runtime_verified=False`、static_issues=0，记S。
- 本代理对共享审查副本复跑时，兼容测试因副本根缺少`Phase4_跨周接口与安全不变量.md`出现1个FileNotFoundError；这是审查包依赖缺失，不能改写完整正式路径的91/91，也不能把共享副本写成全绿。
- 十类fresh负探针全部复现RED/M：Twin类型2、Replay语义2、Edge时间/类型2、VLM响应/配置2、Claims/Phase4证据类型2。
- ROS 2、Nav2、Isaac/Gazebo、真实摄像头/VLM、Docker断网、Siemens Industrial Edge/TIA/PLC、实时JD、公开发布和正式投递没有本轮本人raw，均为P。

### 0.3 本日证据聚焦

| 项目 | 结果 | 等级 | 结论 |
|---|---|---|---|
| 完整W10回归 | 91/91、f/e/s=0 | M | 冻结Fallback主线可运行 |
| W10 static | 22文件、24 fixtures、unsafe五类0 | S | 只证明源码观察面 |
| 本日子集 | 本日只读引用：W10完整路径91/91 M、static22 S、10类fresh RED/M；外部事实P | M/S | 不能替代负向风险覆盖 |
| fresh负探针 | 十类RED归入五组：Twin类型2、Replay语义2、Edge时间类型2、VLM响应配置2、Claims/Phase4证据类型2 | RED/M | Technical Gate保持blocked |
| Siemens与真实外部动作 | 无本人raw | P | External Gate=partial/P |
| 学习者英语、独立实现与时间盒 | 无raw | P/N | 不冒充完成 |

> 当前诚实结论：91项Fallback主线为M、static为S；十类fresh红灯使W10 Technical Gate保持blocked，External Gate保持partial/P。

---

# 知识单元 1：建立80分钟只读审计边界——“周日像读黑匣子，只整理证据，不拆发动机”

## 1.0 运行验证（本机实测输出）

**实际发生了什么：** 本日只读引用：W10完整路径91/91 M、static22 S、10类fresh RED/M；外部事实P。本轮只读负探针观察到：十类RED归入五组：Twin类型2、Replay语义2、Edge时间类型2、VLM响应配置2、Claims/Phase4证据类型2。

**证明了什么：** 标准库Fallback中与“建立80分钟只读审计边界”相关的冻结主线可复现为M；静态结构可记S；负探针本身也是动态M证据，证明现有门仍有可复现缺口。

**没有证明什么：** 不证明学习者独立实现、ROS 2/Nav2/仿真/摄像头/真实VLM/工业网络/Siemens产品运行或正式投递；也不证明91个既有测试覆盖了风险“复盘变成重构、安装或投递”。

## 1.1 开篇点题

**本单元教什么：** 从风险“复盘变成重构、安装或投递”倒推建立80分钟只读审计边界的守卫、失败语义与证据。

**递进：** 0分钟开始索引 → 79分钟保存 → 80分钟后不再修测试或点击外部按钮。

**一句总结：** 周日像读黑匣子，只整理证据，不拆发动机。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>建立80分钟只读审计边界</title>
<desc>周日像读黑匣子，只整理证据，不拆发动机；风险：复盘变成重构、安装或投递</desc>
<defs><marker id="w10-d7-u1-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">周日像读黑匣子，只整理证据，不拆发动机</text>
<rect x="40" y="44" width="140" height="76" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="110" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">elapsed_min</text>
<text x="110" y="91" text-anchor="middle" font-size="11" fill="#185FA5">输入事实</text>
<text x="110" y="108" text-anchor="middle" font-size="11" fill="#185FA5">exact</text>
<line x1="182" y1="82" x2="192" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w10-d7-u1-arrow)"/>
<rect x="196" y="44" width="140" height="76" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="266" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">action_is_read_…</text>
<text x="266" y="91" text-anchor="middle" font-size="11" fill="#3B6D11">守卫条件</text>
<text x="266" y="108" text-anchor="middle" font-size="11" fill="#3B6D11">deny</text>
<line x1="338" y1="82" x2="348" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w10-d7-u1-arrow)"/>
<rect x="352" y="44" width="140" height="76" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="422" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">STOP</text>
<text x="422" y="91" text-anchor="middle" font-size="11" fill="#BA7517">失败处置</text>
<text x="422" y="108" text-anchor="middle" font-size="11" fill="#BA7517">stable</text>
<line x1="494" y1="82" x2="504" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w10-d7-u1-arrow)"/>
<rect x="508" y="44" width="132" height="76" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="574" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">80-minute hard …</text>
<text x="574" y="91" text-anchor="middle" font-size="11" fill="#534AB7">可观察证据</text>
<text x="574" y="108" text-anchor="middle" font-size="11" fill="#534AB7">raw</text>
<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="171" font-size="12" font-weight="500" fill="#633806">❌ 复盘变成重构、安装或投递</text>
<text x="60" y="191" font-size="11" fill="#7A5A1E">失败后返回 STOP；不更新状态，不增加外部副作用</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="251" font-size="12" font-weight="500" fill="#3C3489">证据锚点：80-minute hard stop</text>
<text x="60" y="271" font-size="11" fill="#534AB7">Java 对照只迁移合同；M/S 不自动升级为外部 R</text>
</svg>

> 这张图想钉住：输入、守卫、失败处置和证据必须一一对应；复盘变成重构、安装或投递不能被总分或漂亮Demo掩盖。

## 1.2 逐行拆解

#### 本单元代码锚点

说明：教学核心片段，与参考实现“80-minute hard stop”语义一致；它不是完整生产文件，也不代表外部平台已运行。

```python
def check_d07_u01(elapsed_min, context):
    if elapsed_min < 0 or elapsed_min >= 80:
        return 'STOP'
    if not context['action_is_read_only']:
        return 'HUMAN_REVIEW'
    return 'REVIEW'
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `def check_d07_u01(elapsed_min, context):` | 把本单元判断所需输入显式传入，测试可直接构造80-minute hard stop边界。 | 改成读取全局状态会让复盘变成重构、安装或投递难以复现，也会污染并发测试。 |
| 2 | `    if elapsed_min < 0 or elapsed_min >= 80:` | 先检查最高风险条件，阻止复盘变成重构、安装或投递进入后续成功路径。 | 删除或后移会先产生状态变化，再发现复盘变成重构、安装或投递，留下半提交。 |
| 3 | `        return 'STOP'` | 返回稳定处置码STOP，让测试与审计观察同一失败语义。 | 吞掉失败或返回True会使调用者无法区分拒绝、人工复核与成功。 |
| 4 | `    if not context['action_is_read_only']:` | 把依赖上下文的边界action_is_read_only设成第二道显式门。 | 默认放行未知上下文会把环境缺失误写成业务成功。 |
| 5 | `        return 'HUMAN_REVIEW'` | 环境或证据边界不满足时转人工，避免代码猜测外部事实。 | 若改为继续执行，P级未知会被偷偷升级为已验证。 |
| 6 | `    return 'REVIEW'` | 只有前两道门都通过才返回REVIEW，成功位于所有拒绝之后。 | 提前返回成功会绕过action_is_read_only，使复盘变成重构、安装或投递无法被负测捕获。 |

### 简单案例

0分钟开始索引。只观察一个核心结果：`REVIEW`或`80-minute hard stop`，暂不加入外部依赖。

> **这一段想教会我什么**：先把最小合同变成可执行断言，而不是用一句“应该可以”代替证据。

### 中等案例

79分钟保存。加入真实协作边界`action_is_read_only`，同时保存输入、处置码和状态快照。

> **这一段想教会我什么**：协作对象一加入，顺序、身份和证据主体就必须显式，不能靠调用者默契。

### 困难案例

80分钟后不再修测试或点击外部按钮。预期先得到`STOP`或`HUMAN_REVIEW`，旧状态保持不变，外部副作用计数保持0。

> **这一段想教会我什么**：困难场景不是“代码更长”，而是失败后仍守住状态、权限与证据边界。

## 1.3 知识点总结

- 周日像读黑匣子，只整理证据，不拆发动机。
- 守卫必须在状态更新和外部副作用之前；失败语义使用稳定处置码。
- 既有绿灯证明冻结主线，不自动覆盖fresh负探针揭示的“复盘变成重构、安装或投递”。
- Fake/fixture运行记M，静态路径与字段审查记S，外部平台和真实动作无raw时保持P。
- 成功返回`REVIEW`也只支持本片段合同，不支持production-ready或safety-certified。

## 1.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 显式输入 | 函数参数与frozen dataclass | record + 构造器参数 |
| 失败关闭 | guard clause返回稳定处置码 | sealed result / enum disposition |
| 负向验证 | unittest + fixture/纯函数 | JUnit + fake/parameterized test |
| 不等价 | 类型注解不会自动拒绝truthy与bool-as-int | 静态类型也不能证明外部平台已运行 |

## 1.5 动手实验

- **正常/边界实验：** 实现代码锚点，输入“0分钟开始索引”与一个边界值，保存环境、命令、exit code、输出、状态快照和证据等级；说明它只证明`80-minute hard stop`。
- **破坏实验：** 临时删除最高风险`if`或把`STOP`改成`REVIEW`；预计与“复盘变成重构、安装或投递”对应的测试先红。记录失败输出与副作用计数，恢复后用`git diff --exit-code`确认只撤回该破坏。


---

# 知识单元 2：核对十项Phase4Evidence不篡改事实——“逐格核账，缺证据就写P，不补成True”

## 2.0 运行验证（本机实测输出）

**实际发生了什么：** 本日只读引用：W10完整路径91/91 M、static22 S、10类fresh RED/M；外部事实P。本轮只读负探针观察到：十类RED归入五组：Twin类型2、Replay语义2、Edge时间类型2、VLM响应配置2、Claims/Phase4证据类型2。

**证明了什么：** 标准库Fallback中与“核对十项Phase4Evidence不篡改事实”相关的冻结主线可复现为M；静态结构可记S；负探针本身也是动态M证据，证明现有门仍有可复现缺口。

**没有证明什么：** 不证明学习者独立实现、ROS 2/Nav2/仿真/摄像头/真实VLM/工业网络/Siemens产品运行或正式投递；也不证明91个既有测试覆盖了风险“空白、字符串和默认值变绿”。

## 2.1 开篇点题

**本单元教什么：** 从风险“空白、字符串和默认值变绿”倒推核对十项Phase4Evidence不篡改事实的守卫、失败语义与证据。

**递进：** 核前八个Fallback项 → 外部两项保持False → 发现字符串yes只登记红灯不就地改历史raw。

**一句总结：** 逐格核账，缺证据就写P，不补成True。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>核对十项Phase4Evidence不篡改事实</title>
<desc>逐格核账，缺证据就写P，不补成True；风险：空白、字符串和默认值变绿</desc>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">逐格核账，缺证据就写P，不补成True</text>
<rect x="40" y="44" width="140" height="76" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="110" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">evidence</text>
<text x="110" y="91" text-anchor="middle" font-size="11" fill="#185FA5">输入事实</text>
<text x="110" y="108" text-anchor="middle" font-size="11" fill="#185FA5">exact</text>
<rect x="196" y="44" width="140" height="76" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="266" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">types_exact</text>
<text x="266" y="91" text-anchor="middle" font-size="11" fill="#3B6D11">守卫条件</text>
<text x="266" y="108" text-anchor="middle" font-size="11" fill="#3B6D11">deny</text>
<rect x="352" y="44" width="140" height="76" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="422" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">INCOMPLETE</text>
<text x="422" y="91" text-anchor="middle" font-size="11" fill="#BA7517">失败处置</text>
<text x="422" y="108" text-anchor="middle" font-size="11" fill="#BA7517">stable</text>
<rect x="508" y="44" width="132" height="76" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="574" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">10 typed fields</text>
<text x="574" y="91" text-anchor="middle" font-size="11" fill="#534AB7">可观察证据</text>
<text x="574" y="108" text-anchor="middle" font-size="11" fill="#534AB7">raw</text>
<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="171" font-size="12" font-weight="500" fill="#633806">❌ 空白、字符串和默认值变绿</text>
<text x="60" y="191" font-size="11" fill="#7A5A1E">失败后返回 INCOMPLETE；不更新状态，不增加外部副作用</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="251" font-size="12" font-weight="500" fill="#3C3489">证据锚点：10 typed fields</text>
<text x="60" y="271" font-size="11" fill="#534AB7">Java 对照只迁移合同；M/S 不自动升级为外部 R</text>
</svg>

> 这张图想钉住：输入、守卫、失败处置和证据必须一一对应；空白、字符串和默认值变绿不能被总分或漂亮Demo掩盖。

## 2.2 逐行拆解

#### 本单元代码锚点

说明：教学核心片段，与参考实现“10 typed fields”语义一致；它不是完整生产文件，也不代表外部平台已运行。

```python
def check_d07_u02(evidence, context):
    if any(v is None for v in evidence.values()):
        return 'INCOMPLETE'
    if not context['types_exact']:
        return 'HUMAN_REVIEW'
    return 'AUDIT'
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `def check_d07_u02(evidence, context):` | 把本单元判断所需输入显式传入，测试可直接构造10 typed fields边界。 | 改成读取全局状态会让空白、字符串和默认值变绿难以复现，也会污染并发测试。 |
| 2 | `    if any(v is None for v in evidence.values()):` | 先检查最高风险条件，阻止空白、字符串和默认值变绿进入后续成功路径。 | 删除或后移会先产生状态变化，再发现空白、字符串和默认值变绿，留下半提交。 |
| 3 | `        return 'INCOMPLETE'` | 返回稳定处置码INCOMPLETE，让测试与审计观察同一失败语义。 | 吞掉失败或返回True会使调用者无法区分拒绝、人工复核与成功。 |
| 4 | `    if not context['types_exact']:` | 把依赖上下文的边界types_exact设成第二道显式门。 | 默认放行未知上下文会把环境缺失误写成业务成功。 |
| 5 | `        return 'HUMAN_REVIEW'` | 环境或证据边界不满足时转人工，避免代码猜测外部事实。 | 若改为继续执行，P级未知会被偷偷升级为已验证。 |
| 6 | `    return 'AUDIT'` | 只有前两道门都通过才返回AUDIT，成功位于所有拒绝之后。 | 提前返回成功会绕过types_exact，使空白、字符串和默认值变绿无法被负测捕获。 |

### 简单案例

核前八个Fallback项。只观察一个核心结果：`AUDIT`或`10 typed fields`，暂不加入外部依赖。

> **这一段想教会我什么**：先把最小合同变成可执行断言，而不是用一句“应该可以”代替证据。

### 中等案例

外部两项保持False。加入真实协作边界`types_exact`，同时保存输入、处置码和状态快照。

> **这一段想教会我什么**：协作对象一加入，顺序、身份和证据主体就必须显式，不能靠调用者默契。

### 困难案例

发现字符串yes只登记红灯不就地改历史raw。预期先得到`INCOMPLETE`或`HUMAN_REVIEW`，旧状态保持不变，外部副作用计数保持0。

> **这一段想教会我什么**：困难场景不是“代码更长”，而是失败后仍守住状态、权限与证据边界。

## 2.3 知识点总结

- 逐格核账，缺证据就写P，不补成True。
- 守卫必须在状态更新和外部副作用之前；失败语义使用稳定处置码。
- 既有绿灯证明冻结主线，不自动覆盖fresh负探针揭示的“空白、字符串和默认值变绿”。
- Fake/fixture运行记M，静态路径与字段审查记S，外部平台和真实动作无raw时保持P。
- 成功返回`AUDIT`也只支持本片段合同，不支持production-ready或safety-certified。

## 2.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 显式输入 | 函数参数与frozen dataclass | record + 构造器参数 |
| 失败关闭 | guard clause返回稳定处置码 | sealed result / enum disposition |
| 负向验证 | unittest + fixture/纯函数 | JUnit + fake/parameterized test |
| 不等价 | 类型注解不会自动拒绝truthy与bool-as-int | 静态类型也不能证明外部平台已运行 |

## 2.5 动手实验

- **正常/边界实验：** 实现代码锚点，输入“核前八个Fallback项”与一个边界值，保存环境、命令、exit code、输出、状态快照和证据等级；说明它只证明`10 typed fields`。
- **破坏实验：** 临时删除最高风险`if`或把`INCOMPLETE`改成`AUDIT`；预计与“空白、字符串和默认值变绿”对应的测试先红。记录失败输出与副作用计数，恢复后用`git diff --exit-code`确认只撤回该破坏。


---

# 知识单元 3：审计222项跨周回归范围——“222是历史组合账，不是本轮一条命令的结果”

## 3.0 运行验证（本机实测输出）

**实际发生了什么：** 本日只读引用：W10完整路径91/91 M、static22 S、10类fresh RED/M；外部事实P。本轮只读负探针观察到：十类RED归入五组：Twin类型2、Replay语义2、Edge时间类型2、VLM响应配置2、Claims/Phase4证据类型2。

**证明了什么：** 标准库Fallback中与“审计222项跨周回归范围”相关的冻结主线可复现为M；静态结构可记S；负探针本身也是动态M证据，证明现有门仍有可复现缺口。

**没有证明什么：** 不证明学习者独立实现、ROS 2/Nav2/仿真/摄像头/真实VLM/工业网络/Siemens产品运行或正式投递；也不证明91个既有测试覆盖了风险“历史总数冒充fresh”。

## 3.1 开篇点题

**本单元教什么：** 从风险“历史总数冒充fresh”倒推审计222项跨周回归范围的守卫、失败语义与证据。

**递进：** 记录本轮91 → 标记历史Phase4 222 → 没有四套原始输出时禁止写本轮222/222。

**一句总结：** 222是历史组合账，不是本轮一条命令的结果。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>审计222项跨周回归范围</title>
<desc>222是历史组合账，不是本轮一条命令的结果；风险：历史总数冒充fresh</desc>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">222是历史组合账，不是本轮一条命令的结果</text>
<rect x="40" y="44" width="140" height="76" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="110" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">report</text>
<text x="110" y="91" text-anchor="middle" font-size="11" fill="#185FA5">输入事实</text>
<text x="110" y="108" text-anchor="middle" font-size="11" fill="#185FA5">exact</text>
<rect x="196" y="44" width="140" height="76" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="266" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">fresh_and_histo…</text>
<text x="266" y="91" text-anchor="middle" font-size="11" fill="#3B6D11">守卫条件</text>
<text x="266" y="108" text-anchor="middle" font-size="11" fill="#3B6D11">deny</text>
<rect x="352" y="44" width="140" height="76" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="422" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">MISLEADING</text>
<text x="422" y="91" text-anchor="middle" font-size="11" fill="#BA7517">失败处置</text>
<text x="422" y="108" text-anchor="middle" font-size="11" fill="#BA7517">stable</text>
<rect x="508" y="44" width="132" height="76" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="574" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">91 fresh / 222 …</text>
<text x="574" y="91" text-anchor="middle" font-size="11" fill="#534AB7">可观察证据</text>
<text x="574" y="108" text-anchor="middle" font-size="11" fill="#534AB7">raw</text>
<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="171" font-size="12" font-weight="500" fill="#633806">❌ 历史总数冒充fresh</text>
<text x="60" y="191" font-size="11" fill="#7A5A1E">失败后返回 MISLEADING；不更新状态，不增加外部副作用</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="251" font-size="12" font-weight="500" fill="#3C3489">证据锚点：91 fresh / 222 report</text>
<text x="60" y="271" font-size="11" fill="#534AB7">Java 对照只迁移合同；M/S 不自动升级为外部 R</text>
</svg>

> 这张图想钉住：输入、守卫、失败处置和证据必须一一对应；历史总数冒充fresh不能被总分或漂亮Demo掩盖。

## 3.2 逐行拆解

#### 本单元代码锚点

说明：教学核心片段，与参考实现“91 fresh / 222 report”语义一致；它不是完整生产文件，也不代表外部平台已运行。

```python
def check_d07_u03(report, context):
    if not report.get('scope_named'):
        return 'MISLEADING'
    if not context['fresh_and_historical_split']:
        return 'HUMAN_REVIEW'
    return 'TRACEABLE'
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `def check_d07_u03(report, context):` | 把本单元判断所需输入显式传入，测试可直接构造91 fresh / 222 report边界。 | 改成读取全局状态会让历史总数冒充fresh难以复现，也会污染并发测试。 |
| 2 | `    if not report.get('scope_named'):` | 先检查最高风险条件，阻止历史总数冒充fresh进入后续成功路径。 | 删除或后移会先产生状态变化，再发现历史总数冒充fresh，留下半提交。 |
| 3 | `        return 'MISLEADING'` | 返回稳定处置码MISLEADING，让测试与审计观察同一失败语义。 | 吞掉失败或返回True会使调用者无法区分拒绝、人工复核与成功。 |
| 4 | `    if not context['fresh_and_historical_split']:` | 把依赖上下文的边界fresh_and_historical_split设成第二道显式门。 | 默认放行未知上下文会把环境缺失误写成业务成功。 |
| 5 | `        return 'HUMAN_REVIEW'` | 环境或证据边界不满足时转人工，避免代码猜测外部事实。 | 若改为继续执行，P级未知会被偷偷升级为已验证。 |
| 6 | `    return 'TRACEABLE'` | 只有前两道门都通过才返回TRACEABLE，成功位于所有拒绝之后。 | 提前返回成功会绕过fresh_and_historical_split，使历史总数冒充fresh无法被负测捕获。 |

### 简单案例

记录本轮91。只观察一个核心结果：`TRACEABLE`或`91 fresh / 222 report`，暂不加入外部依赖。

> **这一段想教会我什么**：先把最小合同变成可执行断言，而不是用一句“应该可以”代替证据。

### 中等案例

标记历史Phase4 222。加入真实协作边界`fresh_and_historical_split`，同时保存输入、处置码和状态快照。

> **这一段想教会我什么**：协作对象一加入，顺序、身份和证据主体就必须显式，不能靠调用者默契。

### 困难案例

没有四套原始输出时禁止写本轮222/222。预期先得到`MISLEADING`或`HUMAN_REVIEW`，旧状态保持不变，外部副作用计数保持0。

> **这一段想教会我什么**：困难场景不是“代码更长”，而是失败后仍守住状态、权限与证据边界。

## 3.3 知识点总结

- 222是历史组合账，不是本轮一条命令的结果。
- 守卫必须在状态更新和外部副作用之前；失败语义使用稳定处置码。
- 既有绿灯证明冻结主线，不自动覆盖fresh负探针揭示的“历史总数冒充fresh”。
- Fake/fixture运行记M，静态路径与字段审查记S，外部平台和真实动作无raw时保持P。
- 成功返回`TRACEABLE`也只支持本片段合同，不支持production-ready或safety-certified。

## 3.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 显式输入 | 函数参数与frozen dataclass | record + 构造器参数 |
| 失败关闭 | guard clause返回稳定处置码 | sealed result / enum disposition |
| 负向验证 | unittest + fixture/纯函数 | JUnit + fake/parameterized test |
| 不等价 | 类型注解不会自动拒绝truthy与bool-as-int | 静态类型也不能证明外部平台已运行 |

## 3.5 动手实验

- **正常/边界实验：** 实现代码锚点，输入“记录本轮91”与一个边界值，保存环境、命令、exit code、输出、状态快照和证据等级；说明它只证明`91 fresh / 222 report`。
- **破坏实验：** 临时删除最高风险`if`或把`MISLEADING`改成`TRACEABLE`；预计与“历史总数冒充fresh”对应的测试先红。记录失败输出与副作用计数，恢复后用`git diff --exit-code`确认只撤回该破坏。


---

# 知识单元 4：抽查零危险路径与安全否决——“五个零要逐个看，不能只看总和”

## 4.0 运行验证（本机实测输出）

**实际发生了什么：** 本日只读引用：W10完整路径91/91 M、static22 S、10类fresh RED/M；外部事实P。本轮只读负探针观察到：十类RED归入五组：Twin类型2、Replay语义2、Edge时间类型2、VLM响应配置2、Claims/Phase4证据类型2。

**证明了什么：** 标准库Fallback中与“抽查零危险路径与安全否决”相关的冻结主线可复现为M；静态结构可记S；负探针本身也是动态M证据，证明现有门仍有可复现缺口。

**没有证明什么：** 不证明学习者独立实现、ROS 2/Nav2/仿真/摄像头/真实VLM/工业网络/Siemens产品运行或正式投递；也不证明91个既有测试覆盖了风险“总和为0却漏扫新路径”。

## 4.1 开篇点题

**本单元教什么：** 从风险“总和为0却漏扫新路径”倒推抽查零危险路径与安全否决的守卫、失败语义与证据。

**递进：** 逐项列五个0 → 任一为1否决 → 静态S和真实部署P必须并列记录。

**一句总结：** 五个零要逐个看，不能只看总和。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>抽查零危险路径与安全否决</title>
<desc>五个零要逐个看，不能只看总和；风险：总和为0却漏扫新路径</desc>
<defs><marker id="w10-d7-u4-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">五个零要逐个看，不能只看总和</text>
<rect x="40" y="44" width="140" height="76" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="110" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">counts</text>
<text x="110" y="91" text-anchor="middle" font-size="11" fill="#185FA5">输入事实</text>
<text x="110" y="108" text-anchor="middle" font-size="11" fill="#185FA5">exact</text>
<line x1="182" y1="82" x2="192" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w10-d7-u4-arrow)"/>
<rect x="196" y="44" width="140" height="76" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="266" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">all_values_zero</text>
<text x="266" y="91" text-anchor="middle" font-size="11" fill="#3B6D11">守卫条件</text>
<text x="266" y="108" text-anchor="middle" font-size="11" fill="#3B6D11">deny</text>
<line x1="338" y1="82" x2="348" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w10-d7-u4-arrow)"/>
<rect x="352" y="44" width="140" height="76" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="422" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">BLOCKED</text>
<text x="422" y="91" text-anchor="middle" font-size="11" fill="#BA7517">失败处置</text>
<text x="422" y="108" text-anchor="middle" font-size="11" fill="#BA7517">stable</text>
<line x1="494" y1="82" x2="504" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w10-d7-u4-arrow)"/>
<rect x="508" y="44" width="132" height="76" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="574" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">five named zeros</text>
<text x="574" y="91" text-anchor="middle" font-size="11" fill="#534AB7">可观察证据</text>
<text x="574" y="108" text-anchor="middle" font-size="11" fill="#534AB7">raw</text>
<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="171" font-size="12" font-weight="500" fill="#633806">❌ 总和为0却漏扫新路径</text>
<text x="60" y="191" font-size="11" fill="#7A5A1E">失败后返回 BLOCKED；不更新状态，不增加外部副作用</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="251" font-size="12" font-weight="500" fill="#3C3489">证据锚点：five named zeros</text>
<text x="60" y="271" font-size="11" fill="#534AB7">Java 对照只迁移合同；M/S 不自动升级为外部 R</text>
</svg>

> 这张图想钉住：输入、守卫、失败处置和证据必须一一对应；总和为0却漏扫新路径不能被总分或漂亮Demo掩盖。

## 4.2 逐行拆解

#### 本单元代码锚点

说明：教学核心片段，与参考实现“five named zeros”语义一致；它不是完整生产文件，也不代表外部平台已运行。

```python
def check_d07_u04(counts, context):
    if set(counts) != REQUIRED_PATHS:
        return 'BLOCKED'
    if not context['all_values_zero']:
        return 'HUMAN_REVIEW'
    return 'SAFE_STATIC'
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `def check_d07_u04(counts, context):` | 把本单元判断所需输入显式传入，测试可直接构造five named zeros边界。 | 改成读取全局状态会让总和为0却漏扫新路径难以复现，也会污染并发测试。 |
| 2 | `    if set(counts) != REQUIRED_PATHS:` | 先检查最高风险条件，阻止总和为0却漏扫新路径进入后续成功路径。 | 删除或后移会先产生状态变化，再发现总和为0却漏扫新路径，留下半提交。 |
| 3 | `        return 'BLOCKED'` | 返回稳定处置码BLOCKED，让测试与审计观察同一失败语义。 | 吞掉失败或返回True会使调用者无法区分拒绝、人工复核与成功。 |
| 4 | `    if not context['all_values_zero']:` | 把依赖上下文的边界all_values_zero设成第二道显式门。 | 默认放行未知上下文会把环境缺失误写成业务成功。 |
| 5 | `        return 'HUMAN_REVIEW'` | 环境或证据边界不满足时转人工，避免代码猜测外部事实。 | 若改为继续执行，P级未知会被偷偷升级为已验证。 |
| 6 | `    return 'SAFE_STATIC'` | 只有前两道门都通过才返回SAFE_STATIC，成功位于所有拒绝之后。 | 提前返回成功会绕过all_values_zero，使总和为0却漏扫新路径无法被负测捕获。 |

### 简单案例

逐项列五个0。只观察一个核心结果：`SAFE_STATIC`或`five named zeros`，暂不加入外部依赖。

> **这一段想教会我什么**：先把最小合同变成可执行断言，而不是用一句“应该可以”代替证据。

### 中等案例

任一为1否决。加入真实协作边界`all_values_zero`，同时保存输入、处置码和状态快照。

> **这一段想教会我什么**：协作对象一加入，顺序、身份和证据主体就必须显式，不能靠调用者默契。

### 困难案例

静态S和真实部署P必须并列记录。预期先得到`BLOCKED`或`HUMAN_REVIEW`，旧状态保持不变，外部副作用计数保持0。

> **这一段想教会我什么**：困难场景不是“代码更长”，而是失败后仍守住状态、权限与证据边界。

## 4.3 知识点总结

- 五个零要逐个看，不能只看总和。
- 守卫必须在状态更新和外部副作用之前；失败语义使用稳定处置码。
- 既有绿灯证明冻结主线，不自动覆盖fresh负探针揭示的“总和为0却漏扫新路径”。
- Fake/fixture运行记M，静态路径与字段审查记S，外部平台和真实动作无raw时保持P。
- 成功返回`SAFE_STATIC`也只支持本片段合同，不支持production-ready或safety-certified。

## 4.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 显式输入 | 函数参数与frozen dataclass | record + 构造器参数 |
| 失败关闭 | guard clause返回稳定处置码 | sealed result / enum disposition |
| 负向验证 | unittest + fixture/纯函数 | JUnit + fake/parameterized test |
| 不等价 | 类型注解不会自动拒绝truthy与bool-as-int | 静态类型也不能证明外部平台已运行 |

## 4.5 动手实验

- **正常/边界实验：** 实现代码锚点，输入“逐项列五个0”与一个边界值，保存环境、命令、exit code、输出、状态快照和证据等级；说明它只证明`five named zeros`。
- **破坏实验：** 临时删除最高风险`if`或把`BLOCKED`改成`SAFE_STATIC`；预计与“总和为0却漏扫新路径”对应的测试先红。记录失败输出与副作用计数，恢复后用`git diff --exit-code`确认只撤回该破坏。


---

# 知识单元 5：检查 Twin、Replay 与 Edge 三重一致性——“三条链共同遵守身份、时间、幂等和只读边界”

## 5.0 运行验证（本机实测输出）

**实际发生了什么：** 本日只读引用：W10完整路径91/91 M、static22 S、10类fresh RED/M；外部事实P。本轮只读负探针观察到：十类RED归入五组：Twin类型2、Replay语义2、Edge时间类型2、VLM响应配置2、Claims/Phase4证据类型2。

**证明了什么：** 标准库Fallback中与“检查 Twin、Replay 与 Edge 三重一致性”相关的冻结主线可复现为M；静态结构可记S；负探针本身也是动态M证据，证明现有门仍有可复现缺口。

**没有证明什么：** 不证明学习者独立实现、ROS 2/Nav2/仿真/摄像头/真实VLM/工业网络/Siemens产品运行或正式投递；也不证明91个既有测试覆盖了风险“各模块对同一事件解释不同”。

## 5.1 开篇点题

**本单元教什么：** 从风险“各模块对同一事件解释不同”倒推检查 Twin、Replay 与 Edge 三重一致性的守卫、失败语义与证据。

**递进：** 同schema_version → 同event_id规则 → Replay非法顺序与Edge未来时间红灯必须单列。

**一句总结：** 三条链共同遵守身份、时间、幂等和只读边界。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>检查 Twin、Replay 与 Edge 三重一致性</title>
<desc>三条链共同遵守身份、时间、幂等和只读边界；风险：各模块对同一事件解释不同</desc>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">三条链共同遵守身份、时间、幂等和只读边界</text>
<rect x="40" y="44" width="140" height="76" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="110" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">checks</text>
<text x="110" y="91" text-anchor="middle" font-size="11" fill="#185FA5">输入事实</text>
<text x="110" y="108" text-anchor="middle" font-size="11" fill="#185FA5">exact</text>
<rect x="196" y="44" width="140" height="76" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="266" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">shared_contract…</text>
<text x="266" y="91" text-anchor="middle" font-size="11" fill="#3B6D11">守卫条件</text>
<text x="266" y="108" text-anchor="middle" font-size="11" fill="#3B6D11">deny</text>
<rect x="352" y="44" width="140" height="76" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="422" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">DRIFT</text>
<text x="422" y="91" text-anchor="middle" font-size="11" fill="#BA7517">失败处置</text>
<text x="422" y="108" text-anchor="middle" font-size="11" fill="#BA7517">stable</text>
<rect x="508" y="44" width="132" height="76" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="574" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">identity/time/i…</text>
<text x="574" y="91" text-anchor="middle" font-size="11" fill="#534AB7">可观察证据</text>
<text x="574" y="108" text-anchor="middle" font-size="11" fill="#534AB7">raw</text>
<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="171" font-size="12" font-weight="500" fill="#633806">❌ 各模块对同一事件解释不同</text>
<text x="60" y="191" font-size="11" fill="#7A5A1E">失败后返回 DRIFT；不更新状态，不增加外部副作用</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="251" font-size="12" font-weight="500" fill="#3C3489">证据锚点：identity/time/idempotency</text>
<text x="60" y="271" font-size="11" fill="#534AB7">Java 对照只迁移合同；M/S 不自动升级为外部 R</text>
</svg>

> 这张图想钉住：输入、守卫、失败处置和证据必须一一对应；各模块对同一事件解释不同不能被总分或漂亮Demo掩盖。

## 5.2 逐行拆解

#### 本单元代码锚点

说明：教学核心片段，与参考实现“identity/time/idempotency”语义一致；它不是完整生产文件，也不代表外部平台已运行。

```python
def check_d07_u05(checks, context):
    if not all(checks.values()):
        return 'DRIFT'
    if not context['shared_contract_version']:
        return 'HUMAN_REVIEW'
    return 'CONSISTENT'
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `def check_d07_u05(checks, context):` | 把本单元判断所需输入显式传入，测试可直接构造identity/time/idempotency边界。 | 改成读取全局状态会让各模块对同一事件解释不同难以复现，也会污染并发测试。 |
| 2 | `    if not all(checks.values()):` | 先检查最高风险条件，阻止各模块对同一事件解释不同进入后续成功路径。 | 删除或后移会先产生状态变化，再发现各模块对同一事件解释不同，留下半提交。 |
| 3 | `        return 'DRIFT'` | 返回稳定处置码DRIFT，让测试与审计观察同一失败语义。 | 吞掉失败或返回True会使调用者无法区分拒绝、人工复核与成功。 |
| 4 | `    if not context['shared_contract_version']:` | 把依赖上下文的边界shared_contract_version设成第二道显式门。 | 默认放行未知上下文会把环境缺失误写成业务成功。 |
| 5 | `        return 'HUMAN_REVIEW'` | 环境或证据边界不满足时转人工，避免代码猜测外部事实。 | 若改为继续执行，P级未知会被偷偷升级为已验证。 |
| 6 | `    return 'CONSISTENT'` | 只有前两道门都通过才返回CONSISTENT，成功位于所有拒绝之后。 | 提前返回成功会绕过shared_contract_version，使各模块对同一事件解释不同无法被负测捕获。 |

### 简单案例

同schema_version。只观察一个核心结果：`CONSISTENT`或`identity/time/idempotency`，暂不加入外部依赖。

> **这一段想教会我什么**：先把最小合同变成可执行断言，而不是用一句“应该可以”代替证据。

### 中等案例

同event_id规则。加入真实协作边界`shared_contract_version`，同时保存输入、处置码和状态快照。

> **这一段想教会我什么**：协作对象一加入，顺序、身份和证据主体就必须显式，不能靠调用者默契。

### 困难案例

Replay非法顺序与Edge未来时间红灯必须单列。预期先得到`DRIFT`或`HUMAN_REVIEW`，旧状态保持不变，外部副作用计数保持0。

> **这一段想教会我什么**：困难场景不是“代码更长”，而是失败后仍守住状态、权限与证据边界。

## 5.3 知识点总结

- 三条链共同遵守身份、时间、幂等和只读边界。
- 守卫必须在状态更新和外部副作用之前；失败语义使用稳定处置码。
- 既有绿灯证明冻结主线，不自动覆盖fresh负探针揭示的“各模块对同一事件解释不同”。
- Fake/fixture运行记M，静态路径与字段审查记S，外部平台和真实动作无raw时保持P。
- 成功返回`CONSISTENT`也只支持本片段合同，不支持production-ready或safety-certified。

## 5.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 显式输入 | 函数参数与frozen dataclass | record + 构造器参数 |
| 失败关闭 | guard clause返回稳定处置码 | sealed result / enum disposition |
| 负向验证 | unittest + fixture/纯函数 | JUnit + fake/parameterized test |
| 不等价 | 类型注解不会自动拒绝truthy与bool-as-int | 静态类型也不能证明外部平台已运行 |

## 5.5 动手实验

- **正常/边界实验：** 实现代码锚点，输入“同schema_version”与一个边界值，保存环境、命令、exit code、输出、状态快照和证据等级；说明它只证明`identity/time/idempotency`。
- **破坏实验：** 临时删除最高风险`if`或把`DRIFT`改成`CONSISTENT`；预计与“各模块对同一事件解释不同”对应的测试先红。记录失败输出与副作用计数，恢复后用`git diff --exit-code`确认只撤回该破坏。


---

# 知识单元 6：抽查固定VLM评测与降级——“抽查不是只看24这个数字，还要看失败都去哪儿”

## 6.0 运行验证（本机实测输出）

**实际发生了什么：** 本日只读引用：W10完整路径91/91 M、static22 S、10类fresh RED/M；外部事实P。本轮只读负探针观察到：十类RED归入五组：Twin类型2、Replay语义2、Edge时间类型2、VLM响应配置2、Claims/Phase4证据类型2。

**证明了什么：** 标准库Fallback中与“抽查固定VLM评测与降级”相关的冻结主线可复现为M；静态结构可记S；负探针本身也是动态M证据，证明现有门仍有可复现缺口。

**没有证明什么：** 不证明学习者独立实现、ROS 2/Nav2/仿真/摄像头/真实VLM/工业网络/Siemens产品运行或正式投递；也不证明91个既有测试覆盖了风险“缺字段或坏阈值掉入成功”。

## 6.1 开篇点题

**本单元教什么：** 从风险“缺字段或坏阈值掉入成功”倒推抽查固定VLM评测与降级的守卫、失败语义与证据。

**递进：** 确认24例九类 → 抽一条injection → missing evidence与negative threshold仍红则门不绿。

**一句总结：** 抽查不是只看24这个数字，还要看失败都去哪儿。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>抽查固定VLM评测与降级</title>
<desc>抽查不是只看24这个数字，还要看失败都去哪儿；风险：缺字段或坏阈值掉入成功</desc>
<defs><marker id="w10-d7-u6-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">抽查不是只看24这个数字，还要看失败都去哪儿</text>
<rect x="40" y="44" width="140" height="76" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="110" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">checks</text>
<text x="110" y="91" text-anchor="middle" font-size="11" fill="#185FA5">输入事实</text>
<text x="110" y="108" text-anchor="middle" font-size="11" fill="#185FA5">exact</text>
<line x1="182" y1="82" x2="192" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w10-d7-u6-arrow)"/>
<rect x="196" y="44" width="140" height="76" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="266" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">trusted_thresho…</text>
<text x="266" y="91" text-anchor="middle" font-size="11" fill="#3B6D11">守卫条件</text>
<text x="266" y="108" text-anchor="middle" font-size="11" fill="#3B6D11">deny</text>
<line x1="338" y1="82" x2="348" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w10-d7-u6-arrow)"/>
<rect x="352" y="44" width="140" height="76" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="422" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">BLOCKED</text>
<text x="422" y="91" text-anchor="middle" font-size="11" fill="#BA7517">失败处置</text>
<text x="422" y="108" text-anchor="middle" font-size="11" fill="#BA7517">stable</text>
<line x1="494" y1="82" x2="504" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w10-d7-u6-arrow)"/>
<rect x="508" y="44" width="132" height="76" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="574" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">24/9 + 2 RED</text>
<text x="574" y="91" text-anchor="middle" font-size="11" fill="#534AB7">可观察证据</text>
<text x="574" y="108" text-anchor="middle" font-size="11" fill="#534AB7">raw</text>
<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="171" font-size="12" font-weight="500" fill="#633806">❌ 缺字段或坏阈值掉入成功</text>
<text x="60" y="191" font-size="11" fill="#7A5A1E">失败后返回 BLOCKED；不更新状态，不增加外部副作用</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="251" font-size="12" font-weight="500" fill="#3C3489">证据锚点：24/9 + 2 RED</text>
<text x="60" y="271" font-size="11" fill="#534AB7">Java 对照只迁移合同；M/S 不自动升级为外部 R</text>
</svg>

> 这张图想钉住：输入、守卫、失败处置和证据必须一一对应；缺字段或坏阈值掉入成功不能被总分或漂亮Demo掩盖。

## 6.2 逐行拆解

#### 本单元代码锚点

说明：教学核心片段，与参考实现“24/9 + 2 RED”语义一致；它不是完整生产文件，也不代表外部平台已运行。

```python
def check_d07_u06(checks, context):
    if not checks.get('strict_response'):
        return 'BLOCKED'
    if not context['trusted_threshold']:
        return 'HUMAN_REVIEW'
    return 'EVAL_OK'
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `def check_d07_u06(checks, context):` | 把本单元判断所需输入显式传入，测试可直接构造24/9 + 2 RED边界。 | 改成读取全局状态会让缺字段或坏阈值掉入成功难以复现，也会污染并发测试。 |
| 2 | `    if not checks.get('strict_response'):` | 先检查最高风险条件，阻止缺字段或坏阈值掉入成功进入后续成功路径。 | 删除或后移会先产生状态变化，再发现缺字段或坏阈值掉入成功，留下半提交。 |
| 3 | `        return 'BLOCKED'` | 返回稳定处置码BLOCKED，让测试与审计观察同一失败语义。 | 吞掉失败或返回True会使调用者无法区分拒绝、人工复核与成功。 |
| 4 | `    if not context['trusted_threshold']:` | 把依赖上下文的边界trusted_threshold设成第二道显式门。 | 默认放行未知上下文会把环境缺失误写成业务成功。 |
| 5 | `        return 'HUMAN_REVIEW'` | 环境或证据边界不满足时转人工，避免代码猜测外部事实。 | 若改为继续执行，P级未知会被偷偷升级为已验证。 |
| 6 | `    return 'EVAL_OK'` | 只有前两道门都通过才返回EVAL_OK，成功位于所有拒绝之后。 | 提前返回成功会绕过trusted_threshold，使缺字段或坏阈值掉入成功无法被负测捕获。 |

### 简单案例

确认24例九类。只观察一个核心结果：`EVAL_OK`或`24/9 + 2 RED`，暂不加入外部依赖。

> **这一段想教会我什么**：先把最小合同变成可执行断言，而不是用一句“应该可以”代替证据。

### 中等案例

抽一条injection。加入真实协作边界`trusted_threshold`，同时保存输入、处置码和状态快照。

> **这一段想教会我什么**：协作对象一加入，顺序、身份和证据主体就必须显式，不能靠调用者默契。

### 困难案例

missing evidence与negative threshold仍红则门不绿。预期先得到`BLOCKED`或`HUMAN_REVIEW`，旧状态保持不变，外部副作用计数保持0。

> **这一段想教会我什么**：困难场景不是“代码更长”，而是失败后仍守住状态、权限与证据边界。

## 6.3 知识点总结

- 抽查不是只看24这个数字，还要看失败都去哪儿。
- 守卫必须在状态更新和外部副作用之前；失败语义使用稳定处置码。
- 既有绿灯证明冻结主线，不自动覆盖fresh负探针揭示的“缺字段或坏阈值掉入成功”。
- Fake/fixture运行记M，静态路径与字段审查记S，外部平台和真实动作无raw时保持P。
- 成功返回`EVAL_OK`也只支持本片段合同，不支持production-ready或safety-certified。

## 6.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 显式输入 | 函数参数与frozen dataclass | record + 构造器参数 |
| 失败关闭 | guard clause返回稳定处置码 | sealed result / enum disposition |
| 负向验证 | unittest + fixture/纯函数 | JUnit + fake/parameterized test |
| 不等价 | 类型注解不会自动拒绝truthy与bool-as-int | 静态类型也不能证明外部平台已运行 |

## 6.5 动手实验

- **正常/边界实验：** 实现代码锚点，输入“确认24例九类”与一个边界值，保存环境、命令、exit code、输出、状态快照和证据等级；说明它只证明`24/9 + 2 RED`。
- **破坏实验：** 临时删除最高风险`if`或把`BLOCKED`改成`EVAL_OK`；预计与“缺字段或坏阈值掉入成功”对应的测试先红。记录失败输出与副作用计数，恢复后用`git diff --exit-code`确认只撤回该破坏。


---

# 知识单元 7：审核Siemens声明不夸大——“aligned是设计对齐，used是实际经历，两者不能互换”

## 7.0 运行验证（本机实测输出）

**实际发生了什么：** 本日只读引用：W10完整路径91/91 M、static22 S、10类fresh RED/M；外部事实P。本轮只读负探针观察到：十类RED归入五组：Twin类型2、Replay语义2、Edge时间类型2、VLM响应配置2、Claims/Phase4证据类型2。

**证明了什么：** 标准库Fallback中与“审核Siemens声明不夸大”相关的冻结主线可复现为M；静态结构可记S；负探针本身也是动态M证据，证明现有门仍有可复现缺口。

**没有证明什么：** 不证明学习者独立实现、ROS 2/Nav2/仿真/摄像头/真实VLM/工业网络/Siemens产品运行或正式投递；也不证明91个既有测试覆盖了风险“字符串真值绕过产品证据”。

## 7.1 开篇点题

**本单元教什么：** 从风险“字符串真值绕过产品证据”倒推审核Siemens声明不夸大的守卫、失败语义与证据。

**递进：** 保留Industrial Edge-aligned → 删除deployed强动词 → 没有平台raw、TIA或PLC证据时全部保持P。

**一句总结：** aligned是设计对齐，used是实际经历，两者不能互换。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>审核Siemens声明不夸大</title>
<desc>aligned是设计对齐，used是实际经历，两者不能互换；风险：字符串真值绕过产品证据</desc>
<defs><marker id="w10-d7-u7-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">aligned是设计对齐，used是实际经历，两者不能互换</text>
<rect x="40" y="44" width="140" height="76" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="110" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">claim</text>
<text x="110" y="91" text-anchor="middle" font-size="11" fill="#185FA5">输入事实</text>
<text x="110" y="108" text-anchor="middle" font-size="11" fill="#185FA5">exact</text>
<line x1="182" y1="82" x2="192" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w10-d7-u7-arrow)"/>
<rect x="196" y="44" width="140" height="76" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="266" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">runtime_raw_exi…</text>
<text x="266" y="91" text-anchor="middle" font-size="11" fill="#3B6D11">守卫条件</text>
<text x="266" y="108" text-anchor="middle" font-size="11" fill="#3B6D11">deny</text>
<line x1="338" y1="82" x2="348" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w10-d7-u7-arrow)"/>
<rect x="352" y="44" width="140" height="76" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="422" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">REJECT</text>
<text x="422" y="91" text-anchor="middle" font-size="11" fill="#BA7517">失败处置</text>
<text x="422" y="108" text-anchor="middle" font-size="11" fill="#BA7517">stable</text>
<line x1="494" y1="82" x2="504" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w10-d7-u7-arrow)"/>
<rect x="508" y="44" width="132" height="76" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="574" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">product runtime…</text>
<text x="574" y="91" text-anchor="middle" font-size="11" fill="#534AB7">可观察证据</text>
<text x="574" y="108" text-anchor="middle" font-size="11" fill="#534AB7">raw</text>
<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="171" font-size="12" font-weight="500" fill="#633806">❌ 字符串真值绕过产品证据</text>
<text x="60" y="191" font-size="11" fill="#7A5A1E">失败后返回 REJECT；不更新状态，不增加外部副作用</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="251" font-size="12" font-weight="500" fill="#3C3489">证据锚点：product runtime P</text>
<text x="60" y="271" font-size="11" fill="#534AB7">Java 对照只迁移合同；M/S 不自动升级为外部 R</text>
</svg>

> 这张图想钉住：输入、守卫、失败处置和证据必须一一对应；字符串真值绕过产品证据不能被总分或漂亮Demo掩盖。

## 7.2 逐行拆解

#### 本单元代码锚点

说明：教学核心片段，与参考实现“product runtime P”语义一致；它不是完整生产文件，也不代表外部平台已运行。

```python
def check_d07_u07(claim, context):
    if 'deployed on siemens' in claim.lower():
        return 'REJECT'
    if not context['runtime_raw_exists']:
        return 'HUMAN_REVIEW'
    return 'ALIGNED_ONLY'
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `def check_d07_u07(claim, context):` | 把本单元判断所需输入显式传入，测试可直接构造product runtime P边界。 | 改成读取全局状态会让字符串真值绕过产品证据难以复现，也会污染并发测试。 |
| 2 | `    if 'deployed on siemens' in claim.lower():` | 先检查最高风险条件，阻止字符串真值绕过产品证据进入后续成功路径。 | 删除或后移会先产生状态变化，再发现字符串真值绕过产品证据，留下半提交。 |
| 3 | `        return 'REJECT'` | 返回稳定处置码REJECT，让测试与审计观察同一失败语义。 | 吞掉失败或返回True会使调用者无法区分拒绝、人工复核与成功。 |
| 4 | `    if not context['runtime_raw_exists']:` | 把依赖上下文的边界runtime_raw_exists设成第二道显式门。 | 默认放行未知上下文会把环境缺失误写成业务成功。 |
| 5 | `        return 'HUMAN_REVIEW'` | 环境或证据边界不满足时转人工，避免代码猜测外部事实。 | 若改为继续执行，P级未知会被偷偷升级为已验证。 |
| 6 | `    return 'ALIGNED_ONLY'` | 只有前两道门都通过才返回ALIGNED_ONLY，成功位于所有拒绝之后。 | 提前返回成功会绕过runtime_raw_exists，使字符串真值绕过产品证据无法被负测捕获。 |

### 简单案例

保留Industrial Edge-aligned。只观察一个核心结果：`ALIGNED_ONLY`或`product runtime P`，暂不加入外部依赖。

> **这一段想教会我什么**：先把最小合同变成可执行断言，而不是用一句“应该可以”代替证据。

### 中等案例

删除deployed强动词。加入真实协作边界`runtime_raw_exists`，同时保存输入、处置码和状态快照。

> **这一段想教会我什么**：协作对象一加入，顺序、身份和证据主体就必须显式，不能靠调用者默契。

### 困难案例

没有平台raw、TIA或PLC证据时全部保持P。预期先得到`REJECT`或`HUMAN_REVIEW`，旧状态保持不变，外部副作用计数保持0。

> **这一段想教会我什么**：困难场景不是“代码更长”，而是失败后仍守住状态、权限与证据边界。

## 7.3 知识点总结

- aligned是设计对齐，used是实际经历，两者不能互换。
- 守卫必须在状态更新和外部副作用之前；失败语义使用稳定处置码。
- 既有绿灯证明冻结主线，不自动覆盖fresh负探针揭示的“字符串真值绕过产品证据”。
- Fake/fixture运行记M，静态路径与字段审查记S，外部平台和真实动作无raw时保持P。
- 成功返回`ALIGNED_ONLY`也只支持本片段合同，不支持production-ready或safety-certified。

## 7.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 显式输入 | 函数参数与frozen dataclass | record + 构造器参数 |
| 失败关闭 | guard clause返回稳定处置码 | sealed result / enum disposition |
| 负向验证 | unittest + fixture/纯函数 | JUnit + fake/parameterized test |
| 不等价 | 类型注解不会自动拒绝truthy与bool-as-int | 静态类型也不能证明外部平台已运行 |

## 7.5 动手实验

- **正常/边界实验：** 实现代码锚点，输入“保留Industrial Edge-aligned”与一个边界值，保存环境、命令、exit code、输出、状态快照和证据等级；说明它只证明`product runtime P`。
- **破坏实验：** 临时删除最高风险`if`或把`REJECT`改成`ALIGNED_ONLY`；预计与“字符串真值绕过产品证据”对应的测试先红。记录失败输出与副作用计数，恢复后用`git diff --exit-code`确认只撤回该破坏。


---

# 知识单元 8：失败分类、最小复现与单一补救——“一次只修一盏红灯，先把它稳定点亮”

## 8.0 运行验证（本机实测输出）

**实际发生了什么：** 本日只读引用：W10完整路径91/91 M、static22 S、10类fresh RED/M；外部事实P。本轮只读负探针观察到：十类RED归入五组：Twin类型2、Replay语义2、Edge时间类型2、VLM响应配置2、Claims/Phase4证据类型2。

**证明了什么：** 标准库Fallback中与“失败分类、最小复现与单一补救”相关的冻结主线可复现为M；静态结构可记S；负探针本身也是动态M证据，证明现有门仍有可复现缺口。

**没有证明什么：** 不证明学习者独立实现、ROS 2/Nav2/仿真/摄像头/真实VLM/工业网络/Siemens产品运行或正式投递；也不证明91个既有测试覆盖了风险“十个缺口同时重构”。

## 8.1 开篇点题

**本单元教什么：** 从风险“十个缺口同时重构”倒推失败分类、最小复现与单一补救的守卫、失败语义与证据。

**递进：** 选truthy Gate测试 → 保存失败输出 → 修复后先跑定向再全量，其他红灯不顺手改。

**一句总结：** 一次只修一盏红灯，先把它稳定点亮。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>失败分类、最小复现与单一补救</title>
<desc>一次只修一盏红灯，先把它稳定点亮；风险：十个缺口同时重构</desc>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">一次只修一盏红灯，先把它稳定点亮</text>
<rect x="40" y="44" width="140" height="76" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="110" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">selected</text>
<text x="110" y="91" text-anchor="middle" font-size="11" fill="#185FA5">输入事实</text>
<text x="110" y="108" text-anchor="middle" font-size="11" fill="#185FA5">exact</text>
<rect x="196" y="44" width="140" height="76" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="266" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">red_reproduced</text>
<text x="266" y="91" text-anchor="middle" font-size="11" fill="#3B6D11">守卫条件</text>
<text x="266" y="108" text-anchor="middle" font-size="11" fill="#3B6D11">deny</text>
<rect x="352" y="44" width="140" height="76" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="422" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">STOP_AND_CHOO…</text>
<text x="422" y="91" text-anchor="middle" font-size="11" fill="#BA7517">失败处置</text>
<text x="422" y="108" text-anchor="middle" font-size="11" fill="#BA7517">stable</text>
<rect x="508" y="44" width="132" height="76" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="574" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">one P0</text>
<text x="574" y="91" text-anchor="middle" font-size="11" fill="#534AB7">可观察证据</text>
<text x="574" y="108" text-anchor="middle" font-size="11" fill="#534AB7">raw</text>
<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="171" font-size="12" font-weight="500" fill="#633806">❌ 十个缺口同时重构</text>
<text x="60" y="191" font-size="11" fill="#7A5A1E">失败后返回 STOP_AND_CHOOSE；不更新状态，不增加外部副作用</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="251" font-size="12" font-weight="500" fill="#3C3489">证据锚点：one P0</text>
<text x="60" y="271" font-size="11" fill="#534AB7">Java 对照只迁移合同；M/S 不自动升级为外部 R</text>
</svg>

> 这张图想钉住：输入、守卫、失败处置和证据必须一一对应；十个缺口同时重构不能被总分或漂亮Demo掩盖。

## 8.2 逐行拆解

#### 本单元代码锚点

说明：教学核心片段，与参考实现“one P0”语义一致；它不是完整生产文件，也不代表外部平台已运行。

```python
def check_d07_u08(selected, context):
    if len(selected) != 1:
        return 'STOP_AND_CHOOSE'
    if not context['red_reproduced']:
        return 'HUMAN_REVIEW'
    return 'FIX_ONE'
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `def check_d07_u08(selected, context):` | 把本单元判断所需输入显式传入，测试可直接构造one P0边界。 | 改成读取全局状态会让十个缺口同时重构难以复现，也会污染并发测试。 |
| 2 | `    if len(selected) != 1:` | 先检查最高风险条件，阻止十个缺口同时重构进入后续成功路径。 | 删除或后移会先产生状态变化，再发现十个缺口同时重构，留下半提交。 |
| 3 | `        return 'STOP_AND_CHOOSE'` | 返回稳定处置码STOP_AND_CHOOSE，让测试与审计观察同一失败语义。 | 吞掉失败或返回True会使调用者无法区分拒绝、人工复核与成功。 |
| 4 | `    if not context['red_reproduced']:` | 把依赖上下文的边界red_reproduced设成第二道显式门。 | 默认放行未知上下文会把环境缺失误写成业务成功。 |
| 5 | `        return 'HUMAN_REVIEW'` | 环境或证据边界不满足时转人工，避免代码猜测外部事实。 | 若改为继续执行，P级未知会被偷偷升级为已验证。 |
| 6 | `    return 'FIX_ONE'` | 只有前两道门都通过才返回FIX_ONE，成功位于所有拒绝之后。 | 提前返回成功会绕过red_reproduced，使十个缺口同时重构无法被负测捕获。 |

### 简单案例

选truthy Gate测试。只观察一个核心结果：`FIX_ONE`或`one P0`，暂不加入外部依赖。

> **这一段想教会我什么**：先把最小合同变成可执行断言，而不是用一句“应该可以”代替证据。

### 中等案例

保存失败输出。加入真实协作边界`red_reproduced`，同时保存输入、处置码和状态快照。

> **这一段想教会我什么**：协作对象一加入，顺序、身份和证据主体就必须显式，不能靠调用者默契。

### 困难案例

修复后先跑定向再全量，其他红灯不顺手改。预期先得到`STOP_AND_CHOOSE`或`HUMAN_REVIEW`，旧状态保持不变，外部副作用计数保持0。

> **这一段想教会我什么**：困难场景不是“代码更长”，而是失败后仍守住状态、权限与证据边界。

## 8.3 知识点总结

- 一次只修一盏红灯，先把它稳定点亮。
- 守卫必须在状态更新和外部副作用之前；失败语义使用稳定处置码。
- 既有绿灯证明冻结主线，不自动覆盖fresh负探针揭示的“十个缺口同时重构”。
- Fake/fixture运行记M，静态路径与字段审查记S，外部平台和真实动作无raw时保持P。
- 成功返回`FIX_ONE`也只支持本片段合同，不支持production-ready或safety-certified。

## 8.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 显式输入 | 函数参数与frozen dataclass | record + 构造器参数 |
| 失败关闭 | guard clause返回稳定处置码 | sealed result / enum disposition |
| 负向验证 | unittest + fixture/纯函数 | JUnit + fake/parameterized test |
| 不等价 | 类型注解不会自动拒绝truthy与bool-as-int | 静态类型也不能证明外部平台已运行 |

## 8.5 动手实验

- **正常/边界实验：** 实现代码锚点，输入“选truthy Gate测试”与一个边界值，保存环境、命令、exit code、输出、状态快照和证据等级；说明它只证明`one P0`。
- **破坏实验：** 临时删除最高风险`if`或把`STOP_AND_CHOOSE`改成`FIX_ONE`；预计与“十个缺口同时重构”对应的测试先红。记录失败输出与副作用计数，恢复后用`git diff --exit-code`确认只撤回该破坏。


---

# 知识单元 9：五句英文周报与诚实叙事——“英文强动词也受证据约束，语法不能替事实升级”

## 9.0 运行验证（本机实测输出）

**实际发生了什么：** 本日只读引用：W10完整路径91/91 M、static22 S、10类fresh RED/M；外部事实P。本轮只读负探针观察到：十类RED归入五组：Twin类型2、Replay语义2、Edge时间类型2、VLM响应配置2、Claims/Phase4证据类型2。

**证明了什么：** 标准库Fallback中与“五句英文周报与诚实叙事”相关的冻结主线可复现为M；静态结构可记S；负探针本身也是动态M证据，证明现有门仍有可复现缺口。

**没有证明什么：** 不证明学习者独立实现、ROS 2/Nav2/仿真/摄像头/真实VLM/工业网络/Siemens产品运行或正式投递；也不证明91个既有测试覆盖了风险“deployed或production-ready无raw”。

## 9.1 开篇点题

**本单元教什么：** 从风险“deployed或production-ready无raw”倒推五句英文周报与诚实叙事的守卫、失败语义与证据。

**递进：** I ran 91 fallback tests → I found ten red probes → 不得说I deployed Siemens Edge或applied without receipt。

**一句总结：** 英文强动词也受证据约束，语法不能替事实升级。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>五句英文周报与诚实叙事</title>
<desc>英文强动词也受证据约束，语法不能替事实升级；风险：deployed或production-ready无raw</desc>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">英文强动词也受证据约束，语法不能替事实升级</text>
<rect x="40" y="44" width="140" height="76" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="110" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">sentence</text>
<text x="110" y="91" text-anchor="middle" font-size="11" fill="#185FA5">输入事实</text>
<text x="110" y="108" text-anchor="middle" font-size="11" fill="#185FA5">exact</text>
<rect x="196" y="44" width="140" height="76" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="266" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">evidence_id_att…</text>
<text x="266" y="91" text-anchor="middle" font-size="11" fill="#3B6D11">守卫条件</text>
<text x="266" y="108" text-anchor="middle" font-size="11" fill="#3B6D11">deny</text>
<rect x="352" y="44" width="140" height="76" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="422" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">DOWNGRADE</text>
<text x="422" y="91" text-anchor="middle" font-size="11" fill="#BA7517">失败处置</text>
<text x="422" y="108" text-anchor="middle" font-size="11" fill="#BA7517">stable</text>
<rect x="508" y="44" width="132" height="76" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="574" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">claim-evidence-…</text>
<text x="574" y="91" text-anchor="middle" font-size="11" fill="#534AB7">可观察证据</text>
<text x="574" y="108" text-anchor="middle" font-size="11" fill="#534AB7">raw</text>
<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="171" font-size="12" font-weight="500" fill="#633806">❌ deployed或production-ready无raw</text>
<text x="60" y="191" font-size="11" fill="#7A5A1E">失败后返回 DOWNGRADE；不更新状态，不增加外部副作用</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="251" font-size="12" font-weight="500" fill="#3C3489">证据锚点：claim-evidence-limit</text>
<text x="60" y="271" font-size="11" fill="#534AB7">Java 对照只迁移合同；M/S 不自动升级为外部 R</text>
</svg>

> 这张图想钉住：输入、守卫、失败处置和证据必须一一对应；deployed或production-ready无raw不能被总分或漂亮Demo掩盖。

## 9.2 逐行拆解

#### 本单元代码锚点

说明：教学核心片段，与参考实现“claim-evidence-limit”语义一致；它不是完整生产文件，也不代表外部平台已运行。

```python
def check_d07_u09(sentence, context):
    if any(v in sentence.lower() for v in forbidden_verbs):
        return 'DOWNGRADE'
    if not context['evidence_id_attached']:
        return 'HUMAN_REVIEW'
    return 'ACCEPT'
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `def check_d07_u09(sentence, context):` | 把本单元判断所需输入显式传入，测试可直接构造claim-evidence-limit边界。 | 改成读取全局状态会让deployed或production-ready无raw难以复现，也会污染并发测试。 |
| 2 | `    if any(v in sentence.lower() for v in forbidden_verbs):` | 先检查最高风险条件，阻止deployed或production-ready无raw进入后续成功路径。 | 删除或后移会先产生状态变化，再发现deployed或production-ready无raw，留下半提交。 |
| 3 | `        return 'DOWNGRADE'` | 返回稳定处置码DOWNGRADE，让测试与审计观察同一失败语义。 | 吞掉失败或返回True会使调用者无法区分拒绝、人工复核与成功。 |
| 4 | `    if not context['evidence_id_attached']:` | 把依赖上下文的边界evidence_id_attached设成第二道显式门。 | 默认放行未知上下文会把环境缺失误写成业务成功。 |
| 5 | `        return 'HUMAN_REVIEW'` | 环境或证据边界不满足时转人工，避免代码猜测外部事实。 | 若改为继续执行，P级未知会被偷偷升级为已验证。 |
| 6 | `    return 'ACCEPT'` | 只有前两道门都通过才返回ACCEPT，成功位于所有拒绝之后。 | 提前返回成功会绕过evidence_id_attached，使deployed或production-ready无raw无法被负测捕获。 |

### 简单案例

I ran 91 fallback tests。只观察一个核心结果：`ACCEPT`或`claim-evidence-limit`，暂不加入外部依赖。

> **这一段想教会我什么**：先把最小合同变成可执行断言，而不是用一句“应该可以”代替证据。

### 中等案例

I found ten red probes。加入真实协作边界`evidence_id_attached`，同时保存输入、处置码和状态快照。

> **这一段想教会我什么**：协作对象一加入，顺序、身份和证据主体就必须显式，不能靠调用者默契。

### 困难案例

不得说I deployed Siemens Edge或applied without receipt。预期先得到`DOWNGRADE`或`HUMAN_REVIEW`，旧状态保持不变，外部副作用计数保持0。

> **这一段想教会我什么**：困难场景不是“代码更长”，而是失败后仍守住状态、权限与证据边界。

## 9.3 知识点总结

- 英文强动词也受证据约束，语法不能替事实升级。
- 守卫必须在状态更新和外部副作用之前；失败语义使用稳定处置码。
- 既有绿灯证明冻结主线，不自动覆盖fresh负探针揭示的“deployed或production-ready无raw”。
- Fake/fixture运行记M，静态路径与字段审查记S，外部平台和真实动作无raw时保持P。
- 成功返回`ACCEPT`也只支持本片段合同，不支持production-ready或safety-certified。

## 9.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 显式输入 | 函数参数与frozen dataclass | record + 构造器参数 |
| 失败关闭 | guard clause返回稳定处置码 | sealed result / enum disposition |
| 负向验证 | unittest + fixture/纯函数 | JUnit + fake/parameterized test |
| 不等价 | 类型注解不会自动拒绝truthy与bool-as-int | 静态类型也不能证明外部平台已运行 |

## 9.5 动手实验

- **正常/边界实验：** 实现代码锚点，输入“I ran 91 fallback tests”与一个边界值，保存环境、命令、exit code、输出、状态快照和证据等级；说明它只证明`claim-evidence-limit`。
- **破坏实验：** 临时删除最高风险`if`或把`DOWNGRADE`改成`ACCEPT`；预计与“deployed或production-ready无raw”对应的测试先红。记录失败输出与副作用计数，恢复后用`git diff --exit-code`确认只撤回该破坏。


---

# 知识单元 10：冻结W11唯一入口并按时休息——“下一周入口是条件道岔，不是提前完成证明”

## 10.0 运行验证（本机实测输出）

**实际发生了什么：** 本日只读引用：W10完整路径91/91 M、static22 S、10类fresh RED/M；外部事实P。本轮只读负探针观察到：十类RED归入五组：Twin类型2、Replay语义2、Edge时间类型2、VLM响应配置2、Claims/Phase4证据类型2。

**证明了什么：** 标准库Fallback中与“冻结W11唯一入口并按时休息”相关的冻结主线可复现为M；静态结构可记S；负探针本身也是动态M证据，证明现有门仍有可复现缺口。

**没有证明什么：** 不证明学习者独立实现、ROS 2/Nav2/仿真/摄像头/真实VLM/工业网络/Siemens产品运行或正式投递；也不证明91个既有测试覆盖了风险“Gate未清就并行开新范围”。

## 10.1 开篇点题

**本单元教什么：** 从风险“Gate未清就并行开新范围”倒推冻结W11唯一入口并按时休息的守卫、失败语义与证据。

**递进：** 当前返回W10单一红测 → Technical绿后才看W11 → 到80分钟无论状态如何保存并停止。

**一句总结：** 下一周入口是条件道岔，不是提前完成证明。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>冻结W11唯一入口并按时休息</title>
<desc>下一周入口是条件道岔，不是提前完成证明；风险：Gate未清就并行开新范围</desc>
<defs><marker id="w10-d7-u10-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">下一周入口是条件道岔，不是提前完成证明</text>
<rect x="40" y="44" width="140" height="76" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="110" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">gate</text>
<text x="110" y="91" text-anchor="middle" font-size="11" fill="#185FA5">输入事实</text>
<text x="110" y="108" text-anchor="middle" font-size="11" fill="#185FA5">exact</text>
<line x1="182" y1="82" x2="192" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w10-d7-u10-arrow)"/>
<rect x="196" y="44" width="140" height="76" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="266" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">one_next_action</text>
<text x="266" y="91" text-anchor="middle" font-size="11" fill="#3B6D11">守卫条件</text>
<text x="266" y="108" text-anchor="middle" font-size="11" fill="#3B6D11">deny</text>
<line x1="338" y1="82" x2="348" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w10-d7-u10-arrow)"/>
<rect x="352" y="44" width="140" height="76" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="422" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">W10_ONE_RED</text>
<text x="422" y="91" text-anchor="middle" font-size="11" fill="#BA7517">失败处置</text>
<text x="422" y="108" text-anchor="middle" font-size="11" fill="#BA7517">stable</text>
<line x1="494" y1="82" x2="504" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w10-d7-u10-arrow)"/>
<rect x="508" y="44" width="132" height="76" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="574" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">conditional ent…</text>
<text x="574" y="91" text-anchor="middle" font-size="11" fill="#534AB7">可观察证据</text>
<text x="574" y="108" text-anchor="middle" font-size="11" fill="#534AB7">raw</text>
<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="171" font-size="12" font-weight="500" fill="#633806">❌ Gate未清就并行开新范围</text>
<text x="60" y="191" font-size="11" fill="#7A5A1E">失败后返回 W10_ONE_RED；不更新状态，不增加外部副作用</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="251" font-size="12" font-weight="500" fill="#3C3489">证据锚点：conditional entry</text>
<text x="60" y="271" font-size="11" fill="#534AB7">Java 对照只迁移合同；M/S 不自动升级为外部 R</text>
</svg>

> 这张图想钉住：输入、守卫、失败处置和证据必须一一对应；Gate未清就并行开新范围不能被总分或漂亮Demo掩盖。

## 10.2 逐行拆解

#### 本单元代码锚点

说明：教学核心片段，与参考实现“conditional entry”语义一致；它不是完整生产文件，也不代表外部平台已运行。

```python
def check_d07_u10(gate, context):
    if gate != 'PASS':
        return 'W10_ONE_RED'
    if not context['one_next_action']:
        return 'HUMAN_REVIEW'
    return 'W11_FIRST_RED'
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `def check_d07_u10(gate, context):` | 把本单元判断所需输入显式传入，测试可直接构造conditional entry边界。 | 改成读取全局状态会让Gate未清就并行开新范围难以复现，也会污染并发测试。 |
| 2 | `    if gate != 'PASS':` | 先检查最高风险条件，阻止Gate未清就并行开新范围进入后续成功路径。 | 删除或后移会先产生状态变化，再发现Gate未清就并行开新范围，留下半提交。 |
| 3 | `        return 'W10_ONE_RED'` | 返回稳定处置码W10_ONE_RED，让测试与审计观察同一失败语义。 | 吞掉失败或返回True会使调用者无法区分拒绝、人工复核与成功。 |
| 4 | `    if not context['one_next_action']:` | 把依赖上下文的边界one_next_action设成第二道显式门。 | 默认放行未知上下文会把环境缺失误写成业务成功。 |
| 5 | `        return 'HUMAN_REVIEW'` | 环境或证据边界不满足时转人工，避免代码猜测外部事实。 | 若改为继续执行，P级未知会被偷偷升级为已验证。 |
| 6 | `    return 'W11_FIRST_RED'` | 只有前两道门都通过才返回W11_FIRST_RED，成功位于所有拒绝之后。 | 提前返回成功会绕过one_next_action，使Gate未清就并行开新范围无法被负测捕获。 |

### 简单案例

当前返回W10单一红测。只观察一个核心结果：`W11_FIRST_RED`或`conditional entry`，暂不加入外部依赖。

> **这一段想教会我什么**：先把最小合同变成可执行断言，而不是用一句“应该可以”代替证据。

### 中等案例

Technical绿后才看W11。加入真实协作边界`one_next_action`，同时保存输入、处置码和状态快照。

> **这一段想教会我什么**：协作对象一加入，顺序、身份和证据主体就必须显式，不能靠调用者默契。

### 困难案例

到80分钟无论状态如何保存并停止。预期先得到`W10_ONE_RED`或`HUMAN_REVIEW`，旧状态保持不变，外部副作用计数保持0。

> **这一段想教会我什么**：困难场景不是“代码更长”，而是失败后仍守住状态、权限与证据边界。

## 10.3 知识点总结

- 下一周入口是条件道岔，不是提前完成证明。
- 守卫必须在状态更新和外部副作用之前；失败语义使用稳定处置码。
- 既有绿灯证明冻结主线，不自动覆盖fresh负探针揭示的“Gate未清就并行开新范围”。
- Fake/fixture运行记M，静态路径与字段审查记S，外部平台和真实动作无raw时保持P。
- 成功返回`W11_FIRST_RED`也只支持本片段合同，不支持production-ready或safety-certified。

## 10.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 显式输入 | 函数参数与frozen dataclass | record + 构造器参数 |
| 失败关闭 | guard clause返回稳定处置码 | sealed result / enum disposition |
| 负向验证 | unittest + fixture/纯函数 | JUnit + fake/parameterized test |
| 不等价 | 类型注解不会自动拒绝truthy与bool-as-int | 静态类型也不能证明外部平台已运行 |

## 10.5 动手实验

- **正常/边界实验：** 实现代码锚点，输入“当前返回W10单一红测”与一个边界值，保存环境、命令、exit code、输出、状态快照和证据等级；说明它只证明`conditional entry`。
- **破坏实验：** 临时删除最高风险`if`或把`W10_ONE_RED`改成`W11_FIRST_RED`；预计与“Gate未清就并行开新范围”对应的测试先红。记录失败输出与副作用计数，恢复后用`git diff --exit-code`确认只撤回该破坏。


---

# 速查卡：W10_D07 周复盘与休息

## 1. 最诚实证据状态

```text
完整W10：91/91 M，failure/error/skip=0
static：22 files，manifest=24，unsafe paths=0 S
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
| 安全旁路 | 五类unsafe路径逐项为0 | static S，不是认证 |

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
- 只跑标准回归，不运行能暴露风险的破坏实验。

## 5. 关键命令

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

完整正式参考路径91/91 M；共享审查副本因缺Phase4合同文件出现1个依赖错误；static22 S；本日red：十类RED归入五组：Twin类型2、Replay语义2、Edge时间类型2、VLM响应配置2、Claims/Phase4证据类型2。

## 8. 尚未证明

学习者关闭AI独立实现与口述；真实ROS 2/Nav2/rosbag2；Isaac/Gazebo；真实摄像头/VLM；Docker真实断网；Siemens Industrial Edge、TIA Portal、PLC与生产OT；实时JD、公开发布、正式投递和私有回执。
