def worker_tasks() -> list[asyncio.Task[object]]:
    return [
        task
        #枚举**当前事件循环所有存活任务**。
        for task in asyncio.all_tasks()
        # **排除自己**——当前测试本身也是一个 Task（教程常见错误：断言"所有 Task 为空"会把当前测试算进去，永远失败）。
        if task is not asyncio.current_task()
        and task.get_name().startswith(("task-worker", "execute-"))
    ]


async def assert_no_worker_tasks() -> None:
    # **让位一次**——给"即将结束但还没结束"的任务一个完成的机会（这里正确地用了 sleep(0) 的"让位"语义，不是业务等待）。
    await asyncio.sleep(0)
    #只保留**未完成**的——已完成的任务不算孤儿。
    live = [task.get_name() for task in worker_tasks() if not task.done()]
    # **有孤儿就失败，且列出名字**——诊断信息直接给出泄漏的任务是谁。
    if live:
        raise AssertionError(f"orphan tasks: {live}")



def classify_worker_evidence(
    *, stdlib_tests: bool, external_queue: bool
) -> dict[str, str]:
    return {
        "in_process_worker": "R" if stdlib_tests else "N",
        "external_queue": "R" if external_queue else "P",
        "physical_estop": "N",
    }

