#include "industrial/execution_session.hpp"

#include <iostream>
#include <stdexcept>
#include <string>

namespace {

void run_session(const std::string& mode, industrial::SessionAudit& audit) {
  industrial::ExecutionSession session{"task-1", audit};
  if (mode == "error") {
    throw std::runtime_error("simulated session failure");
  }
  if (mode == "cancel") {
    return;
  }
}

}  // namespace

int main(int argc, char** argv) {
  const std::string mode = argc > 1 ? argv[1] : "normal";
  if (mode != "normal" && mode != "error" && mode != "cancel") {
    std::cerr << "usage: raii_demo [normal|error|cancel]\n";
    return 2;
  }

  industrial::SessionAudit audit;
  try {
    run_session(mode, audit);
  } catch (const std::runtime_error&) {
    if (mode != "error") {
      return 3;
    }
  }

  std::cout << "mode=" << mode << " acquired=" << audit.acquired
            << " released=" << audit.released << '\n';
  return audit.acquired == 1 && audit.released == 1 ? 0 : 1;
}
