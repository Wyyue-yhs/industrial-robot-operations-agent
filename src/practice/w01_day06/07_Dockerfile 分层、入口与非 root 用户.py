dockerfile = "FROM python:3.12-slim\nWORKDIR /app\n"
print("FROM " in dockerfile and "WORKDIR " in dockerfile)


from pathlib import Path

# 输入任意文本，输出"缺了哪些指令"的列表
# 检查器函数化，可复用可测试
def missing_instructions(text: str) -> list[str]:
    # 五类关键指令清单（注意都带尾随空格，避免误匹配到注释或变量名）	检查标准
    required = ["FROM ", "WORKDIR ", "COPY ", "USER ", "ENTRYPOINT "]
    # 列表推导式：遍历清单，凡是不在文本里的收集起来；.strip() 去掉尾随空格便于展示
    # 一行搞定"过滤 + 变形"
    return [item.strip() for item in required if item not in text]

# 读真实的 Dockerfile 文件（工作区里要有这个文件）	从"假想文本"升级到"真实文件"
text = Path("Dockerfile").read_text(encoding="utf-8")
# 实测输出 []：五类指令都在	静态规则满足
print(missing_instructions(text))


import unittest

# 比"在不在"更严：检查具体内容，问题累积成列表	更细粒度的尺子
def validate_dockerfile(text: str) -> list[str]:
    problems: list[str] = []
    if "FROM python:3.12-slim" not in text:
        problems.append("base")
    if "USER appuser" not in text:
        problems.append("non-root")
    if 'ENTRYPOINT ["python3", "-m"' not in text:
        problems.append("entrypoint")
    return problems


class DockerfileStaticTest(unittest.TestCase):
    def test_missing_user_is_reported(self) -> None:
        text = (
            "FROM python:3.12-slim\n"
            "ENTRYPOINT [\"python3\", \"-m\", \"industrial_task_service.cli\"]\n"
        )
        self.assertEqual(["non-root"], validate_dockerfile(text))


if __name__ == "__main__":
    unittest.main()