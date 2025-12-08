#!/usr/bin/env python3
"""
Simplified monitor script that automatically reloads composable nodes when containers respawn.
User manually transitions lifecycle states via CLI.
"""

import rclpy
from rclpy.node import Node
import subprocess
import time


class ContainerMonitor(Node):
    def __init__(self):
        super().__init__('container_monitor')
        
        # Define container to nodes mapping
        self.containers = {
            '/container_critical': [
                {
                    'package': 'roboform_demo_cpp',
                    'plugin': 'LifecycleTalkerComposable',
                    'name': 'lc_talker_critical',
                    'params': [('crash_countdown', 10)],
                }
            ],
            '/container_sensors': [
                {
                    'package': 'roboform_demo_cpp',
                    'plugin': 'LifecycleTalkerComposable',
                    'name': 'lc_talker_sensor1',
                    'params': [('crash_countdown', 50)],
                },
                {
                    'package': 'roboform_demo_cpp',
                    'plugin': 'LifecycleTalkerComposable',
                    'name': 'lc_talker_sensor2',
                    'params': [('crash_countdown', 100)],
                },
                {
                    'package': 'roboform_demo_cpp',
                    'plugin': 'LifecycleListenerComposable',
                    'name': 'lc_listener_ipc',
                    'params': [],
                },
            ],
            '/container_listener_isolated': [
                {
                    'package': 'roboform_demo_cpp',
                    'plugin': 'LifecycleListenerComposable',
                    'name': 'lc_listener_dds',
                    'params': [],
                }
            ],
        }
        
        # Track which nodes we've loaded
        self.loaded_nodes = set()
        
        # Create timer to check containers
        self.timer = self.create_timer(1.0, self.check_containers)
        self.get_logger().info('Container monitor started - will reload nodes on container respawn')
        self.get_logger().info('Use CLI to configure/activate nodes after reload')
    
    def get_node_list(self):
        """Get list of current ROS nodes."""
        try:
            result = subprocess.run(
                ['ros2', 'node', 'list'],
                capture_output=True,
                text=True,
                timeout=2.0
            )
            return result.stdout.strip().split('\n')
        except Exception as e:
            self.get_logger().warn(f'Failed to get node list: {e}')
            return []
    
    def load_component(self, container, component_info):
        """Load a component into a container."""
        cmd = [
            'ros2', 'component', 'load',
            container,
            component_info['package'],
            component_info['plugin'],
            '-n', component_info['name'],
        ]
        
        # Add parameters
        for param_name, param_value in component_info['params']:
            cmd.extend(['-p', f'{param_name}:={param_value}'])
        
        # Add IPC
        cmd.extend(['-e', 'use_intra_process_comms:=true'])
        
        try:
            self.get_logger().info(f"Loading {component_info['name']} into {container}...")
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=5.0)
            if result.returncode == 0:
                self.get_logger().info(f"✅ Loaded {component_info['name']} (unconfigured - use CLI to activate)")
                return True
            else:
                self.get_logger().error(f"❌ Failed to load {component_info['name']}: {result.stderr}")
                return False
        except Exception as e:
            self.get_logger().error(f"Exception loading {component_info['name']}: {e}")
            return False
    
    def check_containers(self):
        """Check if containers exist and load missing components."""
        nodes = self.get_node_list()
        
        for container, components in self.containers.items():
            # Check if container exists
            if container not in nodes:
                # Container doesn't exist, mark all its nodes as not loaded
                for comp in components:
                    node_path = f"/{comp['name']}"
                    if node_path in self.loaded_nodes:
                        self.get_logger().warn(f"Container {container} missing - will reload components when it returns")
                        self.loaded_nodes.discard(node_path)
                continue
            
            # Container exists, check each component
            for comp in components:
                node_path = f"/{comp['name']}"
                
                if node_path not in nodes:
                    # Component not loaded, load it
                    if self.load_component(container, comp):
                        self.loaded_nodes.add(node_path)
                else:
                    # Component exists
                    if node_path not in self.loaded_nodes:
                        # Newly detected
                        self.loaded_nodes.add(node_path)
                        self.get_logger().info(f"Detected existing node {node_path}")


def main(args=None):
    rclpy.init(args=args)
    
    monitor = ContainerMonitor()
    
    try:
        rclpy.spin(monitor)
    except KeyboardInterrupt:
        pass
    finally:
        monitor.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
