#include "industrial/execution_session.hpp"

#include <iostream>
#include <stdexcept>
#include <string>
#include <type_traits>

static_assert(
    !std::is_copy_constructible_v<industrial::ExecutionSession>,
    "ExecutionSession must not be copy constructible");
static_assert(
    !std::is_copy_assignable_v<industrial::ExecutionSession>,
    "ExecutionSession must not be copy assignable");
static_assert(
    !std::is_move_constructible_v<industrial::ExecutionSession>,
    "ExecutionSession must not be move constructible");
static_assert(
    !std::is_move_assignable_v<industrial::ExecutionSession>,
    "ExecutionSession must not be move assignable");
static_assert(
    std::is_nothrow_destructible_v<industrial::ExecutionSession>,
    "ExecutionSession destructor must be noexcept");

namespace {

bool normal_path() {
  industrial::SessionAudit audit;
  bool contract_holds = false;
  {
    industrial::ExecutionSession session{"task-1", audit};
    contract_holds = session.task_id() == "task-1" && session.active() &&
                     audit.acquired == 1 && audit.released == 0;
  }
  return contract_holds && audit.acquired == 1 && audit.released == 1;
}

bool exception_path() {
  industrial::SessionAudit audit;
  bool caught = false;
  try {
    industrial::ExecutionSession session{"task-1", audit};
    throw std::runtime_error("simulated");
  } catch (const std::runtime_error&) {
    caught = true;
  }
  return caught && audit.acquired == 1 && audit.released == 1;
}

bool explicit_close_path() {
  industrial::SessionAudit audit;
  bool inactive_after_close = false;
  {
    industrial::ExecutionSession session{"task-1", audit};
    session.close();
    inactive_after_close = !session.active();
    session.close();
  }
  return inactive_after_close && audit.acquired == 1 && audit.released == 1;
}

bool construction_failure_path() {
  industrial::SessionAudit audit;
  bool caught = false;
  try {
    industrial::ExecutionSession session{"", audit};
    (void)session;
  } catch (const std::invalid_argument&) {
    caught = true;
  }
  return caught && audit.acquired == 0 && audit.released == 0 &&
         audit.events.empty();
}

void simulate_cancel(industrial::SessionAudit& audit) {
  industrial::ExecutionSession session{"task-1", audit};
  return;
}

bool cancel_path() {
  industrial::SessionAudit audit;
  simulate_cancel(audit);
  return audit.acquired == 1 && audit.released == 1;
}

}  // namespace

int main(int argc, char** argv) {
  if (argc != 2) {
    std::cerr << "expected one test case name\n";
    return 2;
  }

  const std::string test_case = argv[1];
  bool passed = false;
  if (test_case == "normal") {
    passed = normal_path();
  } else if (test_case == "exception") {
    passed = exception_path();
  } else if (test_case == "explicit_close") {
    passed = explicit_close_path();
  } else if (test_case == "construction_failure") {
    passed = construction_failure_path();
  } else if (test_case == "cancel") {
    passed = cancel_path();
  } else {
    std::cerr << "unknown test case: " << test_case << '\n';
    return 2;
  }

  std::cout << (passed ? "[PASS] " : "[FAIL] ") << test_case << '\n';
  return passed ? 0 : 1;
}
