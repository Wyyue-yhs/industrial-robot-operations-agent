#include "industrial/task_state_machine.hpp"

#include <stdexcept>

namespace industrial {

void TaskStateMachine::transition(TaskStatus next) {
  const bool allowed =
      (status_ == TaskStatus::pending &&
       (next == TaskStatus::running || next == TaskStatus::cancelled)) ||
      (status_ == TaskStatus::running &&
       (next == TaskStatus::succeeded || next == TaskStatus::failed ||
        next == TaskStatus::cancelled));

  if (!allowed) {
    throw std::logic_error("illegal task status transition");
  }

  status_ = next;
}

}  // namespace industrial
