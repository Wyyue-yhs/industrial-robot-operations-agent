#  简单案例
# 标准库的面向对象路径库；Path 是跨平台的路径对象	引入"路径即对象"工具
from pathlib import Path
# Path 支持用 / 运算符拼接路径（这是运算符重载，不是除法！）；
# 会自动按当前操作系统生成正确的分隔符（Windows 用 \，Linux 用 /）	告别手工拼字符串斜杠
path = Path(".local") / "state.json"
# parent 父目录、name 文件名、suffix 扩展名；
# 实测输出 .local state.json .json
# 路径的各个组成部分都可以"取"出来
print(path.parent, path.name, path.suffix)

# 中等案例
import json
from pathlib import Path


def atomic_write(path: Path, value: object) -> None:
    # 递归创建父目录：parents=True 连多级一起建，exist_ok=True 已存在不报错
    # 目录不在？顺手建好
    path.parent.mkdir(parents=True, exist_ok=True)
    #with_suffix 替换扩展名：state.json → state.json.tmp，临时文件与目标同目录（这是关键设计！）
    # 起一个临时文件名
    temporary = path.with_suffix(path.suffix + ".tmp")
    # 把数据序列化后先写进临时文件
    # 不直接动目标文件
    temporary.write_text(json.dumps(value), encoding="utf-8")
    # replace = 系统级 rename：把临时文件"顶替"掉目标文件；
    # rename 是文件系统的原子操作——要么旧文件完整、要么新文件完整，绝无半截状态
    # 原子替换，一步到位
    temporary.replace(path)

# 实测输出 {"ok": true}	写入成功验证
atomic_write(Path(".local/demo.json"), {"ok": True})
print(Path(".local/demo.json").read_text(encoding="utf-8"))



# 困难案例
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


def atomic_write(path: Path, value: object) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    #
    temporary.write_text(json.dumps(value), encoding="utf-8")
    temporary.replace(path)


class AtomicWriteTest(unittest.TestCase):
    def test_replace_failure_preserves_old_target(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "state.json"
            # 先造一份"旧数据"
            # 模拟磁盘上已有数据
            target.write_text('{"version": 1}', encoding="utf-8")
            # 把 Path.replace 整体替换成一个"每次调用都抛 OSError"的假方法
            # 模拟 rename 失败（磁盘故障）
            with patch.object(Path, "replace", side_effect=OSError("disk error")):
                # 断言"这段代码必须抛 OSError 且消息含 disk error"
                # 失败必须显式暴露，不允许被吞掉
                with self.assertRaisesRegex(OSError, "disk error"):
                    # 执行带故障的原子写	新数据已经写进 .tmp，但替换失败
                    atomic_write(target, {"version": 2})
            #         关键断言：目标文件内容还是旧版本
            #         替换失败 = 旧数据完好无损
            self.assertEqual({"version": 1}, json.loads(target.read_text()))


if __name__ == "__main__":
    unittest.main()
