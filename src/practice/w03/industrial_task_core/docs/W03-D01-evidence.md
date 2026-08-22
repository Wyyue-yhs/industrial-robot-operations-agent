# W03-D01 build and link evidence

## Project structure

```text
task.hpp declaration
       |
       v
task.cpp -> industrial_task_core static library
                      |              |
                      v              v
                 task_demo       task_tests
```

The core library publishes its include directory and C++17 requirement. Warning
flags are private target properties. Both executables link the same core target.

## Required checks

```bash
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
```

Expected registered tests are `core.task_demo` and `core.task_contract`. The
contract executable checks the three getters, the summary, and rejection of an
empty task ID or workstation.

## Failure evidence

- `failure-a-undefined-reference.txt`: declaration remained but the matching
  definition was missing, so compilation succeeded and linking failed.
- `failure-b-multiple-definition.txt`: a non-inline header definition appeared
  in multiple translation units, so linking rejected duplicate symbols.

These local build and test results cover this C++ exercise only. They do not
verify ROS 2, hardware integration, robot behavior, or physical safety.
