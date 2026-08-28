#include "industrial/task_queue.hpp"

#include <cstdint>
#include <iostream>
#include <new>
#include <stdexcept>
#include <string>

namespace industrial {

class TaskQueueTestAccess {
 public:
  static void set_inject_failure(TaskQueue& queue, bool on) {
    queue.inject_failure_ = on;
  }

  static bool queued(const TaskQueue& queue, const std::string& id) {
    return queue.queued_ids_.count(id) != 0U;
  }

  static std::uint64_t next_sequence(const TaskQueue& queue) {
    return queue.next_sequence_;
  }
};

}  // namespace industrial

namespace {

void require(bool condition, const std::string& message) {
  if (!condition) {
    throw std::runtime_error{message};
  }
}

industrial::Task make_task(std::string id, industrial::Priority priority) {
  return {std::move(id), "ws-01", priority};
}

void test_priority() {
  industrial::TaskQueue queue;
  queue.enqueue(make_task("normal", industrial::Priority::normal));
  queue.enqueue(make_task("high", industrial::Priority::high));
  require(queue.pop_next()->id() == "high", "high priority must pop first");
  require(queue.pop_next()->id() == "normal", "normal priority must pop last");
}

void test_fifo() {
  industrial::TaskQueue queue;
  queue.enqueue(make_task("high-1", industrial::Priority::high));
  queue.enqueue(make_task("high-2", industrial::Priority::high));
  require(queue.pop_next()->id() == "high-1", "first equal-rank task must pop first");
  require(queue.pop_next()->id() == "high-2", "second equal-rank task must pop second");
}

void test_empty() {
  industrial::TaskQueue queue;
  require(!queue.pop_next().has_value(), "empty queue must return nullopt");
}

void test_duplicate() {
  industrial::TaskQueue queue;
  queue.enqueue(make_task("task-1", industrial::Priority::normal));
  const std::size_t before = queue.size();
  bool rejected = false;
  try {
    queue.enqueue(make_task("task-1", industrial::Priority::high));
  } catch (const std::invalid_argument&) {
    rejected = true;
  }
  require(rejected, "duplicate id must throw invalid_argument");
  require(queue.size() == before, "duplicate rejection must not change size");
  require(queue.pop_next()->id() == "task-1", "original task must remain queued");
}

void test_requeue() {
  industrial::TaskQueue queue;
  queue.enqueue(make_task("task-1", industrial::Priority::normal));
  require(queue.pop_next()->id() == "task-1", "first task must pop");
  queue.enqueue(make_task("task-1", industrial::Priority::high));
  require(queue.pop_next()->id() == "task-1", "popped id must be reusable");
}

void test_size_invariant() {
  industrial::TaskQueue queue;
  require(queue.size() == 0U, "new queue size must be zero");
  queue.enqueue(make_task("a", industrial::Priority::low));
  require(queue.size() == 1U, "size after first enqueue must be one");
  queue.enqueue(make_task("b", industrial::Priority::high));
  require(queue.size() == 2U, "size after second enqueue must be two");
  queue.pop_next();
  require(queue.size() == 1U, "size after first pop must be one");
  queue.pop_next();
  require(queue.size() == 0U, "size after second pop must be zero");
  require(!queue.pop_next().has_value(), "extra pop must return nullopt");
  require(queue.size() == 0U, "empty pop must not change size");
}

void test_failure_rollback() {
  industrial::TaskQueue queue;
  queue.enqueue(make_task("task-1", industrial::Priority::normal));
  const std::size_t size_before = queue.size();
  const std::uint64_t sequence_before =
      industrial::TaskQueueTestAccess::next_sequence(queue);

  industrial::TaskQueueTestAccess::set_inject_failure(queue, true);
  bool threw_bad_alloc = false;
  try {
    queue.enqueue(make_task("task-2", industrial::Priority::high));
  } catch (const std::bad_alloc&) {
    threw_bad_alloc = true;
  }
  industrial::TaskQueueTestAccess::set_inject_failure(queue, false);

  require(threw_bad_alloc, "injected failure must throw bad_alloc");
  require(queue.size() == size_before, "failed enqueue must preserve size");
  require(!industrial::TaskQueueTestAccess::queued(queue, "task-2"),
          "failed enqueue must roll back id index");
  require(industrial::TaskQueueTestAccess::next_sequence(queue) ==
              sequence_before,
          "failed enqueue must not consume sequence");

  queue.enqueue(make_task("task-2", industrial::Priority::high));
  require(queue.pop_next()->id() == "task-2", "queue must remain usable after rollback");
}

}  // namespace

int main(int argc, char* argv[]) {
  if (argc != 2) {
    std::cerr << "usage: d04_queue_tests <scenario>\n";
    return 2;
  }

  const std::string scenario{argv[1]};
  try {
    if (scenario == "priority") {
      test_priority();
    } else if (scenario == "fifo") {
      test_fifo();
    } else if (scenario == "empty") {
      test_empty();
    } else if (scenario == "duplicate") {
      test_duplicate();
    } else if (scenario == "requeue") {
      test_requeue();
    } else if (scenario == "size_invariant") {
      test_size_invariant();
    } else if (scenario == "failure_rollback") {
      test_failure_rollback();
    } else {
      std::cerr << "unknown queue scenario: " << scenario << '\n';
      return 2;
    }
  } catch (const std::exception& error) {
    std::cerr << "queue scenario failed: " << error.what() << '\n';
    return 1;
  }

  std::cout << "queue scenario passed: " << scenario << '\n';
  return 0;
}
