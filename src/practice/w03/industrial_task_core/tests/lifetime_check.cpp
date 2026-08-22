#include "industrial/task.hpp"

#include <cassert>

int main() {
  const industrial::Task original{
      "task-1", "ws-01", industrial::Priority::normal};
  const industrial::Task copied = original;

  assert(copied.summary() == original.summary());
  assert(&copied != &original);
  return 0;
}
