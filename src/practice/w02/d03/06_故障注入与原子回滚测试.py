def fail():
    raise RuntimeError("injected commit failure")

repository = InMemoryIdempotentTaskRepository(fail)



service = IdempotentCreateService(repository, lambda: TASK_ID)
with self.assertRaisesRegex(RuntimeError, "injected"):
    service.submit(
        idempotency_key="request-301",
        payload=self.payload,
        created_at=NOW,
    )


    