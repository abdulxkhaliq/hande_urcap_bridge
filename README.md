# hande_urcap_bridge

ROS 2 driver for a **Robotiq Hand-E** mounted on a **Universal Robots** arm. It talks to the
**Robotiq Grippers URCap** over its socket (TCP port 63352 on the robot controller) and offers
the same interface as a `ros2_control` `GripperActionController`, so MoveIt and any
`GripperCommand` client work unchanged.

## Interface

| Kind | Name | Type | Notes |
|---|---|---|---|
| Action | `/gripper_controller/gripper_cmd` | `control_msgs/action/GripperCommand` | `position`: per-finger opening in m, 0 = closed, 0.025 = fully open. `max_effort`: 20–130 N, 0 = `default_effort` |
| Topic | `joint_states` | `sensor_msgs/msg/JointState` | `robotiq_hande_left_finger_joint`, `robotiq_hande_right_finger_joint` (same per-finger opening) |
| Service | `~/activate` | `std_srvs/srv/Trigger` | Activates the gripper (fingers close and open once to calibrate) |

## Parameters

| Name | Default | Meaning |
|---|---|---|
| `robot_ip` | `10.18.1.106` | UR controller IP |
| `port` | `63352` | URCap socket port |
| `tf_prefix` | `""` | Prefix for the finger joint names |
| `speed` | `128` | Finger speed, 0–255 |
| `default_effort` | `50.0` | Grip force in N when a goal's `max_effort` is 0 |
| `pos_open` / `pos_closed` | `0` / `255` | URCap position counts at fully open / closed (calibrate with `GET POS`) |
| `goal_timeout` | `5.0` | s, longest a single gripper move may take |
| `auto_activate` | `false` | Activate at start-up |
| `publish_rate` | `20.0` | Hz, joint state rate |

## Requirements

- Robotiq Grippers URCap installed on the robot, Hand-E on the wrist tool connector.
  No URCap program needs to be running.
- ROS 2 (tested on Jazzy) with `control_msgs`, `sensor_msgs`, `std_srvs`.

## Build

Clone it into the `src/` directory of a colcon workspace:

```bash
cd ~/my_ws/src && git clone https://github.com/abdulxkhaliq/hande_urcap_bridge.git
cd ~/my_ws && colcon build --packages-select hande_urcap_bridge && source install/setup.bash
```

## Use

```bash
ros2 launch hande_urcap_bridge hande_urcap_bridge.launch.py robot_ip:=10.18.1.106

ros2 service call /hande_urcap_bridge/activate std_srvs/srv/Trigger

ros2 action send_goal /gripper_controller/gripper_cmd control_msgs/action/GripperCommand "{command: {position: 0.025, max_effort: 50.0}}"
ros2 action send_goal /gripper_controller/gripper_cmd control_msgs/action/GripperCommand "{command: {position: 0.012, max_effort: 50.0}}"
ros2 action send_goal /gripper_controller/gripper_cmd control_msgs/action/GripperCommand "{command: {position: 0.0, max_effort: 50.0}}"
```

Goals are rejected while the gripper is not active or reports a fault.

## Using it with MoveIt

Point the gripper entry of MoveIt's controller file at the same action
(`moveit_simple_controller_manager`):

```yaml
moveit_simple_controller_manager:
  controller_names:
    - scaled_joint_trajectory_controller
    - gripper_controller

  gripper_controller:
    action_ns: gripper_cmd
    type: GripperCommand
    max_effort: 130.0
    default: true
    joints:
      - robotiq_hande_left_finger_joint
```

and keep the Hand-E in the robot description as geometry only (no `ros2_control` block),
since this node, not ros2_control, drives the fingers and publishes their joint states.
