// AI-assisted skeleton: W03-D05 learner implementation required.
#include <array>
#include <cstddef>
#include <iostream>

int main() {
#ifdef INDUSTRIAL_INJECT_ASAN_FAULT
  // TODO(learner): add exactly one controlled address fault required by D05.
  std::cerr << "TODO(learner): implement the controlled ASan fault path\n";
#else
  // TODO(learner): add the corresponding fixed path for the same experiment.
  std::cerr << "TODO(learner): implement the fixed ASan path\n";
#endif

  // This explicit nonzero result prevents the untouched skeleton from passing.
  return 2;
}
