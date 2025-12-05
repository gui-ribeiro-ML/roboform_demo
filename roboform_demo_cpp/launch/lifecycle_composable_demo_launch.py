"""Launch file to demonstrate composable lifecycle node crash isolation."""

from launch import LaunchDescription
from launch_ros.actions import ComposableNodeContainer
from launch_ros.descriptions import ComposableNode


def generate_launch_description():
    """Generate launch description with two composable lifecycle nodes.
    
    This demonstrates crash isolation between composable nodes:
    - lc_talker_short: crashes after 10 seconds
    - lc_talker_long: continues running for 100 seconds
    
    The goal is to verify that when one composable node crashes,
    the other continues to operate normally.
    """
    container = ComposableNodeContainer(
        name='lifecycle_container',
        namespace='',
        package='rclcpp_components',
        executable='component_container',
        composable_node_descriptions=[
            ComposableNode(
                package='roboform_demo_cpp',
                plugin='LifecycleTalkerComposable',
                name='lc_talker_short',
                parameters=[{'crash_countdown': 10}],
                extra_arguments=[{'use_intra_process_comms': False}],
            ),
            ComposableNode(
                package='roboform_demo_cpp',
                plugin='LifecycleTalkerComposable',
                name='lc_talker_long',
                parameters=[{'crash_countdown': 100}],
                extra_arguments=[{'use_intra_process_comms': False}],
            ),
        ],
        output='screen',
    )

    return LaunchDescription([container])
