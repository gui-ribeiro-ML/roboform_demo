# IPC vs Crash Isolation Trade-offs

## The Fundamental Problem

**You cannot have both full IPC and crash isolation simultaneously.**

### Why?
- **IPC** = Nodes share the same process memory space (zero-copy, low latency)
- **Crash Isolation** = Nodes in separate processes (crashes don't propagate)
- These requirements are **mutually exclusive**

## Architecture Comparison

```
┌─────────────────────────────────────────────────────────────┐
│ Option 1: Separate Containers (Crash Isolated)             │
├─────────────────────────────────────────────────────────────┤
│  Process 1         Process 2         Process 3              │
│  ┌──────────┐     ┌──────────┐     ┌──────────┐            │
│  │ Node A   │────▶│ Node B   │────▶│ Node C   │            │
│  └──────────┘ DDS └──────────┘ DDS └──────────┘            │
│                                                              │
│  ✅ Crash isolated     ❌ No IPC      ⚡ Standard latency    │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│ Option 2: Shared Container (IPC Enabled)                    │
├─────────────────────────────────────────────────────────────┤
│  Process 1                                                   │
│  ┌────────────────────────────────────────┐                 │
│  │ ┌────────┐  IPC  ┌────────┐  IPC  ┌────────┐           │
│  │ │ Node A │──────▶│ Node B │──────▶│ Node C │           │
│  │ └────────┘       └────────┘       └────────┘           │
│  └────────────────────────────────────────────┘             │
│                                                              │
│  ❌ No isolation      ✅ Full IPC      ⚡⚡ Lowest latency   │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│ Option 3: Hybrid (RECOMMENDED)                              │
├─────────────────────────────────────────────────────────────┤
│  Process 1            Process 2                              │
│  ┌──────────┐        ┌────────────────────────────┐         │
│  │ Critical │        │ ┌────────┐  IPC  ┌────────┐│         │
│  │  Node    │───DDS──▶│ Sensor1 │──────▶│ Sensor2││         │
│  └──────────┘        │ └────────┘       └────────┘│         │
│                      └────────────────────────────┘         │
│                                                              │
│  ✅ Critical isolated  ✅ IPC in group  ⚖️ Balanced         │
└─────────────────────────────────────────────────────────────┘
```

## Decision Matrix

| Requirement | Separate Containers | Shared Container | Hybrid |
|------------|--------------------|--------------------|---------|
| Crash isolation | ✅ Full | ❌ None | ✅ Between groups |
| IPC performance | ❌ No IPC | ✅ Full IPC | ✅ Within groups |
| Memory efficiency | ⚠️ Higher | ✅ Lower | ⚖️ Medium |
| Complexity | Simple | Simple | Medium |
| **Best for** | Critical safety | High-rate pipelines | Production systems |

## Recommendations

### Use Separate Containers When:
- ✅ Nodes are safety-critical and must be isolated
- ✅ Nodes are from untrusted sources
- ✅ You need guaranteed fault containment
- ✅ Communication rate is moderate (<100 Hz)

### Use Shared Container When:
- ✅ All nodes are well-tested and trusted
- ✅ You need maximum performance (>1000 Hz data)
- ✅ Nodes form a tightly-coupled processing pipeline
- ✅ Image/point cloud data without serialization overhead

### Use Hybrid Approach When:
- ✅ **Production robotics systems** (most common)
- ✅ Mix of critical and non-critical nodes
- ✅ Some nodes need IPC, others need isolation
- ✅ Balance between performance and reliability

## Launch File Examples

```bash
# Fully isolated (no IPC)
ros2 launch roboform_demo_cpp lifecycle_composable_isolated_demo_launch.py

# Hybrid approach (IPC within groups, isolated between groups)
ros2 launch roboform_demo_cpp lifecycle_hybrid_demo_launch.py
```

## Key Takeaway

**You must choose based on your priorities:**
- Need reliability? → Separate containers
- Need performance? → Shared container
- Need both? → **Hybrid: group by trust/coupling, isolate critical paths**

For most real robotics systems, the **hybrid approach** provides the best balance.
