cmake_minimum_required(VERSION 3.16)
project(mecanum_drive2 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(gz-msgs10 REQUIRED)
find_package(gz-transport13 REQUIRED)
find_package(gz-sim8 REQUIRED)

add_library(MecanumDrive2 SHARED MecanumDrive2.cc)

target_link_libraries(MecanumDrive2
  gz-sim8::gz-sim8
)

install(TARGETS MecanumDrive2
  LIBRARY DESTINATION lib
)
