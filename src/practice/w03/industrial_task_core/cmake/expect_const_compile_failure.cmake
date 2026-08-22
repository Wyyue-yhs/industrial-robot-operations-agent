if(NOT DEFINED CXX_COMPILER OR NOT DEFINED SOURCE_FILE OR NOT DEFINED INCLUDE_DIR)
  message(FATAL_ERROR "compiler, source, and include directory are required")
endif()

execute_process(
  COMMAND "${CXX_COMPILER}"
          -std=c++17
          -Wall
          -Wextra
          -Wpedantic
          -Werror
          -I "${INCLUDE_DIR}"
          -c "${SOURCE_FILE}"
          -o "${CMAKE_CURRENT_BINARY_DIR}/const_bad.o"
  RESULT_VARIABLE compile_result
  OUTPUT_VARIABLE compile_stdout
  ERROR_VARIABLE compile_stderr
)

if(compile_result EQUAL 0)
  message(FATAL_ERROR "const_bad.cpp unexpectedly compiled successfully")
endif()

string(TOLOWER "${compile_stderr}" diagnostic)
if(NOT diagnostic MATCHES "const|qualifier|read-only")
  message(FATAL_ERROR
          "compilation failed, but not with a const-related diagnostic:\n${compile_stderr}")
endif()

message(STATUS "controlled const rejection observed:\n${compile_stderr}")
