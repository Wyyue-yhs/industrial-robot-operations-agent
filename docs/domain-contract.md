Input: Mapping[str, object] with task_id, workstation_id, deadline, priority, retry_limit

Output: InspectionTask(status=pending) and JSON-friendly dictionaries

Allowed: pending→approved/cancelled; approved→running/cancelled;
         running→completed/failed/cancelled

Terminal: completed, failed, cancelled

Time: timezone-aware; deadline > created_at

Retry: integer 0..3; bool is rejected

