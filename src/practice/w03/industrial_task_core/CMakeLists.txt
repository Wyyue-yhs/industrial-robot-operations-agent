cmake_minimum_required(VERSION 3.22)
project(industrial_task_core LANGUAGES CXX)

include(CTest)

set(INDUSTRIAL_WARNINGS -Wall -Wextra -Wpedantic -Werror)

add_library(
  industrial_task_core
  src/execution_session.cpp
  src/task.cpp
)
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

add_executable(lifetime_demo app/lifetime_demo.cpp)
target_link_libraries(lifetime_demo PRIVATE industrial_task_core)
target_compile_options(lifetime_demo PRIVATE ${INDUSTRIAL_WARNINGS})

add_executable(lifetime_check tests/lifetime_check.cpp)
target_link_libraries(lifetime_check PRIVATE industrial_task_core)
target_compile_options(lifetime_check PRIVATE ${INDUSTRIAL_WARNINGS})

add_test(NAME core.task_lifetime_demo COMMAND lifetime_demo)
set_tests_properties(
  core.task_lifetime_demo
  PROPERTIES PASS_REGULAR_EXPRESSION
             "task-1@ws-01.*task-1@ws-01.*task-1@ws-01.*missing"
)
add_test(NAME core.task_copy_independence COMMAND lifetime_check)
add_test(
  NAME core.task_const_rejection
  COMMAND ${CMAKE_COMMAND}
          -DCXX_COMPILER=${CMAKE_CXX_COMPILER}
          -DSOURCE_FILE=${CMAKE_CURRENT_SOURCE_DIR}/docs/const_bad.cpp
          -DINCLUDE_DIR=${CMAKE_CURRENT_SOURCE_DIR}/include
          -P ${CMAKE_CURRENT_SOURCE_DIR}/cmake/expect_const_compile_failure.cmake
)

add_executable(raii_demo app/raii_demo.cpp)
target_link_libraries(raii_demo PRIVATE industrial_task_core)
target_compile_options(raii_demo PRIVATE ${INDUSTRIAL_WARNINGS})

add_executable(session_tests tests/session_tests.cpp)
target_link_libraries(session_tests PRIVATE industrial_task_core)
target_compile_options(session_tests PRIVATE ${INDUSTRIAL_WARNINGS})

add_test(NAME core.session_normal COMMAND session_tests normal)
add_test(NAME core.session_exception COMMAND session_tests exception)
add_test(NAME core.session_explicit_close COMMAND session_tests explicit_close)
add_test(
  NAME core.session_construction_failure
  COMMAND session_tests construction_failure
)
add_test(NAME core.session_cancel COMMAND session_tests cancel)
