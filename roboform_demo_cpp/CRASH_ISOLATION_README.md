# Composable Lifecycle Node - Crash Isolation Testing

## The Problem
Composable nodes in the **same container share the same process**. When one node has an uncaught exception, it crashes the entire container and all nodes within it. This is true regardless of intra-process communication settings.

## The Solution: Separate Containers

To achieve true crash isolation with composable nodes, you must run each node in its **own container** (separate process).

## Launch File Comparison

### ❌ NO Isolation: `lifecycle_shared_container_launch.py`
- Both nodes in ONE container (one process)
- When `lc_talker_short` crashes → **both nodes die**
- Demonstrates the problem

```bash
ros2 launch roboform_demo_cpp lifecycle_shared_container_launch.py
```

### ✅ WITH Isolation: `lifecycle_composable_demo_launch.py`
- Each node in its OWN container (separate processes)
- When `lc_talker_short` crashes → **only that container dies**
- `lc_talker_long` continues running
- Demonstrates the solution

```bash
ros2 launch roboform_demo_cpp lifecycle_composable_demo_launch.py
```

## Testing Steps

1. **Build the package:**
   ```bash
   cd ~/ros2_ws
   colcon build --packages-select roboform_demo_cpp
   source install/setup.bash
   ```

2. **Test WITH isolation (separate containers):**
   ```bash
   # Terminal 1: Launch
   ros2 launch roboform_demo_cpp lifecycle_composable_demo_launch.py
   
   # Terminal 2: Activate nodes
   ros2 lifecycle set /lc_talker_short configure
   ros2 lifecycle set /lc_talker_short activate
   ros2 lifecycle set /lc_talker_long configure
   ros2 lifecycle set /lc_talker_long activate
   ```
   
   **Expected:** After 10 seconds, `container_short` crashes but `container_long` continues ✓

3. **Test WITHOUT isolation (shared container):**
   ```bash
   # Terminal 1: Launch
   ros2 launch roboform_demo_cpp lifecycle_shared_container_launch.py
   
   # Terminal 2: Activate nodes
   ros2 lifecycle set /lc_talker_short configure
   ros2 lifecycle set /lc_talker_short activate
   ros2 lifecycle set /lc_talker_long configure
   ros2 lifecycle set /lc_talker_long activate
   ```
   
   **Expected:** After 10 seconds, entire container crashes (both nodes die) ✗

## Key Insights

1. **Intra-process communication does NOT provide crash isolation** - it's just an optimization for message passing
2. **Container = Process** - crash isolation requires separate processes
3. **Trade-offs:**
   - Separate containers = more overhead, but crash isolated
   - Shared container = less overhead, but no crash isolation
4. **Best practice:** Group related/trusted nodes in same container, isolate critical/untrusted nodes in separate containers

## Monitoring

Watch processes during the test:
```bash
# See all containers running
ps aux | grep component_container

# After crash, you should see:
# - Shared container test: no containers left
# - Separate containers test: container_long still running
```

Check node states:
```bash
ros2 lifecycle list
ros2 node list
```
