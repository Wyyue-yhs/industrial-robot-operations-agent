#include "industrial/task_queue.hpp"

#include <cassert>
#include <iostream>

int main() {
  industrial::TaskQueue queue;
  queue.enqueue({"normal", "ws-01", industrial::Priority::normal});
  queue.enqueue({"high-1", "ws-01", industrial::Priority::high});
  queue.enqueue({"high-2", "ws-01", industrial::Priority::high});

  assert(queue.pop_next()->id() == "high-1");
  assert(queue.pop_next()->id() == "high-2");
  assert(queue.pop_next()->id() == "normal");
  assert(!queue.pop_next().has_value());

  std::cout << "queue_check: 4/4 assertions passed\n";
  return 0;
}
