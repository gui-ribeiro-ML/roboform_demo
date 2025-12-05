#!/bin/bash
# Script to control both lifecycle nodes through their lifecycle transitions

echo "=== Lifecycle Node Control Script ==="
echo ""
echo "Configuring both nodes..."
ros2 lifecycle set /lc_talker_sensor1 configure
ros2 lifecycle set /lc_talker_sensor2 configure
ros2 lifecycle set /lc_talker_critical configure

echo ""
echo "Waiting 2 seconds..."
sleep 2

echo ""
echo "Activating both nodes..."
ros2 lifecycle set /lc_talker_sensor1 activate
ros2 lifecycle set /lc_talker_sensor2 activate
ros2 lifecycle set /lc_talker_critical activate

echo ""
echo "Both nodes are now active!"
echo "- lc_talker_short will crash after 10 seconds"
echo "- lc_talker_long will crash after 100 seconds"
echo ""
echo "Monitor the output to see if lc_talker_long continues after lc_talker_short crashes"
