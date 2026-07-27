# 故意有Bug的起始代码，只用于60分钟调试题



def record_attempt(order_id: str, status: str, attempts:list[dict[str,str]]|None=None) -> list[dict[str,str]]:
    # result=list()
    # if attempts is not None:
    #   result=list(attempts)

    result =list(attempts) if attempts is not None else []
    require =["OK","FAILED"]

    order_id = str(order_id).strip().upper()
    if not order_id:
        raise ValueError("order_id must not be blank")
    status = str(status).strip().upper()
    if status not in require:
        raise ValueError("unsupported status")
    elif status== "OK":
        status = "SUCCEEDED"
    elif status == "FAILED":
        status = "FAILED"


    result.append({"order_id": order_id, "status": status})
    return result