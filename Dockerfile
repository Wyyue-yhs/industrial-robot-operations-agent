# Dockerfile
#基础镜像——一切的地基。3.12-slim 是 Debian slim 精简版（体积小）。
#⚠️ 注意：只写 tag 会随时间漂移（3.12 的补丁版会更新），生产要锁 digest（单元 3 红线）。
FROM python:3.12-slim
#两个 Python 运行时约定（单元 3 讲过）：
 #PYTHONDONTWRITEBYTECODE=1：不写 .pyc 缓存文件（容器里不需要，省空间）
 #PYTHONUNBUFFERED=1：输出不缓冲——日志实时可见（容器日志靠 stdout，缓冲会导致日志延迟丢失）
 #\ 是续行符：一条 ENV 拆两行写，可读性更好（效果等同一行 ENV A=1 B=2）
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

#设置工作目录——后续所有指令（COPY/RUN/CMD）都在这个目录下执行。也指定了"应用的家"。
WORKDIR /app

#创建专用用户（单元 4 核心）：addgroup 建组、adduser 建用户并加入该组。
 #&& 链式：两条命令用 && 连接 = 一条 RUN 指令（一个层）。为什么合一条？每个 RUN 一个层，层越少镜像越小——能用 && 合并的别拆开。
 #--system：创建系统级用户（无 shell、无密码，最小权限）。
RUN addgroup --system app \
    && adduser --system --ingroup app app

#依赖描述先 COPY（单元 3 黄金顺序）——pyproject.toml 是 Python 项目的"依赖清单"，变化少；README.md 一并拷（pyproject 里可能引用它）。
 #为什么先拷依赖再装（下一行）？缓存友好：依赖文件不变 → 这层缓存命中 → 后面装依赖的层不用重跑。
COPY pyproject.toml README.md ./
#源码后 COPY——src 天天变，放最后。这样每次改代码只重建"源码层之后"的部分，依赖层缓存全命中（单元 3 的核心）。
COPY src ./src
#在容器内安装项目本身（. = 当前目录，即拷进来的 pyproject/src）。
 #--no-cache-dir：不保留 pip 下载缓存——省镜像体积（和 .dockerignore 排除缓存同一思想）。
 #为什么用 python -m pip 而不是裸 pip？保证用的是当前 Python 环境对应的 pip（多 Python 环境时的安全写法）。
RUN python -m pip install --no-cache-dir .

#切换非 root 用户（单元 4 核心）——前面建的用户在这生效。为什么：容器里用 root = 攻击面巨大（容器隔离 ≠ root 无风险）。门禁 has_non_root_user 认的就是这行。
USER app
#声明容器监听 8000 端口——注意它只是文档性质（告诉别人/Compose 这个端口），真正映射要在 docker run -p 或 compose 的 ports 里做。
EXPOSE 8000

#健康检查（单元 5 核心）：每 10s 查一次、单次 3s 超时、连续 5 次失败判不健康。
 #CMD 用 JSON exec-form 数组——这里是给 HEALTHCHECK 用的小命令。
 #⭐ 用 urllib.request 而不是 curl（单元 6 常见错误第 5 条）：slim 镜像里没有 curl！ 用 Python 标准库发 HTTP 请求到 /health/live，timeout=2 防止卡死。
 #为什么检查 live 而不是 ready？存活探测（进程活着），不碰 DB（单元 5 的分工）。
HEALTHCHECK --interval=10s --timeout=3s --retries=5 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health/live', timeout=2)"]
#主命令（exec-form JSON 数组）：用 uvicorn 启动 FastAPI 应用。
 #--host 0.0.0.0：监听所有网卡（容器内必须这样——只监听 localhost 容器外访问不到）
 #⚠️ exec-form（["...", "..."]）而不是 shell-form（python -m ...）：保证 Python 是 PID 1、直接收 SIGTERM（单元 4 + 单元 9 的信号语义）。
#CMD ["python", "-m", "uvicorn", "industrial_task_service.api.app:app", "--host", "0.0.0.0", "--port", "8000"]

#换一种写法如下
#加一行 ENTRYPOINT ["python", "-m", "uvicorn"]，把 CMD 改成只留参数（单元 3 示例的 ENTRYPOINT+CMD 分工）
ENTRYPOINT ["python", "-m", "uvicorn"]
CMD ["industrial_task_service.api.app:app", "--host", "0.0.0.0", "--port", "8000"]