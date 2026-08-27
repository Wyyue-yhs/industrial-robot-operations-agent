#pragma once

#include <string>
#include <vector>

namespace industrial {

struct SessionAudit {
  int acquired{0};
  int released{0};
  std::vector<std::string> events;
};

class ExecutionSession {
 public:
  ExecutionSession(std::string task_id, SessionAudit& audit);
  ~ExecutionSession() noexcept;

  ExecutionSession(const ExecutionSession&) = delete;
  ExecutionSession& operator=(const ExecutionSession&) = delete;
  ExecutionSession(ExecutionSession&&) = delete;
  ExecutionSession& operator=(ExecutionSession&&) = delete;

  const std::string& task_id() const noexcept;
  bool active() const noexcept;
  void close() noexcept;

 private:
  std::string task_id_;
  SessionAudit& audit_;
  bool active_{false};
};

}  // namespace industrial
