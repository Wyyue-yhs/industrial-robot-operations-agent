#pragma once

#include "industrial/task.hpp"

#include <cstddef>
#include <cstdint>
#include <optional>
#include <queue>
#include <string>
#include <unordered_set>
#include <vector>
#include <mutex>       

namespace industrial {

struct QueuedTask {
  Task task;
  std::uint64_t sequence;
};

struct LowerRank {
  bool operator()(const QueuedTask& left,
                  const QueuedTask& right) const noexcept;
};

class TaskQueueTestAccess;

class TaskQueue {
 public:
  void enqueue(Task task);
  std::optional<Task> pop_next();
  std::size_t size() const noexcept { 
    const std::lock_guard<std::mutex> lock{mutex_};
    return queue_.size(); 
  }


 private:
  friend class TaskQueueTestAccess;
  mutable std::mutex mutex_;
  std::uint64_t next_sequence_{0};
  std::priority_queue<QueuedTask, std::vector<QueuedTask>, LowerRank> queue_;
  std::unordered_set<std::string> queued_ids_;
  bool inject_failure_{false};
};

}  // namespace industrial
