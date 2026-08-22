#include "industrial/task.hpp"

#include <iostream>

int main() {
  const industrial::Task task{
      "task-1", "ws-01", industrial::Priority::high};
  std::cout << task.summary() << '\n';
  return 0;
}
