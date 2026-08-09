
# 简单案例
import json
# Python 字典，内存里的任务数据	要持久化的对象
task = {"task_id": "t-001", "status": "pending"}
# 字典 → JSON 字符串（序列化）；sort_keys 键排序
# 数据变成文本，才能写进文件
encoded = json.dumps(task, sort_keys=True)
# JSON 字符串 → 字典（反序列化）
# 把文本还原回可编程的数据
decoded = json.loads(encoded)
# 还原后的字典按键取值，实测输出 pending	往返无损，数据完整性闭环
print(decoded["status"])# pending


# 中等案例
import json
# 面向对象的路径库（现代替代 os.path）；Path 对象自带 .exists() .read_text() .write_text()
# 路径即对象，操作即方法
from pathlib import Path

# 注解：入参必须传 Path，返回字典	明确输入输出
def load_state(path: Path) -> dict[str, object]:
    # 文件不存在 = 新仓库第一次启动	"缺失"这一种边界
    if not path.exists():
        # 返回默认空状态，而不是报错	缺失 = 从头开始，合理兜底
        return {"tasks": {}, "events": {}}
    # 读文件 → 解析成 Python 对象；encoding="utf-8" 显式指定，跨平台不乱码
    # 读取 + 反序列化一步完成
    value = json.loads(path.read_text(encoding="utf-8"))
    # 校验解析结果根必须是对象（JSON 的 {...}）	防御：文件存在但内容不是对象
    if not isinstance(value, dict):
        # 根类型不对 → 显式报错	损坏绝不静默吞掉
        raise ValueError("state root must be an object")
    return value

# 实测输出 {'tasks': {}, 'events': {}}	缺失路径验证通过
print(load_state(Path("missing-state.json")))  #`{'tasks': {}, 'events': {}}`



# 困难案例
import json
import tempfile
import unittest
from pathlib import Path

# 仓储（Repository）模式：把"任务数据怎么落盘/读取"封装成一个类，业务代码不碰文件细节
# 存储的"接口人"
class JsonTaskRepository:
    # 构造时只记住文件路径，不读文件
    # 路径注入，方便测试换临时文件
    def __init__(self, path: Path) -> None:
        self.path = path
    # 创建任务的落盘逻辑
    # 仓储的一个方法（课程完整版还有 get/list/delete，方法名是契约）
    def create(self, task_id: str) -> None:
        # 先假设空仓库	兜底起点
        state = {"tasks": {}}
        #每次操作都重新读文件（这是本节灵魂）
        # 不用内存里可能过期的旧数据
        if self.path.exists():
            #
            state = json.loads(self.path.read_text(encoding="utf-8"))
        #     重复 ID → 明确报错（业务规则）
        #     数据完整性靠代码守
        if task_id in state["tasks"]:
            raise ValueError("duplicate task")
        # 内存中登记新任务	改内存
        state["tasks"][task_id] = {"status": "pending"}
        # 把整个 state 序列化后整体写回文件
        # 磁盘上始终是完整、一致的一份 JSON
        self.path.write_text(json.dumps(state), encoding="utf-8")


class RepositoryTest(unittest.TestCase):
    def test_two_instances_share_file_state(self) -> None:
        # 自动创建并在块结束时自动删除的临时目录	测试不留垃圾文件
        with tempfile.TemporaryDirectory() as directory:
            # 两次 create("t-001")
            # 两个独立实例先后操作同一个文件	模拟两次独立命令
            path = Path(directory) / "state.json"
            JsonTaskRepository(path).create("t-001")
            # 断言第二次创建必须抛 ValueError 且消息含 "duplicate"	跨实例状态共享被验证
            with self.assertRaisesRegex(ValueError, "duplicate"):
                JsonTaskRepository(path).create("t-001")


if __name__ == "__main__":
    unittest.main()






