#include "industrial/task.hpp"

#include <stdexcept>
#include <utility>

namespace industrial {

Task::Task(std::string id, std::string workstation, Priority priority)
    : id_(std::move(id)),
      workstation_(std::move(workstation)),
      priority_(priority) {
  if (id_.empty()) {
    throw std::invalid_argument("task id must not be empty");
  }
  if (workstation_.empty()) {
    throw std::invalid_argument("workstation must not be empty");
  }
}

const std::string& Task::id() const noexcept { return id_; }

const std::string& Task::workstation() const noexcept {
  return workstation_;
}

Priority Task::priority() const noexcept { return priority_; }

std::string Task::summary() const { return id_ + "@" + workstation_; }

}  // namespace industrial
