
# 简单案例
import json

payload = {"ok": True, "task_id": "t-001"}
# dumps 把字典序列化成 JSON 字符串；
# sort_keys=True 让键按字母序排列（ok < task_id，所以 ok 在前）
# 把数据变成一行可传输的 JSON 文本，且顺序稳定
print(json.dumps(payload, sort_keys=True))


#  中等案例
import json

#把"错误渲染"包成纯函数，入参注入、返回字符串而不是直接 print——可复用、可测试（错误渲染逻辑独立）
def render_error(code: str, message: str) -> str:
    # 错误也走统一外壳：ok 字段 + error.code + error.message 嵌套结构
    # 错误是有格式的，不是一句文本
    return json.dumps(
        {"error": {"code": code, "message": message}, "ok": False},
        # 覆盖默认分隔符 (", ", ": ")，去掉所有空格，输出最紧凑
        # 省字节数（日志体积、带宽）
        separators=(",", ":"),
        # 同片段 1，键排序稳定	输出可预期
        sort_keys=True,
    )

# 实测输出：{"error":{"code":"TASK_NOT_FOUND","message":"task does not exist"},"ok":false}
# 调用方一解析就知道：错在哪个 code、人话是什么
print(render_error("TASK_NOT_FOUND", "task does not exist"))


# 困难案例
# 提供 redirect_stdout 上下文管理器，临时把 sys.stdout 换掉	测试里"接管"print 的输出
import contextlib
# StringIO() 是内存里的"假文件"，字符串可写可读	接住被重定向的输出
import io
import json
import unittest

# CLI 主函数：输入参数数组，返回退出码（不再是无返回值的脚本）	程序变成"可测试、可调用"的函数
def main(argv: list[str]) -> int:
    #合法调用只有 ["ping"] 一种；空数组、未知参数都算非法	严格白名单校验
    if argv != ["ping"]:
        # 已知输入错误 → 结构化错误 JSON（注意此处没 sort_keys，键序按字面，但测试不依赖键序）
        # 错误用数据表达，不是一句话
        print(json.dumps({"ok": False, "error": {"code": "INVALID_INPUT"}}))
        # 用法/输入错误退出码 2（Unix 约定，和 argparse 报错是同一个码）	调用方靠退出码分流
        return 2
    #  成功分支	ok:true + return 0	0 = 成功
    print(json.dumps({"ok": True, "result": "pong"}))
    return 0


class OutputContractTest(unittest.TestCase):
    def test_failure_is_one_json_line_and_exit_two(self) -> None:
        # 造一个内存文件	准备"接收 stdout"
        output = io.StringIO()
        #上下文期间所有 print 都写进 output 而不是终端；with 块结束自动还原
        # 测试隔离，不污染真 stdout
        with contextlib.redirect_stdout(output):
            code = main([])
        #把捕获内容按行拆开	准备逐行验证
        lines = output.getvalue().splitlines()
        # 断言退出码是 2	死法必须正确
        self.assertEqual(2, code)
        # 断言输出恰好一行——这就是"一行 JSON 契约"	多打一个 "done" 都算违约
        self.assertEqual(1, len(lines))
        # 把这一行解析成 JSON 再按键取值断言	按语义断言，不按字符串顺序断言
        self.assertEqual("INVALID_INPUT", json.loads(lines[0])["error"]["code"])


if __name__ == "__main__":
    unittest.main()