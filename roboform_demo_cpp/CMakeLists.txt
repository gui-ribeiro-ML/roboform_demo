cmake_minimum_required(VERSION 3.8)
project(roboform_demo_cpp)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# find dependencies
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(rclcpp_lifecycle REQUIRED)
find_package(rclcpp_components REQUIRED)
find_package(rclcpp_action REQUIRED)
find_package(std_msgs REQUIRED)
find_package(action_msgs REQUIRED)

### demos
add_executable(lifecycle_talker
  src/lifecycle_talker.cpp)
ament_target_dependencies(lifecycle_talker
  "lifecycle_msgs"
  "rclcpp_lifecycle"
  "std_msgs"
)
add_executable(lifecycle_listener
  src/lifecycle_listener.cpp)
ament_target_dependencies(lifecycle_listener
  "lifecycle_msgs"
  "rclcpp_lifecycle"
  "std_msgs"
)

### composable nodes
add_library(lifecycle_talker_composable SHARED
  src/lifecycle_talker_composable.cpp)
ament_target_dependencies(lifecycle_talker_composable
  "lifecycle_msgs"
  "rclcpp_lifecycle"
  "rclcpp_components"
  "std_msgs"
)
# Register the component with the component manager
rclcpp_components_register_nodes(lifecycle_talker_composable "LifecycleTalkerComposable")

add_library(lifecycle_listener_composable SHARED
  src/lifecycle_listener_composable.cpp)
ament_target_dependencies(lifecycle_listener_composable
  "lifecycle_msgs"
  "rclcpp_lifecycle"
  "rclcpp_components"
  "std_msgs"
)
rclcpp_components_register_nodes(lifecycle_listener_composable "LifecycleListenerComposable")

### install
install(TARGETS
  lifecycle_talker
  lifecycle_listener
  lifecycle_talker_composable
  lifecycle_listener_composable
  ARCHIVE DESTINATION lib
  LIBRARY DESTINATION lib
  RUNTIME DESTINATION lib/${PROJECT_NAME})

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  # the following line skips the linter which checks for copyrights
  # comment the line when a copyright and license is added to all source files
  set(ament_cmake_copyright_FOUND TRUE)
  # the following line skips cpplint (only works in a git repo)
  # comment the line when this package is in a git repo and when
  # a copyright and license is added to all source files
  set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
endif()

install(DIRECTORY
  launch
  DESTINATION share/${PROJECT_NAME}/
)

# Install Python scripts
install(PROGRAMS
  launch/container_monitor.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()
