#pragma once

namespace industrial {

enum class TaskStatus { pending, running, succeeded, failed, cancelled };

class TaskStateMachine {
 public:
  TaskStatus status() const noexcept { return status_; }
  void transition(TaskStatus next);

 private:
  TaskStatus status_{TaskStatus::pending};
};

}  // namespace industrial
