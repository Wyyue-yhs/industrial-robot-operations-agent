#include "industrial/task.hpp"

#include <iostream>
#include <stdexcept>

namespace {

int failures = 0;

void require(bool condition, const char* name) {
  if (condition) {
    std::cout << "[PASS] " << name << '\n';
  } else {
    std::cout << "[FAIL] " << name << '\n';
    ++failures;
  }
}

}  // namespace

int main() {
  const industrial::Task task{
      "task-1", "ws-01", industrial::Priority::high};

  require(task.id() == "task-1", "id getter");
  require(task.workstation() == "ws-01", "workstation getter");
  require(task.priority() == industrial::Priority::high, "priority high");
  require(task.summary() == "task-1@ws-01", "summary contract");

  try {
    const industrial::Task invalid{
        "", "ws-01", industrial::Priority::high};
    (void)invalid;
    require(false, "empty id rejected");
  } catch (const std::invalid_argument&) {
    require(true, "empty id rejected");
  }

  try {
    const industrial::Task invalid{
        "task-1", "", industrial::Priority::high};
    (void)invalid;
    require(false, "empty workstation rejected");
  } catch (const std::invalid_argument&) {
    require(true, "empty workstation rejected");
  }

  std::cout << "failures=" << failures << '\n';
  return failures == 0 ? 0 : 1;
}
