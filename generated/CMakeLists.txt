cmake_minimum_required(VERSION 3.15)
add_library(structural_machine STATIC structural_machine.c)
target_link_libraries(structural_machine PUBLIC ESCXML::Runtime)
target_include_directories(structural_machine PUBLIC ${CMAKE_CURRENT_LIST_DIR})
