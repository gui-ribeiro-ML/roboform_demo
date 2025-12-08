"""Hybrid launch with automatic lifecycle management.

This version includes a lifecycle manager that automatically configures
and activates all lifecycle nodes on startup and after container respawns.
"""

from launch import LaunchDescription
from launch_ros.actions import ComposableNodeContainer, Node
from launch_ros.descriptions import ComposableNode


def generate_launch_description():
    """Hybrid: IPC within groups, crash isolation, auto-lifecycle management."""
    
    # ISOLATED: Critical controller node (crashes at 15s)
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
                parameters=[{'crash_countdown': 15}],
                extra_arguments=[{'use_intra_process_comms': True}],
            ),
        ],
        output='screen',
        respawn=True,
        respawn_delay=2.0,
    )
    
    # GROUPED: Multiple related nodes with IPC enabled (long-running)
    # Respawn enabled: will automatically restart after crash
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
                extra_arguments=[{'use_intra_process_comms': True}],
            ),
        ],
        output='screen',
        respawn=True,
        respawn_delay=2.0,
    )
    
    # Lifecycle Manager: Automatically configures and activates all lifecycle nodes
    # This will manage nodes on startup and after respawn
    lifecycle_manager = Node(
        package='lifecycle_manager',
        executable='lifecycle_manager',
        name='lifecycle_manager',
        output='screen',
        parameters=[{
            'autostart': True,
            'node_names': [
                'lc_talker_critical',
                'lc_talker_sensor1', 
                'lc_talker_sensor2',
                'lc_listener_ipc',
                'lc_listener_dds'
            ],
        }]
    )

    return LaunchDescription([
        container_critical,
        container_sensors,
        container_listener_isolated,
        lifecycle_manager,
    ])
