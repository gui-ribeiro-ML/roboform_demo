# Understanding IPC Detection in ROS 2 Humble

## The Direct Approach: Address Comparison

This demo uses a clever technique to **definitively prove** IPC:

1. **Publisher** embeds its message address in the data string itself
2. **Subscriber** compares the embedded address with its received address
3. **If they match** → Zero-copy IPC! 🎉
4. **If they differ** → Message was copied (DDS)

```cpp
// Publisher
auto msg = std::make_unique<Message>();
msg->data = "[addr:0x5a6c68a45e50] HelloWorld #42";
publish(std::move(msg));

// Subscriber receives...
// IPC: Still at 0x5a6c68a45e50 ✅
// DDS: Copied to 0x605597ef4470 ❌
```

### With IPC (Same Container):
```
Publisher creates message at:     0x5a6c68a45e50
Embeds address in data:            "[addr:0x5a6c68a45e50] ..."
Publishes via IPC
  ↓
Subscriber receives at:            0x5a6c68a45e50
Extracts embedded address:         0x5a6c68a45e50
Compares:                          MATCH! ✅
  ↓
✅ ZERO-COPY: Publisher and subscriber point to SAME memory!
```

### Without IPC (Different Containers):
```
Publisher creates message at:     0x5a6c68a45e50
Embeds address in data:            "[addr:0x5a6c68a45e50] ..."
Publishes via DDS
  ↓ (serialization + network + deserialization)
Subscriber receives at:            0x605597ef4470
Extracts embedded address:         0x5a6c68a45e50
Compares:                          DIFFER! ❌
  ↓
❌ COPY: Message was serialized and copied to NEW memory!
```

## What You'll See

### IPC Listener (Same Container):
```
🚀 [lc_talker_sensor1] 📤 Publishing from addr=0x5a6c68a45e50 count=40

📨 Received: '[addr:0x5a6c68a45e50] HelloWorld #40'
📍 Publisher addr:  0x5a6c68a45e50
📍 Subscriber addr: 0x5a6c68a45e50
🔍 Addresses MATCH
✅ IPC - ZERO-COPY!
➜ Publisher and subscriber share same memory
```

**Key indicators:**
- ✅ **Publisher address** (embedded in message)
- ✅ **Subscriber address** (where message was received)
- ✅ **Addresses MATCH** → Proof of zero-copy!

### DDS Listener (Different Container):
```
🚀 [lc_talker_sensor1] 📤 Publishing from addr=0x5a6c68a45e50 count=40

📨 Received: '[addr:0x5a6c68a45e50] HelloWorld #40'
📍 Publisher addr:  0x5a6c68a45e50
📍 Subscriber addr: 0x605597ef4470
🔍 Addresses DIFFER
📦 DDS - COPIED
➜ Message was serialized and copied to new memory
```

**Key indicators:**
- 📍 **Publisher address** = 0x5a6c68a45e50 (original)
- 📍 **Subscriber address** = 0x605597ef4470 (new copy)
- ❌ **Addresses DIFFER** → Proof of serialization!

## Why This Proves IPC

This is **definitive proof** because:

1. **Direct Comparison**: Publisher tells subscriber its exact address
2. **No Ambiguity**: Either addresses match (IPC) or don't (DDS)
3. **Clear Evidence**: If subscriber receives at the same address publisher sent from → zero-copy confirmed!

## Technical Details

### How the Demo Works
```cpp
// Publisher encodes its own address
auto msg = std::make_unique<Message>();
void* addr = msg.get();  // Get address
msg->data = "[addr:" + addr_as_string + "] content";

// Subscriber compares
void* received_addr = msg.get();  // Where did I receive this?
string publisher_addr = extract_from_msg(msg->data);
if (received_addr == publisher_addr) → IPC!
```

### With IPC (Same Container)
```
Publisher: "I'm sending from 0x5a6c68a45e50"
Subscriber: "I received at 0x5a6c68a45e50"
Result: MATCH → Zero-copy proven! ✅
```

### With DDS (Different Container)
```
Publisher: "I'm sending from 0x5a6c68a45e50"
   ↓ (serialization)
   ↓ (network/IPC)
   ↓ (deserialization to NEW memory)
Subscriber: "I received at 0x605597ef4470"
Result: DIFFER → Copy confirmed! ❌
```

## Running the Test

```bash
cd ~/ros2_ws
colcon build --packages-select roboform_demo_cpp
source install/setup.bash

# Terminal 1
ros2 launch roboform_demo_cpp lifecycle_hybrid_demo_launch.py

# Terminal 2
bash ~/ros2_ws/src/roboform_demo/roboform_demo_cpp/launch/control_hybrid_nodes.sh
```

## What to Look For

Compare the two listeners side-by-side:

| Metric | IPC Listener | DDS Listener |
|--------|-------------|--------------|
| **Container** | Same as talker | Different from talker |
| **Publisher Address** | 0x5a6c68a45e50 | 0x5a6c68a45e50 |
| **Subscriber Address** | 0x5a6c68a45e50 | 0x605597ef4470 |
| **Addresses** | **MATCH** ✅ | **DIFFER** ❌ |
| **Verdict** | Zero-copy (IPC) | Serialized copy (DDS) |

## Performance Implications

- **IPC**: No serialization overhead, direct memory access, lower latency
- **DDS**: Serialization + deserialization, memory copy, higher latency but works across processes

This is why IPC is only available within the same container (process)!
