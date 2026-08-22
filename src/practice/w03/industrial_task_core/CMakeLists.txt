cmake_minimum_required(VERSION 3.22)
project(industrial_task_core LANGUAGES CXX)

include(CTest)

set(INDUSTRIAL_WARNINGS -Wall -Wextra -Wpedantic -Werror)

add_library(industrial_task_core src/task.cpp)
target_include_directories(industrial_task_core PUBLIC include)
target_compile_features(industrial_task_core PUBLIC cxx_std_17)
target_compile_options(industrial_task_core PRIVATE ${INDUSTRIAL_WARNINGS})

add_executable(task_demo app/main.cpp)
target_link_libraries(task_demo PRIVATE industrial_task_core)
target_compile_options(task_demo PRIVATE ${INDUSTRIAL_WARNINGS})

add_executable(task_tests tests/task_tests.cpp)
target_link_libraries(task_tests PRIVATE industrial_task_core)
target_compile_options(task_tests PRIVATE ${INDUSTRIAL_WARNINGS})

add_test(NAME core.task_demo COMMAND task_demo)
set_tests_properties(
  core.task_demo
  PROPERTIES PASS_REGULAR_EXPRESSION "task-1@ws-01"
)
add_test(NAME core.task_contract COMMAND task_tests)
