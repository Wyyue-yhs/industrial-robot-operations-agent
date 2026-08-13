def create_once_sql(session_factory, task_row, idempotency_row):
    with session_factory.begin() as session:
        session.add(task_row)
        session.add(idempotency_row)
    # 离开with时一起commit；异常则一起rollback


