cmake_minimum_required(VERSION 3.15)
project(escxml_embedded_runtime VERSION 1.47.0 LANGUAGES C CXX)
add_library(escxml_runtime src/AssertHandler.c src/StateMachine.c src/StateMachineEventQueue.c)
add_library(ESCXML::Runtime ALIAS escxml_runtime)
target_include_directories(escxml_runtime PUBLIC
  ${CMAKE_CURRENT_SOURCE_DIR}/include
  ${CMAKE_CURRENT_SOURCE_DIR}/generated
  ${CMAKE_CURRENT_SOURCE_DIR}/generated_cpp  
)
set_target_properties(escxml_runtime PROPERTIES C_STANDARD 90 C_STANDARD_REQUIRED YES C_EXTENSIONS NO)
if(MSVC)
 target_compile_options(escxml_runtime PRIVATE /W4)
elseif(CMAKE_C_COMPILER_ID MATCHES "GNU|Clang")
 target_compile_options(escxml_runtime PRIVATE -Wall -Wextra -Wpedantic)
elseif(CMAKE_C_COMPILER_ID STREQUAL "GHS")
 message(STATUS "Green Hills compiler detected; use project-specific MULTI options")
endif()

option(ESCX_BUILD_GENERATED "Build generated ESCXML machines" ON)
if(ESCX_BUILD_GENERATED AND EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/generated/CMakeLists.txt")
  add_subdirectory(generated)
endif()

option(ESCX_BUILD_TESTS "Build GoogleTest unit tests" ON)
if(ESCX_BUILD_TESTS)
  enable_testing()
  add_subdirectory(unittest)
endif()
