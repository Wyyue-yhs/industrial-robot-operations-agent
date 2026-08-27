from pathlib import Path

path = Path(__file__).with_name("generate_w14.py")
text = path.read_text(encoding="utf-8")

replacements = {
    '"bool(assessment.hard_gate_failures)"':
    '"len(assessment.hard_gate_failures) > 0"',
    '"not all(checks)"':
    '"any(type(value) is not bool or value is not True for value in checks.values())"',
    '"set(items) != W14_GATE_REQUIREMENTS"':
    '"len(items) != len(W14_GATE_REQUIREMENTS) or len({item.name for item in items}) != len(items) or {item.name for item in items} != set(W14_GATE_REQUIREMENTS)"',
    '"not demo.learner_recorded"':
    '"demo.learner_recorded is not True"',
    '"application.status == \'APPLIED\' and not application.receipt"':
    '"application.status == \'APPLIED\' and application.receipt is None"',
    '"attempt.number > 1 and not attempt.retest_of"':
    '"attempt.number > 1 and attempt.retest_of is None"',
    'f"    if not context[\'{m[\'context_key\']}\']:",':
    'f"    if context.get(\'{m[\'context_key\']}\') is not True:",',
    'if line.strip().startswith("if not context"):':
    'if line.strip().startswith("if context.get"): ',
}

for old, new in replacements.items():
    count = text.count(old)
    if count != 1:
        raise RuntimeError(f"expected one match, got {count}: {old}")
    text = text.replace(old, new, 1)

path.write_text(text, encoding="utf-8", newline="\n")
print("fixed W14 gate content")
