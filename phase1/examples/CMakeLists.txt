cmake_minimum_required(VERSION 3.16)
project(phase1_image_basics LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 11)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

find_package(OpenCV 4 REQUIRED COMPONENTS core imgcodecs imgproc)

add_executable(phase1_image_basics 01_image_basics.cpp)
target_include_directories(phase1_image_basics PRIVATE ${OpenCV_INCLUDE_DIRS})
target_link_libraries(phase1_image_basics PRIVATE ${OpenCV_LIBS})
