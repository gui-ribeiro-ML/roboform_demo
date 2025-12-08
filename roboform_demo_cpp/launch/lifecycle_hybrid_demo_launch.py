"""Hybrid approach: IPC within groups, isolation between groups.

This demonstrates the recommended pattern:
- Group 1 (container_critical): Critical nodes isolated individually
- Group 2 (container_sensors): Related sensor nodes with IPC
- Inter-group communication uses standard DDS (no IPC)
"""

import os
from launch import LaunchDescription
from launch.actions import SetEnvironmentVariable
from launch_ros.actions import ComposableNodeContainer, Node
from launch_ros.descriptions import ComposableNode
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    """Hybrid: IPC within groups, crash isolation between groups."""
    
    # ISOLATED: Critical controller node (crashes at 10s)
    # Respawn enabled: will automatically restart after crash
    container_critical = ComposableNodeContainer(
        name='container_critical',
        namespace='',
        package='rclcpp_components',
        executable='component_container',
        composable_node_descriptions=[
            ComposableNode(
                package='roboform_demo_cpp',
                plugin='LifecycleTalkerComposable',
                name='lc_talker_critical',
                parameters=[{'crash_countdown': 5}],
                extra_arguments=[{'use_intra_process_comms': True}],
            ),
        ],
        output='screen',
        respawn=True,
        respawn_delay=1.0,
    )
    
    # GROUPED: Multiple related nodes with IPC enabled (long-running)
    # If one crashes, they all go down, but they're isolated from container_critical
    # INCLUDES A LISTENER to monitor IPC performance
    container_sensors = ComposableNodeContainer(
        name='container_sensors',
        namespace='',
        package='rclcpp_components',
        executable='component_container',
        composable_node_descriptions=[
            ComposableNode(
                package='roboform_demo_cpp',
                plugin='LifecycleTalkerComposable',
                name='lc_talker_sensor1',
                parameters=[{'crash_countdown': 20}],
                extra_arguments=[{'use_intra_process_comms': True}],
            ),
            ComposableNode(
                package='roboform_demo_cpp',
                plugin='LifecycleTalkerComposable',
                name='lc_talker_sensor2',
                parameters=[{'crash_countdown': 30}],
                extra_arguments=[{'use_intra_process_comms': True}],
            ),
            ComposableNode(
                package='roboform_demo_cpp',
                plugin='LifecycleListenerComposable',
                name='lc_listener_ipc',
                extra_arguments=[{'use_intra_process_comms': True}],
            ),
            # Sensor1, Sensor2, and Listener share IPC in this container
        ],
        output='screen',
        respawn=True,
        respawn_delay=2.0,
    )
    
    # SEPARATE LISTENER: Uses standard DDS (no IPC) from different container
    # Respawn enabled: will automatically restart after crash
    container_listener_isolated = ComposableNodeContainer(
        name='container_listener_isolated',
        namespace='',
        package='rclcpp_components',
        executable='component_container',
        composable_node_descriptions=[
            ComposableNode(
                package='roboform_demo_cpp',
                plugin='LifecycleListenerComposable',
                name='lc_listener_dds',
                extra_arguments=[{'use_intra_process_comms': True}],  # IPC enabled but won't work across containers
            ),
        ],
        output='screen',
        respawn=True,
        respawn_delay=2.0,
    )

    # Container Monitor: Automatically reloads composable nodes when containers respawn
    pkg_dir = get_package_share_directory('roboform_demo_cpp')
    container_monitor = Node(
        package='roboform_demo_cpp',
        executable='container_monitor.py',
        name='container_monitor',
        output='screen',
    )

    return LaunchDescription([
        # Force localhost-only communication to avoid multicast issues
        SetEnvironmentVariable('ROS_LOCALHOST_ONLY', '1'),
        container_critical,
        container_sensors,
        container_listener_isolated,
        container_monitor,
    ])
