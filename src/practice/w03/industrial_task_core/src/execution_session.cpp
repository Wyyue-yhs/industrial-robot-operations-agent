#include "industrial/execution_session.hpp"

#include <stdexcept>
#include <utility>

namespace industrial {

ExecutionSession::ExecutionSession(std::string task_id, SessionAudit& audit)
    : task_id_(std::move(task_id)), audit_(audit) {
  if (task_id_.empty()) {
    throw std::invalid_argument("session task id must not be empty");
  }

  audit_.events.push_back("acquire:" + task_id_);
  ++audit_.acquired;
  active_ = true;
}

ExecutionSession::~ExecutionSession() noexcept { close(); }

const std::string& ExecutionSession::task_id() const noexcept {
  return task_id_;
}

bool ExecutionSession::active() const noexcept { return active_; }

void ExecutionSession::close() noexcept {
  if (!active_) {
    return;
  }

  active_ = false;
  ++audit_.released;
  try {
    audit_.events.push_back("release:" + task_id_);
  } catch (...) {
    // Diagnostic logging must not escape the no-throw cleanup path.
  }
}

}  // namespace industrial
