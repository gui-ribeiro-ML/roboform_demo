"""Hybrid approach: IPC within groups, isolation between groups.

This demonstrates the recommended pattern:
- Group 1 (container_critical): Critical nodes isolated individually
- Group 2 (container_sensors): Related sensor nodes with IPC
- Inter-group communication uses standard DDS (no IPC)
"""

from launch import LaunchDescription
from launch_ros.actions import ComposableNodeContainer
from launch_ros.descriptions import ComposableNode


def generate_launch_description():
    """Hybrid: IPC within groups, crash isolation between groups."""
    
    # ISOLATED: Critical controller node (crashes at 10s)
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
                parameters=[{'crash_countdown': 15}],
                extra_arguments=[{'use_intra_process_comms': True}],
            ),
        ],
        output='screen',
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
                parameters=[{'crash_countdown': 50}],
                extra_arguments=[{'use_intra_process_comms': True}],
            ),
            ComposableNode(
                package='roboform_demo_cpp',
                plugin='LifecycleTalkerComposable',
                name='lc_talker_sensor2',
                parameters=[{'crash_countdown': 100}],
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
    )
    
    # SEPARATE LISTENER: Uses standard DDS (no IPC) from different container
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
    )

    return LaunchDescription([
        container_critical,
        container_sensors,
        container_listener_isolated,
    ])
