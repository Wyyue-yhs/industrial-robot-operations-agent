# W02-D01 技术英语及口语训练手册

> **主题**：FastAPI 路由、应用工厂、依赖注入、请求校验、统一异常处理，以及 API 证据边界  
> **适用背景**：Java 工程师向 Python 工程迁移；工业任务服务的 Week 2 第一天  
> **今日目标**：能够用英语说明 HTTP API 的职责边界、错误契约、已验证证据和未验证范围。

---

## 0. 证据原则：先说真话，再说漂亮话

技术英语不是把系统说得“很完整”，而是把**设计决策、已验证证据和限制**说清楚。

本日可如实描述的事实：

- 固定的标准库 `TaskHttpAdapter` 测试共 10 项，实际通过；
- `app.py` 和 `bootstrap.py` 可以通过 Python 编译检查；
- FastAPI 在进程内生成的 OpenAPI schema 列出了 5 个端点；
- 请求校验错误由 `RequestValidationError` 统一处理为 `422` 响应；
- 未预期异常返回经过脱敏的 `500 INTERNAL_ERROR` 响应。

本日不能宣称已经完成或证明的内容：

- `TestClient` 或真实 HTTP runtime 测试；当前环境没有 `httpx`；
- Uvicorn 启动后的网络请求验证；
- 全量回归全部通过；已有 2 项 Week 1 基线失败，不能归因于本日改动；
- 生产部署、真实机器人控制或物理急停。

每一句技术结论后，都问自己：

> **What command, output, or artifact proves this?**

---

## 1. 今日训练目标与路线

完成本手册后，你应能够：

1. 用 10 个核心术语说明 W02-D01 的 API 架构；
2. 区分 application factory、composition root、dependency injection 和 thin API layer；
3. 说明请求校验、异常处理器和错误契约之间的关系；
4. 用 `Problem → Design → Evidence → Limitations → Next Step` 做约 3 分钟技术说明；
5. 写一段 80–120 词英文开发日志，且不夸大验证结果。

建议顺序：

```text
术语 → 关键句型 → 分组口述 → 问答 → 3 分钟技术说明 → 英文日志
```

---

## 2. 核心技术术语

| 术语 | 中文 | 本日语境中的准确含义 | 可直接使用的句子 |
|---|---|---|---|
| application factory | 应用工厂 | 接收依赖并创建 FastAPI 应用的函数 | `The application factory creates the FastAPI application with an injected TaskHttpAdapter.` |
| composition root | 组合根 | 集中创建具体依赖并完成组装的位置 | `The bootstrap module is the composition root.` |
| dependency injection | 依赖注入 | 将已创建的依赖传入需要它的组件 | `The bootstrap module injects the TaskHttpAdapter into the application factory.` |
| thin API layer | 薄 API 层 | 路由只处理 HTTP 输入输出，不承担业务或持久化职责 | `The routes remain a thin API layer.` |
| request validation | 请求校验 | 路由处理前检查请求是否符合模型 | `Request validation happens before the route handler processes the request.` |
| validation error | 校验错误 | 缺少字段、类型错误或额外字段导致的输入错误 | `Invalid input raises a validation error.` |
| exception handler | 异常处理器 | 集中把异常转换为 HTTP 响应的注册函数 | `A registered exception handler returns a consistent error response.` |
| error contract | 错误契约 | 统一的状态码、错误码和 JSON 响应结构 | `The response follows the error contract.` |
| sanitized error response | 脱敏错误响应 | 不暴露堆栈或内部实现细节的错误响应 | `Unexpected exceptions return a sanitized internal error response.` |
| OpenAPI schema | OpenAPI 接口模式 | 自动描述端点、请求模型和接口格式的 API 说明 | `FastAPI generates an OpenAPI schema from route declarations and request models.` |

### 易混概念

- **application factory** 创建应用；它不是业务服务。
- **composition root** 创建并连接具体的 repository、service、adapter；它不是路由。
- 路由接收的是 `TaskHttpAdapter`，因此不应自行创建 repository 或 service。
- **error contract** 是对客户端稳定的约定；它不是暴露内部异常的日志。
- OpenAPI schema 描述接口规则；它本身不等于真实 HTTP runtime 测试。

---

## 3. 高价值句型：从短句到工程表达

### 3.1 架构与职责

```text
The application factory creates the FastAPI application with an injected TaskHttpAdapter.

The bootstrap module acts as the composition root.

It creates the concrete repository, service, and adapter, then exposes the final app.

This ensures that the routes do not create repositories and remain a thin API layer.
```

注意：`bootstrap` 的拼写中只有一个 `s`；`The bootstrap module` 是单数，因此使用 `acts`、`creates` 和 `exposes`。

### 3.2 输入校验与异常处理

```text
Request validation happens before the route handler processes the request.

Invalid input raises a validation error, which is handled by a registered exception handler.

The application returns a consistent error response that follows the error contract.

Unexpected exceptions return a sanitized internal error response, so implementation details are not exposed.
```

### 3.3 OpenAPI 与接口规则

```text
FastAPI generates an OpenAPI schema from the route declarations and request models.

The schema documents the five API endpoints and their expected request formats.

The application uses stable HTTP status codes and error codes for known failure paths.

The OpenAPI schema was verified in process, but runtime HTTP tests remain pending.
```

`expected request formats` 指客户端应如何调用端点：HTTP 方法、路径参数和 JSON 请求体字段。它不表示端点已经经历真实网络请求测试。

### 3.4 Evidence 与 Limitations

```text
I verified that the fixed adapter suite passed 10 tests.

The Python compilation check succeeded for app.py and bootstrap.py.

The in-process OpenAPI schema listed five endpoints.

Runtime HTTP tests remain pending, and the full regression still has two existing Week 1 baseline failures.
```

---

## 4. 容易混淆的英语点

### 4.1 expected 与 excepted

| 单词 | 含义 | 例句 |
|---|---|---|
| `expected` | 预期的；应当发生的 | `The endpoint is expected to return JSON.` |
| `excepted` | 被排除的；作为例外处理的 | `This route is excepted from authentication.` |

技术文档中，表达“免于认证”更自然的说法是：

```text
This route is exempt from authentication.
This route is excluded from authentication.
```

记忆法：`exPECTed` 有 **P**，联想 predicted（预期）；`exCEPTed` 有 **C**，联想 carved out（划出、排除）。

### 4.2 你本日出现过的表达修正

| 原表达 | 推荐表达 | 原因 |
|---|---|---|
| `implement FastAPI APP` | `build the FastAPI app` | `app` 通常不全大写；`build` 更自然。 |
| `booststrap.py` | `bootstrap.py` | 正确拼写。 |
| `compositon root` | `composition root` | 正确拼写。 |
| `denpendencies` | `dependencies` | 正确拼写。 |
| `it creates ... and expose` | `it creates ... and exposes` | 单数主语使用第三人称单数。 |
| `Invalid requests raises` | `Invalid requests return` | `requests` 是复数；这里描述响应结果，用 `return` 更自然。 |
| `rerurnn` | `return` | 正确拼写。 |
| `app inject repository` | `the bootstrap module creates dependencies` | 依赖由 composition root 组装；路由不应知道 repository。 |

---

## 5. Problem → Design → Evidence → Limitations → Next Step

### 5.1 口述提纲

| 段落 | 你要回答的问题 | 关键词 |
|---|---|---|
| Problem | 为什么需要 HTTP API 和统一错误响应？ | HTTP routes, predictable responses, client input |
| Design | 组件如何分工和连接？ | application factory, bootstrap, injection, thin routes |
| Evidence | 实际检查到什么？ | 10 tests, compilation, five endpoints |
| Limitations | 哪些尚未证明？ | runtime HTTP tests, `httpx`, baseline failures |
| Next Step | 下一步是什么？ | runtime tests, regression investigation, evidence record |

### 5.2 约 3 分钟参考说明

#### Problem

> In W02-D01, I added a thin FastAPI layer for the task service. The service needed predictable HTTP routes for task creation, lookup, cancellation, and event retrieval. It also needed a consistent way to report invalid input, known HTTP failures, and unexpected internal errors.

#### Design

> I used an application factory named `create_app`. It receives a `TaskHttpAdapter` instead of creating infrastructure inside route handlers. The bootstrap module acts as the composition root. It creates the concrete repository, application service, and adapter, then exposes the final application. This dependency injection keeps the routes thin: routes validate HTTP input, call the adapter, and return HTTP responses. They do not contain business rules or create repositories.

#### Failure path and security boundary

> Request validation happens before a route handler processes the request. Invalid requests are handled consistently through an exception handler and return a 422 response. Unexpected exceptions return a sanitized 500 internal error response. The public response does not expose implementation details such as stack traces, file paths, or raw exception messages.

#### Evidence

> I verified that the fixed standard-library adapter suite passed 10 tests. I also verified that `app.py` and `bootstrap.py` compiled successfully. In addition, FastAPI generated an OpenAPI schema in process, and the schema listed five endpoints: a health endpoint plus task creation, lookup, cancellation, and event retrieval.

#### Limitations and next step

> This evidence does not prove runtime HTTP behavior. TestClient-based tests remain pending because `httpx` is not available in the current environment. The full regression also has two existing Week 1 baseline failures, so I cannot claim that the whole repository passes. My next step is to complete the required runtime verification when its prerequisite is available, investigate the baseline failures separately, and keep the evidence record accurate.

### 5.3 30 秒极简版

> I built a thin FastAPI layer with an application factory and a bootstrap composition root. The bootstrap module creates concrete dependencies and injects the adapter into the app. Request validation and exception handlers return consistent error responses, while unexpected failures are sanitized. I verified 10 adapter tests, Python compilation, and five OpenAPI endpoints. Runtime HTTP tests remain pending.

---

## 6. 技术问答练习

### Q1. Why use an application factory?

> An application factory creates the FastAPI app with explicit dependencies. This makes the application easier to test and prevents routes from constructing infrastructure directly.

### Q2. What is the role of the bootstrap module?

> The bootstrap module is the composition root. It creates the concrete repository, service, and adapter, then wires them together to expose the final app.

### Q3. What does dependency injection mean here?

> Dependency injection means that the `TaskHttpAdapter` is passed into the application factory. The routes use that dependency instead of creating repositories or services themselves.

### Q4. Why should routes remain thin?

> Thin routes focus on HTTP input and output. Business rules stay in the application and domain layers, which keeps the API layer easier to change and test.

### Q5. What happens when request validation fails?

> FastAPI raises a request validation error before the route processes the request. A registered exception handler converts it into a consistent 422 response.

### Q6. What is a sanitized error response?

> A sanitized error response hides internal details from the client. Detailed diagnostics belong in server-side logs, not in a public 500 response.

### Q7. What does the OpenAPI schema prove?

> It proves that FastAPI generated interface metadata for the declared routes and request models in process. It does not by itself prove runtime HTTP behavior.

### Q8. What remains unverified today?

> Runtime HTTP tests remain pending because `httpx` is unavailable. The full regression also contains two existing Week 1 baseline failures.

---

## 7. 15 分钟口语练习安排

### 第 1 轮：架构组（3 分钟）

朗读并脱稿说明：

```text
application factory → composition root → dependency injection → thin API layer
```

回答：**Who creates the dependencies, and why do routes remain thin?**

### 第 2 轮：输入与错误组（3 分钟）

朗读并脱稿说明：

```text
request validation → validation error → exception handler → error contract → sanitized response
```

回答：**What does the API return for invalid input and unexpected exceptions?**

### 第 3 轮：接口与证据组（3 分钟）

朗读并脱稿说明：

```text
OpenAPI schema → endpoint → request model → in-process verification → runtime HTTP tests remain pending
```

回答：**What does the schema document, and what does it not prove?**

### 第 4 轮：五段技术说明（4 分钟）

只看第 5.1 节关键词，按 Problem、Design、Evidence、Limitations、Next Step 说明本日工作。

### 第 5 轮：自检（2 分钟）

用英语各回答一句：

1. Did I claim that runtime HTTP tests passed?  
2. Did I explain that routes do not create repositories?  
3. Did I distinguish a sanitized response from internal logging?  

---

## 8. 实时口语教练提示词

如果使用语音模式，可直接发送：

```text
Act as my technical English speaking coach. I am a Java engineer learning Python engineering for an industrial robot operations agent. Today I built a FastAPI application factory and a bootstrap composition root.

Ask me one question at a time about the application factory, composition root, dependency injection, thin API layer, request validation, exception handlers, error contracts, sanitized error responses, OpenAPI schemas, and evidence boundaries.

After each answer:
1. correct only the most important grammar or technical-accuracy issue;
2. give one natural alternative sentence;
3. ask me to repeat only the corrected sentence;
4. do not claim that runtime HTTP tests or the full regression have passed unless I provide evidence.

At the end, ask me for a three-minute explanation in this order: Problem, Design, Evidence, Limitations, Next Step.
```

---

## 9. 今日英文开发日志

### 9.1 已完成版本（约 115 词）

```text
Decision:
I introduced an application factory and a bootstrap module to build the FastAPI app. The factory creates the application with an injected TaskHttpAdapter. The bootstrap module is the composition root: it creates the concrete repository, service, and adapter, then exposes the final app. This keeps routes as a thin API layer.

Evidence:
I verified that the fixed adapter suite passed 10 tests, app.py compiled successfully, and the OpenAPI schema listed five endpoints.

Failure path:
Invalid requests return a consistent 422 error response. Unexpected exceptions return a sanitized 500 response.

Security boundary:
The error response does not expose implementation details.

Unverified item:
Runtime HTTP tests remain pending, and the full regression still has two existing Week 1 baseline failures.
```

### 9.2 可替换模板

```text
Decision:
I introduced [design decision] to [purpose].

Evidence:
I verified [actual command, test, or output].

Failure path:
[invalid-input behavior]. [unexpected-failure behavior].

Security boundary:
[what the public response does not expose].

Unverified item:
[honest remaining limitation].
```

---

## 10. 交付前自检清单

- [ ] 我能解释 application factory 与 composition root 的差别。
- [ ] 我能说清楚 bootstrap 创建依赖、factory 接收 adapter、routes 保持 thin 的关系。
- [ ] 我能用英语说明 422 validation error 和 sanitized 500 error response。
- [ ] 我没有把 OpenAPI schema 生成说成真实 HTTP 测试。
- [ ] 我没有把 runtime HTTP tests 写成已通过。
- [ ] 我没有把 2 项 Week 1 基线失败说成本日回归。
- [ ] 我完成了一次 Problem → Design → Evidence → Limitations → Next Step 口述。
- [ ] 我完成了英文开发日志。

---

## 11. 本日一句话总结

> **I can explain how the FastAPI application is wired, how it handles errors safely, and exactly what today’s evidence does and does not prove.**
