

# Phase 1 Evidence

## W01-D01

- Ubuntu/Python/Git versions:
  Ubuntu 24.04.4 LTS on WSL2; Python 3.12.3; Git 2.43.0.

- Task A start/end time and raw commit:
  Exact start/end time was not accurately recorded.
  Raw baseline commit: d1b1131.

- Task A completed requirements:
  Implemented required-field validation, whitespace cleanup, station ID
  normalization, strict integer priority validation, OPEN-status validation,
  duplicate detection, accepted-order sorting, and input immutability.

- Task B first failing output:
  The first retained failure was a PyCharm/WSL runner error:
  FileNotFoundError for /tmp/.../tests/test_attempt.py.
  A separate first business-logic failure output was not preserved.

- Debugger/traceback steps:
  1. Read the traceback from its final exception line.
  2. Confirmed that PyCharm was looking for a nonexistent temporary test path.
  3. Replaced the broken native test configuration with a Python module
     configuration using `python3 -m unittest`.
  4. Replaced the relative tests path with the absolute Ubuntu tests path.
  5. Reran the complete test suite and confirmed exit code 0.

- Fixed test output:
  `Ran 6 tests in 0.000s`
  `OK`
  `Process finished with exit code 0`

- Normal, boundary, and failure evidence:
  Normal work-order processing and sorting passed.
  Missing fields and bool priority values were rejected.
  Blank station, non-OPEN status, duplicate ID, blank order ID,
  unsupported attempt status, and caller-list immutability were tested.

- Official-document queries:
  Python Packages x1;
  Packaging Python Projects x1;
  pyproject.toml specification x1;
  unittest x1;
  typing x1.

- Three Python gaps:
  1. Python truthiness, including `if not value`.
  2. Mutable default arguments and copying caller-provided lists.
  3. Python collection and type semantics, including list comprehensions,
     dictionaries, sets, and why bool must not be accepted as int here.

- AI used after independent blocks:
  AI was used after the independent Task A baseline was saved.
  It was used for error explanations, code review, test suggestions,
  Python/Java comparisons, and PyCharm WSL configuration diagnosis.
  Task A and Task B final implementations were completed with AI coaching.

- AI suggestion rejected or changed:
  Recreating the WSL interpreter and adding path mappings did not fix the
  PyCharm `/tmp/...` test-runner problem.
  That approach was abandoned and replaced with a normal Python module
  configuration running `python3 -m unittest`.

- Unverified software:
  pip, pytest, Ruff, coverage.py, and WSL proxy download connectivity remain
  pending/unverified. They are not blockers for W01-D01.

- Self-assessment score:
  90/100.
  The required behavior and tests pass, but independent Python implementation,
  debugging evidence preservation, and Python code fluency still need improvement.

- Overtime:
  Night overtime was used. This will be avoided in the following study days.

- Tomorrow's first action:
  Read the W01-D02 task document, then begin Enum, dataclass, and input
  validation work without installing unrelated robot-development software.

## W01-D02

- Goal:
  Implemented an immutable and validated inspection-task domain model with
  whitelisted state transitions and stable serialization.

- Deliverables:
  `domain.py`, `test_domain.py`, and `domain-contract.md`.

- Test evidence:
  D02 fixed tests: 8/8 passed.
  Full D01+D02 regression: 14/14 passed.

- Evidence files:
  `evidence/w01_d02/unittest-domain.txt`
  `evidence/w01_d02/unittest-all.txt`

- AI assistance:
  AI was used for Python concept explanations, incremental hints, code review,
  traceback analysis, and PyCharm/WSL diagnosis.

- Independent checkpoints:
  The planned 90-minute and 180-minute checkpoint files were not preserved.
  They were not recreated after the fact.

- Unverified software:
  Pydantic, pytest, and Ruff were not installed or claimed as validated.

- Code commit:
  `fe2d4f6` — `2026/7/28/17:46 finish d02`