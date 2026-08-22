#include "industrial/task.hpp"

#include <iostream>
#include <optional>
#include <string>

namespace {

std::string by_value(industrial::Task task) {
  return task.summary();
}

std::string by_borrow(const industrial::Task& task) {
  return task.summary();
}

std::optional<std::string> by_pointer(const industrial::Task* task) {
  if (task == nullptr) {
    return std::nullopt;
  }
  return task->summary();
}

}  // namespace

int main() {
  const industrial::Task task{
      "task-1", "ws-01", industrial::Priority::normal};

  std::cout << by_value(task) << '\n';
  std::cout << by_borrow(task) << '\n';
  std::cout << by_pointer(&task).value_or("missing") << '\n';
  std::cout << by_pointer(nullptr).value_or("missing") << '\n';
  return 0;
}
