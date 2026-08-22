#pragma once

#include <string>

namespace industrial {

enum class Priority { low = 0, normal = 1, high = 2 };

class Task {
 public:
  Task(std::string id, std::string workstation, Priority priority);

  const std::string& id() const noexcept;
  const std::string& workstation() const noexcept;
  Priority priority() const noexcept;
  std::string summary() const;

 private:
  std::string id_;
  std::string workstation_;
  Priority priority_;
};

}  // namespace industrial
