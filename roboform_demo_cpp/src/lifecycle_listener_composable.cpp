// Copyright 2016 Open Source Robotics Foundation, Inc.
//
// Licensed under the Apache License, Version 2.0 (the "License");
// you may not use this file except in compliance with the License.
// You may obtain a copy of the License at
//
//     http://www.apache.org/licenses/LICENSE-2.0
//
// Unless required by applicable law or agreed to in writing, software
// distributed under the License is distributed on an "AS IS" BASIS,
// WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
// See the License for the specific language governing permissions and
// limitations under the License.

#include <chrono>
#include <iostream>
#include <memory>
#include <string>
#include <sstream>
#include <iomanip>

#include "rclcpp/rclcpp.hpp"
#include "rclcpp_lifecycle/lifecycle_node.hpp"

#include "rcutils/logging_macros.h"

#include "std_msgs/msg/string.hpp"

#include "rclcpp_components/register_node_macro.hpp"

using namespace std::chrono_literals;

/// LifecycleListener that monitors IPC performance
/**
 * This node subscribes to lifecycle_chatter topic and displays:
 * - The message content
 * - The memory address of the received data
 * - Whether IPC (zero-copy) is being used
 * 
 * IPC Detection:
 * - If messages from the same container have the SAME address → IPC (zero-copy)
 * - If messages have DIFFERENT addresses → Standard DDS (copy)
 */
class LifecycleListenerComposable : public rclcpp_lifecycle::LifecycleNode
{
public:
  explicit LifecycleListenerComposable(const rclcpp::NodeOptions & options)
  : rclcpp_lifecycle::LifecycleNode("lc_listener", options)
  {
    RCLCPP_INFO(get_logger(), "Lifecycle Listener initialized (IPC monitor)");
  }

  /// Callback for configuring the listener
  rclcpp_lifecycle::node_interfaces::LifecycleNodeInterface::CallbackReturn
  on_configure(const rclcpp_lifecycle::State &)
  {
    RCLCPP_INFO(get_logger(), "Listener configured - monitoring IPC on 'lifecycle_chatter'");
    return rclcpp_lifecycle::node_interfaces::LifecycleNodeInterface::CallbackReturn::SUCCESS;
  }

  /// Callback for activating the listener
  rclcpp_lifecycle::node_interfaces::LifecycleNodeInterface::CallbackReturn
  on_activate(const rclcpp_lifecycle::State & state)
  {
    LifecycleNode::on_activate(state);
    // Create subscription that can receive IPC messages
    sub_ = this->create_subscription<std_msgs::msg::String>(
      "lifecycle_chatter",
      10,
      [this](std_msgs::msg::String::ConstSharedPtr msg) {
        try {
          // Get the memory address where we received the message
          const void* subscriber_addr = static_cast<const void*>(msg.get());
          std::ostringstream sub_addr_stream;
          sub_addr_stream << "0x" << std::hex << std::setw(12) << std::setfill('0') 
                        << reinterpret_cast<uintptr_t>(subscriber_addr);
          
          // Extract the publisher's address from the message data
          // Message format: "[addr:0x123456789abc] HelloWorld #42"
          std::string pub_addr_str = "unknown";
          std::string data = msg->data;
          size_t start = data.find("[addr:");
          if (start != std::string::npos) {
            start += 6; // length of "[addr:"
            size_t end = data.find("]", start);
            if (end != std::string::npos) {
              pub_addr_str = data.substr(start, end - start);
            }
          }
          
          // Compare addresses: if they match, it's IPC (zero-copy)
          bool is_ipc = (pub_addr_str == sub_addr_stream.str());
          std::string verdict = is_ipc ? "✅ IPC - ZERO-COPY!" : "📦 DDS - COPIED";
          std::string explanation = is_ipc ? 
            "Publisher and subscriber share same memory" : 
            "Message was serialized and copied to new memory";
          
          RCLCPP_INFO(
            get_logger(),
            "\n  📨 Received: '%s'\n"
            "  📍 Publisher addr:  %s\n"
            "  📍 Subscriber addr: %s\n",
            // "  🔍 Addresses %s\n"
            // "  %s\n"
            // "  ➜ %s",
            msg->data.c_str(),
            pub_addr_str.c_str(),
            sub_addr_stream.str().c_str()
            // is_ipc ? "MATCH" : "DIFFER",
            // verdict.c_str(),
            // explanation.c_str()
          );

          static int count = 12;
          RCLCPP_WARN(get_logger(), "Listener will crash in %d counts", count);
          if (--count < 0) {
            RCUTILS_LOG_WARN_NAMED(get_name(), "Crashing subscriber...");
            throw std::runtime_error("Simulating error on subscriber callback");
          }
        }
        catch(std::exception& e) {
          // handle error
          RCUTILS_LOG_ERROR_NAMED(get_name(), "%s", e.what());
          trigger_transition(7);  // shutdown
        }
      }
    );
    RCUTILS_LOG_INFO_NAMED(get_name(), "Listener activated - ready to receive messages");
    return rclcpp_lifecycle::node_interfaces::LifecycleNodeInterface::CallbackReturn::SUCCESS;
  }

  /// Callback for deactivating the listener
  rclcpp_lifecycle::node_interfaces::LifecycleNodeInterface::CallbackReturn
  on_deactivate(const rclcpp_lifecycle::State & state)
  {
    LifecycleNode::on_deactivate(state);
    sub_.reset();
    RCUTILS_LOG_INFO_NAMED(get_name(), "Listener deactivated");
    return rclcpp_lifecycle::node_interfaces::LifecycleNodeInterface::CallbackReturn::SUCCESS;
  }

  /// Callback for cleanup
  rclcpp_lifecycle::node_interfaces::LifecycleNodeInterface::CallbackReturn
  on_cleanup(const rclcpp_lifecycle::State &)
  {
    sub_.reset();
    RCUTILS_LOG_INFO_NAMED(get_name(), "Listener cleanup");
    return rclcpp_lifecycle::node_interfaces::LifecycleNodeInterface::CallbackReturn::SUCCESS;
  }

  /// Callback for shutdown
  rclcpp_lifecycle::node_interfaces::LifecycleNodeInterface::CallbackReturn
  on_shutdown(const rclcpp_lifecycle::State & state)
  {
    sub_.reset();
    RCUTILS_LOG_INFO_NAMED(
      get_name(),
      "Listener shutdown from state %s.",
      state.label().c_str());
    return rclcpp_lifecycle::node_interfaces::LifecycleNodeInterface::CallbackReturn::SUCCESS;
  }

  /// Callback for deactivating the listener
  rclcpp_lifecycle::node_interfaces::LifecycleNodeInterface::CallbackReturn
  on_error(const rclcpp_lifecycle::State & state)
  {
    
    sub_.reset();
    RCUTILS_LOG_ERROR_NAMED(get_name(), "Listener crashed");
    return LifecycleNode::on_error(state);
  }

private:
  std::shared_ptr<rclcpp::Subscription<std_msgs::msg::String>> sub_;
};

// Register the component
RCLCPP_COMPONENTS_REGISTER_NODE(LifecycleListenerComposable)
