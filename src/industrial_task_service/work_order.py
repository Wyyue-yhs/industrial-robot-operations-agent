def process_work_order(record: list[dict[str, object]]) -> dict[str, list[dict[str, object]]]:
    raise NotImplementedError("独立完成后删除本行")
    for i in iter(record):
        print(i)
# input
# {
#     "work_order_id": " WO-001 ",
#     "station_id": " ws-01 ",
#     "priority": 2,
#     "status": "open",
# }


# output
# {
#     "accepted": [
#         合法工单,
#         合法工单,
#     ],
#     "rejected": [
#         {"index": 原始位置, "code": "错误原因"},
#     ],
# }
#
SAMPLE = [
    {"work_order_id": " WO-001 ", "station_id": " ws-01 ", "priority": 2, "status": "open"},
    {"work_order_id": "WO-002", "station_id": " ", "priority": 1, "status": "OPEN"},
    {"work_order_id": "WO-003", "station_id": "ws-02", "priority": 3, "status": "DONE"},
    {"work_order_id": "WO-004", "station_id": "ws-01", "priority": 1, "status": "OPEN"},
    {"work_order_id": "WO-004", "station_id": "ws-03", "priority": 2, "status": "OPEN"},
]

if __name__ == '__main__':
    print(process_work_order(SAMPLE))