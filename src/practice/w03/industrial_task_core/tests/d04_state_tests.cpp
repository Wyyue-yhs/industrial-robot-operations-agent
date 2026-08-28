#include "industrial/task_state_machine.hpp"

#include <array>
#include <iostream>
#include <stdexcept>
#include <string>

namespace {

void require(bool condition, const std::string& message) {
  if (!condition) {
    throw std::runtime_error{message};
  }
}

void require_rejected(industrial::TaskStateMachine& machine,
                      industrial::TaskStatus next,
                      const std::string& message) {
  bool rejected = false;
  try {
    machine.transition(next);
  } catch (const std::logic_error&) {
    rejected = true;
  }
  require(rejected, message);
}

void test_legal_success() {
  industrial::TaskStateMachine machine;
  require(machine.status() == industrial::TaskStatus::pending,
          "initial state must be pending");
  machine.transition(industrial::TaskStatus::running);
  require(machine.status() == industrial::TaskStatus::running,
          "pending to running must succeed");
  machine.transition(industrial::TaskStatus::succeeded);
  require(machine.status() == industrial::TaskStatus::succeeded,
          "running to succeeded must succeed");
}

void test_pending_cancel() {
  industrial::TaskStateMachine machine;
  machine.transition(industrial::TaskStatus::cancelled);
  require(machine.status() == industrial::TaskStatus::cancelled,
          "pending to cancelled must succeed");
}

void test_illegal_jump() {
  industrial::TaskStateMachine machine;
  require_rejected(machine, industrial::TaskStatus::succeeded,
                   "pending to succeeded must be rejected");
  require(machine.status() == industrial::TaskStatus::pending,
          "rejected jump must preserve pending state");
}

void test_same_rejected() {
  industrial::TaskStateMachine machine;
  require_rejected(machine, industrial::TaskStatus::pending,
                   "same-state transition must be rejected");
  require(machine.status() == industrial::TaskStatus::pending,
          "same-state rejection must preserve state");
}

void test_no_mutation() {
  industrial::TaskStateMachine machine;
  machine.transition(industrial::TaskStatus::running);
  const industrial::TaskStatus before = machine.status();
  require_rejected(machine, industrial::TaskStatus::pending,
                   "running to pending must be rejected");
  require(machine.status() == before,
          "illegal transition must not mutate state");
}

industrial::TaskStateMachine make_terminal(industrial::TaskStatus terminal) {
  industrial::TaskStateMachine machine;
  if (terminal == industrial::TaskStatus::succeeded ||
      terminal == industrial::TaskStatus::failed) {
    machine.transition(industrial::TaskStatus::running);
    machine.transition(terminal);
  } else {
    machine.transition(industrial::TaskStatus::cancelled);
  }
  return machine;
}

void test_terminals_closed() {
  constexpr std::array terminals{
      industrial::TaskStatus::succeeded,
      industrial::TaskStatus::failed,
      industrial::TaskStatus::cancelled};
  constexpr std::array targets{
      industrial::TaskStatus::pending,
      industrial::TaskStatus::running,
      industrial::TaskStatus::succeeded,
      industrial::TaskStatus::failed,
      industrial::TaskStatus::cancelled};

  int rejected = 0;
  for (const auto terminal : terminals) {
    for (const auto target : targets) {
      auto machine = make_terminal(terminal);
      try {
        machine.transition(target);
      } catch (const std::logic_error&) {
        ++rejected;
      }
    }
  }
  require(rejected == 15, "all 15 transitions from terminal states must be rejected");
}

}  // namespace

int main(int argc, char* argv[]) {
  if (argc != 2) {
    std::cerr << "usage: d04_state_tests <scenario>\n";
    return 2;
  }

  const std::string scenario{argv[1]};
  try {
    if (scenario == "legal_success") {
      test_legal_success();
    } else if (scenario == "pending_cancel") {
      test_pending_cancel();
    } else if (scenario == "illegal_jump") {
      test_illegal_jump();
    } else if (scenario == "same_rejected") {
      test_same_rejected();
    } else if (scenario == "no_mutation") {
      test_no_mutation();
    } else if (scenario == "terminals_closed") {
      test_terminals_closed();
    } else {
      std::cerr << "unknown state scenario: " << scenario << '\n';
      return 2;
    }
  } catch (const std::exception& error) {
    std::cerr << "state scenario failed: " << error.what() << '\n';
    return 1;
  }

  std::cout << "state scenario passed: " << scenario << '\n';
  return 0;
}
