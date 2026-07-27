

def process_work_orders(records: list[dict[str, object]]) -> dict[str, list[dict[str, object]]]:
    REQUIRED=['work_order_id','station_id','priority','status']

    # Python
    # 需要同时具备：
    # 变量名: 类型标注 = 实际对象
    acceptedlist: list[dict[str, object]] = []
    rejectlist: list[dict[str, object]] = []
    orderSet: set[str] = set()
    resultmap: dict[str, dict[str, object]] = {}
    # enumerate 是重点
    for i,record in enumerate(records):
        if('work_order_id'not in record.keys()
                or 'station_id' not in record.keys()
                or 'priority' not in record.keys()
                or 'status' not in record.keys()):
            rejectlist.append({"index": i, "code": "missing_field"})
            continue

        work_order_id = record.get('work_order_id')
        work_order_id= work_order_id.__str__().strip()


        station_id = record.get('station_id')
        station_id=station_id.__str__().strip()
        station_id=station_id.upper().strip()



        status= record.get('status').__str__().strip().upper()


        priority_val = record.get('priority')


        if not work_order_id:
            code='blank_id'
        elif not station_id:
            code='blank_station'
        elif not is_number_or123(priority_val):
            code = 'invalid_priority'
        elif  status!='OPEN':
            code = 'status_not_open'
        elif orderSet.__contains__(work_order_id):
            code='duplicate_id'
        else:
            orderSet.add(work_order_id)
            acceptedlist.append({
                'work_order_id': work_order_id,
                'station_id': station_id,
                'priority': priority_val,
            })
            continue

        rejectlist.append({"index": i, "code": code})

    acceptedlist.sort(key=lambda x: [x['priority'], x['work_order_id']])

    resultmap.update({"accepted": acceptedlist, "rejected": rejectlist});
    return resultmap





def is_number_or123(value) -> bool:
    """判断 value 是否为 int.并且在题目要求范围内"""
    return  type(value) is int and value in {1,2,3}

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
