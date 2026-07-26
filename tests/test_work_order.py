def process_work_order(records: list[dict[str, object]]) -> dict[str, list[dict[str, object]]]:
    for record in iter(records):

        acceptedlist = list[dict[str, object]]
        rejectlist = list[dict[str, object]]
        if('work_order_id' in record):
            if('station_id' in record):
                if ('priority' in record):
                    if('status' in record):
                        str1 = record.get('work_order_id')
                        str1.__str__().strip()
                        set().add(str1)
                        str2 = record.get('station_id')
                        str2.__str__().strip()
                        str2.upper().strip()
                        priority_val = record.get('priority')

                        if is_number(priority_val):
                            acceptedlist.append(record)
                        else:
                            rejectlist.append(record)
                           raise ValueError("invalid_priority")




def is_number(value) -> bool:
    """判断 value 是否为 int/float，且不是 bool"""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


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