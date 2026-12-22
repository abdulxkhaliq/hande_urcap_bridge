cmake_minimum_required(VERSION 3.10)
project(hande_urcap_bridge)

find_package(ament_cmake REQUIRED)

install(PROGRAMS scripts/hande_urcap_bridge.py DESTINATION lib/${PROJECT_NAME})
install(DIRECTORY launch DESTINATION share/${PROJECT_NAME})

ament_package()
