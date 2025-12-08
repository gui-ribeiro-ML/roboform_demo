#!/bin/bash
# Diagnostic script to check container and node status

echo "=== Container Processes ==="
ps aux | grep component_container | grep -v grep
echo ""

echo "=== ROS 2 Nodes (all) ==="
ros2 node list
echo ""

echo "=== ROS 2 Daemon Info ==="
ros2 daemon status
echo ""

echo "=== Check specific node ==="
echo "Trying to reach /lc_talker_critical..."
timeout 3 ros2 node info /lc_talker_critical 2>&1 || echo "Node not reachable"
echo ""

echo "=== Network interfaces ==="
ip addr show | grep -E "^[0-9]+:|inet "
echo ""

echo "=== ROS Domain ID ==="
echo "ROS_DOMAIN_ID=${ROS_DOMAIN_ID:-0}"
echo ""

echo "=== Suggestions ==="
echo "If nodes don't appear:"
echo "1. Check if container process is actually running (above)"
echo "2. Restart ros2 daemon: ros2 daemon stop && ros2 daemon start"
echo "3. Set ROS_LOCALHOST_ONLY: export ROS_LOCALHOST_ONLY=1"
echo "4. Check container logs for crash/errors"
