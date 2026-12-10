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
        # A parent invoke may already have added this directory as a dependency.
        get_property(ESCXML_REGISTERED GLOBAL PROPERTY ESCXML_GENERATED_REGISTERED_DIRS)
        list(FIND ESCXML_REGISTERED "${CMAKE_CURRENT_LIST_DIR}/${ESCXML_GENERATED_CHILD}" ESCXML_ALREADY_ADDED)
        if(ESCXML_ALREADY_ADDED EQUAL -1)
            message(STATUS "Adding generated ESCXML machine: ${ESCXML_GENERATED_CHILD}")
            add_subdirectory("${ESCXML_GENERATED_CHILD}")
        endif()
    endif()
endforeach()
