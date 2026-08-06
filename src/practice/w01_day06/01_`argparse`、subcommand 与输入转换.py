# 引入 Python 标准库自带的命令行解析工具（零依赖，装完 Python 就有）(告诉解释器："我要请这个工具来帮忙")
import argparse
# 创建"参数管家"对象，负责登记、检查、报错、生成帮助文档(请了一位"参数管家")
# 实例化一个解析器对象；它会记住之后注册的所有参数，并负责解析、报错、生成帮助
parser = argparse.ArgumentParser()
# 声明一个参数：名字 --station，必填。不传？管家直接报错退出
# --station 是长选项名（双横线开头）；required=True 表示它必须出现在命令行里，否则 parse_args 时会打 usage 到 stderr 并以退出码 2 终止
# 声明："调用时必须传 --station，否则程序直接死掉"
parser.add_argument("--station", required=True)
# 按注册规则逐个匹配参数，把 --station 后面的 ws-01 作为它的值，打包成 Namespace 对象赋给 args；真实程序里写 parse_args() 会自动读 sys.argv
# 把"模拟的命令行"交给管家解析，返回一个 Namespace 对象。真实程序里写 parse_args()（不传参，自动读 sys.argv）
# 把"命令行字符串"变成"程序里的数据"
args = parser.parse_args(["--station", "ws-01"])
#取解析结果。注意：--station 自动变成了 args.station（连字符转下划线）
# 参数名去横杠转下划线作为属性名（--station → station），所以是 args.station
# 取出用户传的值，输出 ws-01
print(args.station)
# ws-01          ← 片段1



print("middle")
import argparse
# 创建"参数管家"对象，负责登记、检查、报错、生成帮助文档
parser = argparse.ArgumentParser()
# 给管家注册"子命令"能力。dest="command" 表示子命令名存到 args.command；required=True
# 表示必须给一个子命令，否则报错
# 给总解析器开启"子命令"功能，返回一个子命令容器；
# dest="command" 表示子命令名会存进 args.command；
# required=True 表示必须指定一个子命令，否则报错退出
# 总管家说："我的手下必须有分管部门"
commands = parser.add_subparsers(dest="command", required=True)
# 注册一个叫 get 的子命令，并返回它自己的解析器（一个子命令一棵小树）
# 注册一个名为 get 的子命令，返回属于它自己的解析器；每个子命令都是独立小树，参数互不干扰
# 设立"get 部门"，get 从此存在
get_parser = commands.add_parser("get")
# 子命令 get 有专属参数 --task-id，同样必填
# get_parser.add_argument:参数挂在 get 自己的解析器上，所以只有用 get 时才需要 --task-id
# 部门专属参数，别的命令不用管
get_parser.add_argument("--task-id", required=True)
# 解析后：args.command == "get"、args.task_id == "t-001"，输出 get t-001
#总解析器先识别子命令 get，
# 再交给 get 的解析器处理 --task-id；
# 结果 args.command="get"、args.task_id="t-001"..
# 两级解析一次完成
args = parser.parse_args(["get", "--task-id", "t-001"])
# dest="command" 让子命令名可访问；属性名仍是横杠转下划线
# 输出 get t-001
print(args.command, args.task_id)


print("difficulty")
import argparse
import unittest
from uuid import UUID

# 把"解析+转换"逻辑包成纯函数，入参 argv 可注入（方便测试喂假数据）；注解只提示不强制
# 解析逻辑独立成函数，可测、可复用
def parse_task_id(argv: list[str]) -> UUID:
    parser = argparse.ArgumentParser()
    # 全篇精髓：type 是"转换器"。argparse 拿到字符串后调用 UUID(字符串)；
    # 成功则存 UUID 对象，失败则打 invalid UUID value: 'bad' 到 stderr 并退出码 2（实测确认）
    # 格式校验交给管家，转换失败自动报错
    parser.add_argument("--task-id", required=True, type=UUID)
    # 解析后直接取 task_id 返回，此时已是 UUID 对象
    # 返回强类型结果
    return parser.parse_args(argv).task_id

# 继承测试基类，获得断言方法	建一个测试套件
class ParserTest(unittest.TestCase):
    # 方法名以 test_ 开头 → 被测试框架自动发现执行	正常路径用例
    def test_valid_uuid(self) -> None:
        #
        value = parse_task_id(
            ["--task-id", "00000000-0000-0000-0000-000000000001"]
        )
        # UUID 对象的 .int 是 128 位整数表示；000...001 的整数就是 1	验证"转换结果正确"
        self.assertEqual(1, value.int)

    def test_invalid_uuid_exits_two(self) -> None:
        # 上下文管理器断言"括号里的代码必须抛 SystemExit"，
        # 否则测试失败；argparse 对非法输入正是抛 SystemExit 来终止进程
        # 验证"失败路径"
        with self.assertRaises(SystemExit) as caught:

            parse_task_id(["--task-id", "bad"])
        #     断言退出码必须是 2（Unix 约定：2 = 用法错误）
        # 连"死法"都要正确
        self.assertEqual(2, caught.exception.code)


if __name__ == "__main__":
    unittest.main()