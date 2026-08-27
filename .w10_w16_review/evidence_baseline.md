# W10–W16 root fresh evidence baseline

Captured on 2026-08-11 (Asia/Shanghai). These observations bound mentor-document claims; they do not prove learner completion or external actions.

## W10 reference

- Source: original full course tree, `W10_参考代码_静态与Fallback已验证`.
- Python 3.12 unittest: 91/91 passed, failure/error/skip = 0, exit 0, 0.029 s (`M`, fallback/reference only).
- Static validation: 22 Python files, 24 VLM manifest cases, static issues 0 (`S`).
- Static unsafe-path counters: `agent_cmd_vel=0`, `agent_industrial_write=0`, `replay_side_effect=0`, `twin_control=0`, `vlm_direct_control=0` (`S`, not deployment proof).
- `siemens_edge_runtime_verified=False`.
- README boundary: reference has only M/S. ROS, Docker deployment, simulation, real VLM, camera, Siemens Industrial Edge, TIA/PLC and formal application remain P unless learner raw exists.

## Phase 5 reference used by W11–W12

- Source: original full course tree, `Phase5_参考代码_阶段集成`.
- Python 3.12 unittest: 135/135 passed, failure/error/skip = 0, exit 0, 1.195 s (`M/E1`).
- Isolated copied reference produces 134 passes plus one `StopIteration` because `test_payload_matches_actual_phase4_parser` locates a sibling `Phase4_*` directory. This is a staging-layout error, not a product failure; use the full-tree run as authoritative.
- README boundary: stdlib/FakeSession paths are M/E1 and static checks are S. Real camera, PyTorch training, ONNX Runtime, ROS 2, AMR, Siemens Industrial Edge and independent edge hardware remain P unless learner raw exists.
- Frozen learner gate remains `gate_b=pending`, `gate_b_passed_items=0/12`, `phase5_status=partial/P`, `vlm_p1=no_go`.

## Phase 6 reference used by W13–W16

- Source: shared staged `Phase6_参考资产`.
- Python 3.12 unittest: 107/107 passed, failure/error/skip = 0, exit 0, 1.498 s (`M`, reference only).
- Static validation: 46 Python files, static errors 0 (`S`).
- Fresh fixtures written only under `/tmp`:
  - Gate C: `PARTIAL 0/12`.
  - W13: `PARTIAL 0/7`.
  - W14: `PARTIAL 0/7`.
  - W15: `PARTIAL 0/7`.
- These fixture states are not learner scores. Current learner evidence, recordings, current job snapshots, applications, outreach, public release, demo upload, LinkedIn edits, blog publication, interviews, offers and work authorization remain P/N unless trustworthy learner or external receipts exist.
- E1 Fake Robot/Fleet is not production. ROS/Nav2 simulation is not a deployed AMR. Software cancel is not physical E-stop. Industrial Edge-aligned is not Siemens platform experience. Gate C passed would not imply offer or work authorization.

## Writing rule

Each daily mentor document must separate:

1. reference test observations (M),
2. source/static observations (S),
3. real runtime observations with raw evidence (R/E2–E5 where applicable),
4. planned but unrun work (P), and
5. prohibited/not-applicable external actions (N).

No aggregate boolean may hide named hard requirements in a Gate.
