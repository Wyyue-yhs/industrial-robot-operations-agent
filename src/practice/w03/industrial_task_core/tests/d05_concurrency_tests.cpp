// AI-assisted skeleton: W03-D05 learner implementation required.
#include "industrial/task_queue.hpp"

#include <exception>
#include <iostream>
#include <mutex>
#include <stdexcept>
#include <string>
#include <thread>
#include <unordered_set>
#include <vector>

using industrial::TaskQueue;
using industrial::Priority;
using industrial::Task;

namespace {

void require(bool condition, const std::string& message) {
  if (!condition) {
    throw std::runtime_error{message};
  }
}

void test_concurrent_producers() {
  constexpr int producer_count{4};
  constexpr int tasks_per_producer{100};
  constexpr std::size_t expected_total{400U};

  TaskQueue queue;
  std::vector<std::thread> workers;
  workers.reserve(static_cast<std::size_t>(producer_count));

  std::vector<std::exception_ptr> failures(
      static_cast<std::size_t>(producer_count));

  try {
    for (int producer{0}; producer < producer_count; ++producer) {
      workers.emplace_back([&queue, &failures, producer,
                            tasks_per_producer] {
        try {
          for (int index{0}; index < tasks_per_producer; ++index) {
            const int number{producer * tasks_per_producer + index};
            queue.enqueue(Task{"task-" + std::to_string(number), "ws-01",
                                Priority::normal});
          }
        } catch (...) {
          failures[static_cast<std::size_t>(producer)] =
              std::current_exception();
        }
      });
    }
  } catch (...) {
    for (std::thread& worker : workers) {
      if (worker.joinable()) {
        worker.join();
      }
    }
    throw;
  }

  for (std::thread& worker : workers) {
    worker.join();
  }

  for (const std::exception_ptr& failure : failures) {
    if (failure) {
      std::rethrow_exception(failure);
    }
  }

  const std::size_t actual_size{queue.size()};
  require(actual_size == expected_total,
          "four producers must enqueue exactly 400 tasks; actual=" +
              std::to_string(actual_size));

  std::cout << "[PASS] producers_4x100 size=" << actual_size << '\n';
}

void test_concurrent_consumers() {
  constexpr int task_count{500};
  constexpr int consumer_count{4};
  constexpr std::size_t expected_total{500U};

  TaskQueue queue;
  for (int index{0}; index < task_count; ++index) {
    queue.enqueue(Task{"task-" + std::to_string(index), "ws-01",
                        Priority::normal});
  }

  std::vector<std::string> consumed;
  consumed.reserve(expected_total);
  std::mutex result_mutex;

  std::vector<std::thread> workers;
  workers.reserve(static_cast<std::size_t>(consumer_count));

  std::vector<std::exception_ptr> failures(
      static_cast<std::size_t>(consumer_count));

  try {
    for (int consumer{0}; consumer < consumer_count; ++consumer) {
      workers.emplace_back(
          [&queue, &consumed, &result_mutex, &failures, consumer] {
            try {
              std::vector<std::string> local;
              while (const auto task = queue.pop_next()) {
                local.push_back(task->id());
              }

              const std::lock_guard<std::mutex> result_lock{result_mutex};
              consumed.insert(consumed.end(), local.begin(), local.end());
            } catch (...) {
              failures[static_cast<std::size_t>(consumer)] =
                  std::current_exception();
            }
          });
    }
  } catch (...) {
    for (std::thread& worker : workers) {
      if (worker.joinable()) {
        worker.join();
      }
    }
    throw;
  }

  for (std::thread& worker : workers) {
    worker.join();
  }

  for (const std::exception_ptr& failure : failures) {
    if (failure) {
      std::rethrow_exception(failure);
    }
  }

  const std::size_t total_count{consumed.size()};
  const std::unordered_set<std::string> unique_ids{consumed.begin(),
                                                    consumed.end()};
  const std::size_t unique_count{unique_ids.size()};
  const std::size_t final_size{queue.size()};

  require(total_count == expected_total,
          "consumers must pop exactly 500 tasks; actual=" +
              std::to_string(total_count));
  require(unique_count == expected_total,
          "consumers must observe 500 unique task ids; actual=" +
              std::to_string(unique_count));
  require(final_size == 0U,
          "queue must be empty after all consumers join; actual=" +
              std::to_string(final_size));

  std::cout << "[PASS] consumers_4x500 total=" << total_count
            << " unique=" << unique_count << " final_size=" << final_size
            << '\n';
}

}  // namespace

int main(int argc, char* argv[]) {
  if (argc != 2) {
    std::cerr << "usage: d05_concurrency_tests <producers|consumers>\n";
    return 2;
  }

  const std::string scenario{argv[1]};
  try {
    if (scenario == "producers") {
      test_concurrent_producers();
    } else if (scenario == "consumers") {
      test_concurrent_consumers();
    } else {
      std::cerr << "unknown D05 scenario: " << scenario << '\n';
      return 2;
    }
  } catch (const std::exception& error) {
    std::cerr << "D05 scenario failed: " << error.what() << '\n';
    return 1;
  }

  std::cout << "D05 scenario passed: " << scenario << '\n';
  return 0;
}
