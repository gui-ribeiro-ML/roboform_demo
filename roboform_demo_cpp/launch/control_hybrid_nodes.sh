#!/bin/bash
# Script to activate all lifecycle nodes in the hybrid demo

echo "=== Activating Hybrid Demo Nodes ==="
echo ""

# Array of all nodes
nodes=(
    "/lc_talker_critical"
    "/lc_talker_sensor1"
    "/lc_talker_sensor2"
    "/lc_listener_ipc"
    "/lc_listener_dds"
)

echo "Configuring all nodes..."
for node in "${nodes[@]}"; do
    echo "  Configuring $node"
    ros2 lifecycle set "$node" configure
done

echo ""
echo "Waiting 2 seconds..."
sleep 2

echo ""
echo "Activating all nodes..."
for node in "${nodes[@]}"; do
    echo "  Activating $node"
    ros2 lifecycle set "$node" activate
done

echo ""
echo "✅ All nodes activated!"
echo ""
echo "📊 IPC Performance Comparison:"
echo "  - lc_listener_ipc  (SAME container as talkers) → Should show IPC (same addresses)"
echo "  - lc_listener_dds  (DIFFERENT container)        → Should show DDS (different addresses)"
echo ""
echo "⏱️  Crash Timeline:"
echo "  - lc_talker_critical crashes at 10s  (isolated in container_critical)"
echo "  - lc_talker_sensor1  crashes at 50s  (container_sensors continues with sensor2)"
echo "  - lc_talker_sensor2  crashes at 100s (all sensor nodes down)"
echo ""
echo "Watch the terminal output to see IPC vs DDS message delivery!"
