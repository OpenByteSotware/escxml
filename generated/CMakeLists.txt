cmake_minimum_required(VERSION 3.15)

# Auto-generated ESCXML machine aggregation project.
# Each immediate child directory containing CMakeLists.txt is added to the build.
file(GLOB ESCXML_GENERATED_CHILDREN
    RELATIVE "${CMAKE_CURRENT_LIST_DIR}"
    LIST_DIRECTORIES true
    "${CMAKE_CURRENT_LIST_DIR}/*")
list(SORT ESCXML_GENERATED_CHILDREN)

foreach(ESCXML_GENERATED_CHILD IN LISTS ESCXML_GENERATED_CHILDREN)
    if(IS_DIRECTORY "${CMAKE_CURRENT_LIST_DIR}/${ESCXML_GENERATED_CHILD}" AND
       EXISTS "${CMAKE_CURRENT_LIST_DIR}/${ESCXML_GENERATED_CHILD}/CMakeLists.txt")
        message(STATUS "Adding generated ESCXML machine: ${ESCXML_GENERATED_CHILD}")
        add_subdirectory("${ESCXML_GENERATED_CHILD}")
    endif()
endforeach()
