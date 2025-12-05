# Testing IPC Performance in Composable Nodes

This demo shows how to verify that Intra-Process Communication (IPC) is working by monitoring memory addresses of messages.

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│ container_critical (Process 1)                                   │
│  ┌────────────────────────┐                                      │
│  │ lc_talker_critical     │──┐                                   │
│  │ (crashes @ 10s)        │  │                                   │
│  └────────────────────────┘  │                                   │
└──────────────────────────────┼───────────────────────────────────┘
                               │ DDS (serialized, different addresses)
┌──────────────────────────────┼───────────────────────────────────┐
│ container_sensors (Process 2)│                                   │
│  ┌────────────────────┐      │  ┌────────────────────┐           │
│  │ lc_talker_sensor1  │──────┼─▶│ lc_listener_ipc    │           │
│  │ (crashes @ 50s)    │  IPC │  │ (SAME container)   │           │
│  └────────────────────┘      │  └────────────────────┘           │
│                              │       ▲                            │
│  ┌────────────────────┐      │       │ IPC (zero-copy,           │
│  │ lc_talker_sensor2  │──────┼───────┘ SAME addresses)           │
│  │ (crashes @ 100s)   │      │                                   │
│  └────────────────────┘      │                                   │
└──────────────────────────────┼───────────────────────────────────┘
                               │ DDS (serialized, different addresses)
┌──────────────────────────────┼───────────────────────────────────┐
│ container_listener_isolated  │                                   │
│ (Process 3)                  │                                   │
│  ┌────────────────────────┐  │                                   │
│  │ lc_listener_dds        │◀─┘                                   │
│  │ (DIFFERENT container)  │                                      │
│  └────────────────────────┘                                      │
└─────────────────────────────────────────────────────────────────┘
```

## How IPC Detection Works

The listener nodes print the **memory address** of each received message:

- **IPC (Same Container)**: Messages share the same pointer → **SAME address** across callbacks
- **DDS (Different Container)**: Messages are copied → **DIFFERENT address** each time

## Build and Run

### 1. Build the Package
```bash
cd ~/ros2_ws
colcon build --packages-select roboform_demo_cpp
source install/setup.bash
```

### 2. Launch the Hybrid Demo
```bash
# Terminal 1: Launch all containers
ros2 launch roboform_demo_cpp lifecycle_hybrid_demo_launch.py
```

### 3. Activate All Nodes
```bash
# Terminal 2: Activate nodes
source ~/ros2_ws/install/setup.bash
bash ~/ros2_ws/src/roboform_demo/roboform_demo_cpp/launch/control_hybrid_nodes.sh
```

## Expected Output

### lc_listener_ipc (SAME container as talkers - IPC)
```
📨 Received: 'Lifecycle HelloWorld #50'
📍 Msg addr:  0x00007f1234567890  📦 NEW
📍 Data addr: 0x00007f1234567920

📨 Received: 'Lifecycle HelloWorld #49'
📍 Msg addr:  0x00007f1234567890  🔄 SAME (IPC?)  ← SAME ADDRESS = IPC!
📍 Data addr: 0x00007f1234567920
```

### lc_listener_dds (DIFFERENT container - DDS)
```
📨 Received: 'Lifecycle HelloWorld #50'
📍 Msg addr:  0x00007f9876543210  📦 NEW
📍 Data addr: 0x00007f9876543300

📨 Received: 'Lifecycle HelloWorld #49'
📍 Msg addr:  0x00007faabbccddee  📦 NEW  ← DIFFERENT ADDRESS = DDS copy!
📍 Data addr: 0x00007faabbccdef0
```

## What to Look For

### ✅ IPC is Working When:
- `lc_listener_ipc` shows **🔄 SAME** addresses repeatedly
- Messages from `sensor1` and `sensor2` in same container have consistent addresses
- This means **zero-copy** message passing

### ✅ DDS is Working When:
- `lc_listener_dds` shows **📦 NEW** addresses every time
- Different address on each callback
- This means messages are **copied/serialized** across processes

## Crash Isolation Timeline

Watch what happens as nodes crash:

| Time | Event | Expected Behavior |
|------|-------|-------------------|
| 0s | All nodes active | All listeners receiving messages |
| 10s | `lc_talker_critical` crashes | Only `container_critical` dies, others continue |
| 50s | `lc_talker_sensor1` crashes | `container_sensors` crashes (all 3 nodes), `container_listener_isolated` survives |
| 100s | `lc_talker_sensor2` would crash | Already dead from sensor1 crash |

## Performance Metrics

You can also measure latency:

```bash
# Terminal 3: Check topic statistics
ros2 topic hz /lifecycle_chatter
ros2 topic bw /lifecycle_chatter
```

Expected results:
- IPC: Lower latency, lower CPU overhead
- DDS: Higher latency, serialization overhead

## Key Insights

1. **IPC Only Works Within Same Container** (same process)
2. **Memory addresses prove zero-copy** (same address = no copy)
3. **Crash isolation requires separate containers** (separate processes)
4. **Hybrid approach balances both**: IPC for performance groups, isolation for critical nodes

## Troubleshooting

If you don't see IPC behavior:
- Verify nodes are in the same container: `ps aux | grep component_container`
- Check `use_intra_process_comms: True` is set
- Ensure lifecycle nodes are **activated** (configured state doesn't publish)

## Manual Testing

Activate nodes individually to see effects:

```bash
# Just activate sensor1 and ipc listener
ros2 lifecycle set /lc_talker_sensor1 configure
ros2 lifecycle set /lc_talker_sensor1 activate
ros2 lifecycle set /lc_listener_ipc configure
ros2 lifecycle set /lc_listener_ipc activate

# Add sensor2 later
ros2 lifecycle set /lc_talker_sensor2 configure
ros2 lifecycle set /lc_talker_sensor2 activate
```
