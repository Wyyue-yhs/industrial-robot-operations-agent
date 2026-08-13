"""D03 最小闭环预演（迁移桥墩⑤）：canonical + fingerprint 的地基是否稳定。

20 分钟热身：把「同一个内容只有一种写法 → 指纹稳定」跑出真实输出。
写完整 idempotency.py 时，你只是在放大这段已验证的模式。
"""
import hashlib
import json


def canonical(payload):
    return json.dumps(
        payload,
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
        sort_keys=True,
    )


def fingerprint(payload):
    return hashlib.sha256(canonical(payload).encode("utf-8")).hexdigest()


a = {"retry_limit": 1, "priority": "normal", "workstation_id": "WS-03"}
b = {"workstation_id": "WS-03", "priority": "normal", "retry_limit": 1}  # 同内容，键乱序
c = {"retry_limit": 2, "priority": "normal", "workstation_id": "WS-03"}  # retry_limit 变了
d = {"retry_limit": 1, "priority": "normal", "workstation_id": "WS-03",
     "extra": None}  # 多了个 null 键

print("a vs b 同内容乱序 -> 指纹相同?", fingerprint(a) == fingerprint(b))
print("a vs c 内容不同   -> 指纹相同?", fingerprint(a) == fingerprint(c))
print("a vs d 多一个 null -> 指纹相同?", fingerprint(a) == fingerprint(d))
print("指纹长度:", len(fingerprint(a)))
print("canonical 输出:", canonical(a))
try:
    fingerprint({"n": float("nan")})
except ValueError as e:
    print("NaN 被拒绝:", e)
