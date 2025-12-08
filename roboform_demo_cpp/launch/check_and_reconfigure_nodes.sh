#!/bin/bash
# Script to check node status and reconfigure respawned nodes

echo "=== Checking ROS 2 Nodes ==="
echo ""
echo "All nodes:"
ros2 node list
echo ""

echo "=== Lifecycle Node States ==="
for node in "/lc_talker_critical" "/lc_talker_sensor1" "/lc_talker_sensor2" "/lc_listener_ipc" "/lc_listener_dds"; do
    if ros2 node list | grep -q "$node"; then
        echo ""
        echo "Node: $node"
        ros2 lifecycle get $node 2>/dev/null || echo "  Status: Not a lifecycle node or not responding"
    else
        echo ""
        echo "Node: $node - NOT FOUND"
    fi
done

echo ""
echo "=== Reconfiguring All Nodes ==="
echo ""

# Array of all lifecycle nodes
nodes=(
    "/lc_talker_critical"
    "/lc_talker_sensor1"
    "/lc_talker_sensor2"
    "/lc_listener_ipc"
    "/lc_listener_dds"
)

for node in "${nodes[@]}"; do
    if ros2 node list | grep -q "$node"; then
        state=$(ros2 lifecycle get "$node" 2>/dev/null | grep "State" || echo "unknown")
        echo "[$node] Current: $state"
        
        # Only configure if in unconfigured state
        if echo "$state" | grep -q "unconfigured"; then
            echo "  → Configuring..."
            ros2 lifecycle set "$node" configure 2>/dev/null
            sleep 0.5
            echo "  → Activating..."
            ros2 lifecycle set "$node" activate 2>/dev/null
        elif echo "$state" | grep -q "inactive"; then
            echo "  → Activating..."
            ros2 lifecycle set "$node" activate 2>/dev/null
        else
            echo "  → Already active or not in configurable state"
        fi
    fi
done

echo ""
echo "✅ Done! All available nodes should now be active."
