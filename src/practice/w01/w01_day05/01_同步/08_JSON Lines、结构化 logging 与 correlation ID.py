import json
# payload：一个普通的 Python 字典——结构化事件
# （"尝试开始了，任务 T-1，追踪号 C-1，第 1 次"）。
payload = {
    "event_type": "attempt_started",
    "task_id": "T-1",
    "correlation_id": "C-1",
    "attempt": 1,
}
# json.dumps(payload, sort_keys=True)：
# 序列化——把字典变成一行 JSON 字符串。
# sort_keys=True 让键按字母序排列，同样的字典永远输出同样的字符串（确定性）。
line = json.dumps(payload, sort_keys=True)
# 运行输出：`attempt_started`。
# 逐行说明：序列化后立即反序列化，证明是 JSON 而非 dict repr。
# json.loads(line)["event_type"]：反序列化
# ——把 JSON 字符串变回字典，取 event_type → "attempt_started"。
print(json.loads(line)["event_type"])

print("middle")
import io
import json
import logging
# 内存假文件	日志写进内存缓冲区，不落盘
stream = io.StringIO()
# 独立的记录员	不污染全局 logger，测试自成一派
logger = logging.Logger("demo")
# handler = StreamHandler(stream)	出口	记录员写的话都流向这个 stream
handler = logging.StreamHandler(stream)
# Formatter("%(message)s")	只留正文	剥掉时间戳/级别前缀，只输出 JSON 本体
handler.setFormatter(logging.Formatter("%(message)s"))
logger.addHandler(handler)
# logger.setLevel(logging.INFO)	级别门槛	INFO 及以上才放行
logger.setLevel(logging.INFO)
# logger.info(json.dumps({...}))	打日志	把结构化事件 JSON 化后记下
# logger.info(...) 执行后，JSON 字符串被写进 stream。
logger.info(json.dumps({"event_type": "completed", "attempt": 1}))
#json.loads(stream.getvalue())["event_type"]：
# 把 stream 里的内容直接当 JSON 解析 → "completed"。
print(json.loads(stream.getvalue())["event_type"])

# 运行输出：`completed`。逐行说明：StringIO 捕获日志；
# Formatter 只输出 message；测试能直接 loads。

print("difficulty")
import io
import json
import logging
import unittest

# emit：统一的"打日志"函数——每次事件都带齐四个字段（event_type、task_id、correlation_id、attempt）。
def emit(logger: logging.Logger, event_type: str, attempt: int) -> None:
    logger.info(
        json.dumps(
            {
                "event_type": event_type,
                "task_id": "T-1",
                "correlation_id": "C-1",
                "attempt": attempt,
            },
            sort_keys=True,
        )
    )


class LoggingTest(unittest.TestCase):
    # 测试搭好捕获装置后，打两条日志（attempt_started 和 completed）。
    def test_every_line_has_required_fields_and_same_correlation(self) -> None:
        stream = io.StringIO()
        logger = logging.Logger("structured-test")
        handler = logging.StreamHandler(stream)
        handler.setFormatter(logging.Formatter("%(message)s"))
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
        emit(logger, "attempt_started", 1)
        emit(logger, "completed", 1)
        # events = [json.loads(line) for line in stream.getvalue().splitlines()]：把每一行日志解析成一个字典，得到事件列表。
        events = [json.loads(line) for line in stream.getvalue().splitlines()]
        required = {"event_type", "task_id", "correlation_id", "attempt"}
        # 断言 1（字段完整性）：required <= event.keys() 是集合子集判断
        # ——required 必须是每个事件键集合的子集，即每条日志都必须带齐全部必需字段。
        # 用 all(...) 对所有事件成立。
        self.assertTrue(all(required <= event.keys() for event in events))
        # 断言 2（追踪号一致）：{event["correlation_id"] for event in events}
        # 收集所有日志的追踪号集合，断言它等于 {"C-1"}——同一次任务的所有日志必须挂着同一个追踪号。
        # 实测通过。
        self.assertEqual({event["correlation_id"] for event in events}, {"C-1"})


if __name__ == "__main__":
    unittest.main(verbosity=2)