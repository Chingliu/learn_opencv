cmake_minimum_required(VERSION 3.16)
project(phase1_image_basics LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 11)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

find_package(OpenCV 4 REQUIRED COMPONENTS core imgcodecs imgproc)

add_executable(phase1_image_basics 01_image_basics.cpp)
add_executable(phase1_mat_memory 02_mat_memory.cpp)
add_executable(phase1_io_pipeline 03_io_pipeline.cpp)

foreach(target phase1_image_basics phase1_mat_memory phase1_io_pipeline)
    target_include_directories(${target} PRIVATE ${OpenCV_INCLUDE_DIRS})
    target_link_libraries(${target} PRIVATE ${OpenCV_LIBS})
endforeach()
