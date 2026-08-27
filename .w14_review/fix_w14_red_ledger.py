from pathlib import Path


def replace_once(text: str, old: str, new: str) -> str:
    count = text.count(old)
    if count != 1:
        raise RuntimeError(f"expected one match, got {count}: {old[:100]!r}")
    return text.replace(old, new, 1)


generator = Path(__file__).with_name("generate_w14.py")
text = generator.read_text(encoding="utf-8")
replacements = {
    '"reds":"同一idempotency_key的不同command_id都被ACCEPTED；构造后修改payload会改变fingerprint"':
    '"reds":"同一idempotency_key、不同command_id且changed payload的两条命令仍都被ACCEPTED；fingerprints_differ=true只作为同一失败合同的佐证"',
    '"fresh RED payload alias"':
    '"fingerprint变化佐证幂等冲突"',
    '"同key不同ID执行两次"':
    '"同key改payload仍执行两次"',
    '"fresh RED same key twice"':
    '"fresh RED same-key changed-payload"',
    '"reds":"七类fresh RED：Adapter key/payload 2、Fleet lease/reroute 2、隐私路径1、Unicode措辞2；外部动作仍0"':
    '"reds":"六类fresh RED：Adapter same-key changed-payload 1（fingerprint变化为佐证）、Fleet lease/reroute 2、隐私路径1、Unicode措辞2；外部动作仍0"',
    '"同key双命令或payload漂移被忽略"':
    '"同key改payload仍接收，fingerprint差异未触发冲突"',
    '"2 Adapter RED"':
    '"1 Adapter RED + fingerprint佐证"',
    '- fresh负探针七类RED/M：同key双命令、payload别名、浮点lease、隔离后静默重派、private路径逃逸、production‑ready与software e‑stop Unicode连字符绕过。':
    '- fresh负探针六类RED/M：同key changed-payload冲突未拒绝（fingerprint变化只是佐证）、浮点lease TTL、同task跨robot漂移、private路径逃逸、Unicode production-ready绕Linter、Unicode software e-stop绕Linter。',
    '> 当前诚实结论：参考工程107 M、static46 S；W14学习者Gate仍PARTIAL 0/7，七类fresh红灯未关闭，外部事实保持P/N。':
    '> 当前诚实结论：参考工程107 M、static46 S；W14学习者Gate仍PARTIAL 0/7，六类fresh红灯未关闭，外部事实保持P/N。',
    '## 4. 七类fresh红灯':
    '## 4. 六类fresh红灯',
    '同key双命令、payload别名、浮点lease、隔离后静默重派、private路径逃逸、Unicode production‑ready绕过、Unicode software e‑stop绕过。':
    '同key changed-payload冲突未拒绝（`fingerprints_differ=true`为佐证）、浮点lease TTL、同task跨robot漂移、private路径逃逸、Unicode production-ready绕Linter、Unicode software e-stop绕Linter。',
}
for old, new in replacements.items():
    text = replace_once(text, old, new)
if "七类fresh" in text or "7类fresh" in text:
    raise RuntimeError("old seven-red wording remains")
generator.write_text(text, encoding="utf-8", newline="\n")

probe = Path(__file__).with_name("probe_w14_gaps.py")
source = probe.read_text(encoding="utf-8")
old_block = '''    a = adapter("fake-amr-01")
    first = a.submit(command("CMD-001", "shared-key"), now=NOW)
    second = a.submit(command("CMD-002", "shared-key"), now=NOW)
    results["same_idempotency_key_two_commands"] = [first.status, second.status]

    mutable = command("CMD-003", "mutable-key")
    before = mutable.fingerprint()
    mutable.payload["goal"]["x"] = 9.0
    results["payload_alias_changes_fingerprint"] = before != mutable.fingerprint()
'''
new_block = '''    a = adapter("fake-amr-01")
    original = command("CMD-001", "shared-key")
    changed = command("CMD-002", "shared-key")
    changed.payload["goal"]["x"] = 9.0
    fingerprints_differ = original.fingerprint() != changed.fingerprint()
    first = a.submit(original, now=NOW)
    second = a.submit(changed, now=NOW)
    results["same_key_changed_payload_not_rejected"] = {
        "statuses": [first.status, second.status],
        "fingerprints_differ": fingerprints_differ,
    }
'''
source = replace_once(source, old_block, new_block)
probe.write_text(source, encoding="utf-8", newline="\n")
print("canonical W14 red ledger=6")
