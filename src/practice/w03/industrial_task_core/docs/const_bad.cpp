#include "industrial/task.hpp"

int main() {
  const industrial::Task task{
      "task-1", "ws-01", industrial::Priority::normal};
  industrial::Task& mutable_alias = task;
  (void)mutable_alias;
  return 0;
}
