
# Application Service 类：负责编排用例（本单元主角）	值班长登场
class Service:
    # 构造器接收依赖；注解写 object（宽泛类型，真实项目应写 Repository Protocol）
    # 依赖由外部传入，而不是自己 new
    def __init__(self, repository: object) -> None:
        # 把外部给的依赖存起来	收下"档位"
        self.repository = repository

# 外部先造好一个"内存仓库"（演示里就是个 dict）
# 依赖在入口处准备
repo = {"kind": "memory"}
# 把依赖注入进 Service	组装动作发生在外面
service = Service(repo)
# Service 通过注入的依赖工作，实测输出 memory
# 注入成功
print(service.repository["kind"])

# dataclass 自动生成 __init__ 等样板代码；
# replace 复制对象并只改指定字段
# 含义：少写样板、安全改值
from dataclasses import dataclass, replace

# frozen=True → 实例不可变：任何字段赋值都抛 FrozenInstanceError（实测确认）
# 状态只能走领域方法改，不能外部硬改
@dataclass(frozen=True)
class Task:
    status: str
    # 状态机规则住在实体里——实体知道自己能不能取消
    # 规则内聚在领域层
    def cancel(self) -> "Task":
        # 合法前态守卫：只有 pending 才能 cancel，否则抛语义化 conflict（不泄漏任何数据结构异常）
        # 非法操作被领域方法拦下
        if self.status != "pending":
            raise ValueError("conflict")
        # replace 返回新对象，原对象不动
        # 不可变对象"改" = 造新对象
        return replace(self, status="cancelled")

# 实测输出 cancelled	合法转换成功
print(Task("pending").cancel().status)



import unittest
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Task:
    task_id: str
    status: str = "pending"

# 测试替身：内存实现，不碰真文件；与 D03 Repository 接口一致（鸭子类型）
# 假档案员，只记不存
class FakeRepository:
    def __init__(self, task: Task) -> None:
        self.task = task
        # 记录每次 save_transition 收到的事件（起止状态对）
        # 调用历史 = 可断言
        self.events: list[tuple[str, str]] = []
    # 模仿真实 Repository 的持久化接口：一次调用同时收"新实体 + 事件"	接口契约
    def save_transition(self, task: Task, event: tuple[str, str]) -> None:
        #  存新实体、记事件
        # Fake 忠实记录"被交了什么档"	副作用可查
        self.task = task
        self.events.append(event)

#Service 层的编排函数（值班长）	按流程办事
def cancel(repository: FakeRepository) -> Task:
    # 与实体规则一致（理想应直接调 task.cancel()，此处是课程简化版）	守卫前置
    if repository.task.status != "pending":
        raise ValueError("conflict")
    #调状态机得到新实体	拿到转换结果
    changed = replace(repository.task, status="cancelled")
    # 一个调用同时持久化新实体 + 唯一事件	业务动作一次交付
    repository.save_transition(changed, ("pending", "cancelled"))
    return changed


class ServiceTest(unittest.TestCase):
    def test_cancel_saves_exactly_one_event(self) -> None:
        repository = FakeRepository(Task("t-001"))
        # 既断言结果（状态 = cancelled），又断言副作用（事件恰好一个 [("pending", "cancelled")]）	结果和副作用一起验收
        self.assertEqual("cancelled", cancel(repository).status)
        self.assertEqual([("pending", "cancelled")], repository.events)


if __name__ == "__main__":
    unittest.main()
