# W03-D03 RAII evidence

## Scope

This evidence belongs to the learner implementation in industrial_task_core.
It covers local C++ software-resource ownership only. It does not verify ROS 2,
hardware behavior, concurrency, an emergency stop, or a PLC safety chain.

## Inherited model

D02 established that Task is a value object, references are non-owning borrows,
and raw pointers are nullable observers. D03 keeps that model and adds one
stable owner for an ExecutionSession software responsibility.

## Ownership summary

- ExecutionSession owns its task_id_ value and active responsibility.
- The caller owns SessionAudit; the session borrows it by reference.
- Automatic storage is the default. No raw owning pointer is used.
- No real shared owner exists, so shared_ptr is not used.
- Copy and move operations are rejected at compile time.

## Verification environment

- Branch: learning/w03-d03
- Compiler: g++ 13.3.0 on Ubuntu 24.04 in WSL2
- CMake: 3.28.3
- Test subject: learner draft integrated and refactored with AI assistance
- Evidence level: CPP=R; PY=N; ROS=N

## Verification commands and observed results

1. cmake -S . -B build
   - Result: configuration and generation completed.
2. cmake --build build --parallel
   - Result: all targets built with -Wall, -Wextra, -Wpedantic, and -Werror.
3. ctest --test-dir build -N -R '^core\.session_'
   - Result: exactly 5 Session tests were registered.
4. ctest --test-dir build -R '^core\.session_' --output-on-failure
   - Result: 5/5 passed; 0 failed.
5. ./build/raii_demo normal, error, and cancel
   - Result for every mode: acquired=1 released=1; exit code 0.
6. ctest --test-dir build --output-on-failure
   - Result: full D01-D03 regression passed 10/10; 0 failed.
7. allocation scan over include, src, app, and tests
   - Result: only the four '= delete' function declarations matched.
     No new/delete allocation expression or malloc/free call was found.
8. scaffold-residue scan
   - Result: no scaffold marker remained in source or test files.

These runs verify the local C++ contract for normal return, exception unwinding,
idempotent explicit close, empty-ID construction failure, and software
cancellation. Compile-time assertions verify that copying and moving are
disabled and that destruction is noexcept.

## Failure record inherited from the independent draft

Removing a test call reduced the number of executed checks while the remaining
checks stayed green. This demonstrates that fewer tests are not stronger
evidence. A constructor bad_alloc experiment terminated the draft test program
because that program did not catch the injected exception; therefore it did not
verify the post-failure audit values. The integrated construction-failure test
verifies the frozen empty-ID path, while allocation-failure injection remains
unverified and must not be reported as passed.

## AI usage

- Learner independently completed the initial RAII draft in the separate
  w03-d03 repository.
- AI reviewed the draft, identified contract and evidence gaps, and performed
  the requested integration/refactoring after the independent stage ended.
- No reference implementation output is counted as learner execution evidence.
