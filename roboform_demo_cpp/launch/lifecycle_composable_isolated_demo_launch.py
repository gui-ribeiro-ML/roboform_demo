"""Launch file to demonstrate composable lifecycle node crash isolation.

This launch file creates TWO SEPARATE CONTAINERS (processes) to achieve
true crash isolation. Each container runs in its own process, so when
one crashes, the other continues running independently.
"""

from launch import LaunchDescription
from launch_ros.actions import ComposableNodeContainer
from launch_ros.descriptions import ComposableNode


def generate_launch_description():
    """Generate launch description with two composable lifecycle nodes in separate containers.
    
    CRASH ISOLATION STRATEGY:
    - Each node runs in its own container (separate process)
    - lc_talker_short: crashes after 10 seconds
    - lc_talker_long: continues running for 100 seconds
    
    When lc_talker_short crashes, only container_short dies.
    The container_long process continues running unaffected.
    """
    
    # First container with short countdown node
    container_short = ComposableNodeContainer(
        name='container_short',
        namespace='',
        package='rclcpp_components',
        executable='component_container',
        composable_node_descriptions=[
            ComposableNode( 
                package='roboform_demo_cpp',
                plugin='LifecycleTalkerComposable',
                name='lc_talker_short',
                parameters=[{'crash_countdown': 10}],
            ),
        ],
        output='screen',
    )
    
    # Second container with long countdown node
    container_long = ComposableNodeContainer(
        name='container_long',
        namespace='',
        package='rclcpp_components',
        executable='component_container',
        composable_node_descriptions=[
            ComposableNode(
                package='roboform_demo_cpp',
                plugin='LifecycleTalkerComposable',
                name='lc_talker_long',
                parameters=[{'crash_countdown': 100}],
            ),
        ],
        output='screen',
    )

    return LaunchDescription([
        container_short,
        container_long,
    ])
