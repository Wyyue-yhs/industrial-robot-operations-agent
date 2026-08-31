#include "industrial/task_queue.hpp"

#include <new>
#include <stdexcept>
#include <type_traits>
#include <utility>

namespace industrial {

bool LowerRank::operator()(const QueuedTask& left,
                           const QueuedTask& right) const noexcept {
  const int left_priority = static_cast<int>(left.task.priority());
  const int right_priority = static_cast<int>(right.task.priority());

  if (left_priority != right_priority) {
    return left_priority < right_priority;
  }

  return left.sequence > right.sequence;
}

void TaskQueue::enqueue(Task task) {

  const std::lock_guard<std::mutex> lock{mutex_};

  if (task.id().empty()) {
    throw std::invalid_argument("task id must not be empty");
  }

  const auto [id_it, inserted] = queued_ids_.insert(task.id());
  if (!inserted) {
    throw std::invalid_argument("duplicate queued task id");
  }

  try {
    if (inject_failure_) {
      throw std::bad_alloc{};
    }
    queue_.push(QueuedTask{std::move(task), next_sequence_});
    ++next_sequence_;
  } catch (...) {
    queued_ids_.erase(id_it);
    throw;
  }
}

std::optional<Task> TaskQueue::pop_next() {

  const std::lock_guard<std::mutex> lock{mutex_};
  if (queue_.empty()) {
    return std::nullopt;
  }

  Task next = queue_.top().task;
  const auto id_it = queued_ids_.find(next.id());
  if (id_it == queued_ids_.end()) {
    throw std::logic_error("queue and id index mismatch");
  }

  static_assert(std::is_nothrow_move_constructible_v<Task>);
  static_assert(std::is_nothrow_move_assignable_v<Task>);
  queue_.pop();
  queued_ids_.erase(id_it);
  return next;
}

}  // namespace industrial
