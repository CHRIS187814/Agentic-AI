# LAB 7: Implementing Behavior Trees with Python for Autonomous Agents

**Course:** BDA403-6N Agentic AI  
**Class:** 6BDA  
**Scenario:** Campus Delivery Robot  
**Library:** `py_trees`

## 1. Objective

The objective of this lab is to design and implement a Behavior Tree (BT) in Python for an autonomous campus delivery robot. The robot must manage its battery, collect a parcel from the campus office, navigate to a staff room, respond to an obstacle, deliver the parcel, and return to the charging dock.

The implementation uses custom behavior classes, a shared Blackboard, composite nodes, decorators, and a tick loop.

## 2. Requirements

- Python 3.10 or later
- `py_trees`
- `pydot` (optional; used for tree diagram generation)
- Graphviz (optional; required by the DOT rendering feature)

Install the Python packages:

```python
!pip install py_trees pydot
```

## 3. Project files

```text
Lab7/
├── lab7_behavior_tree_final.py
├── README.md
└── screenshots/
    ├── normal_delivery.png
    ├── low_battery.png
    ├── obstacle_path.png
    └── behavior_tree.png
```

The screenshot files should be added after running the scenarios in Google Colab. Use screenshots of the actual execution output and generated tree diagram.

## 4. Behavior Tree design

The root node is a **Selector (Fallback)**. It checks its children in priority order:

1. **Recharge Sequence** – checks whether the battery is below 20%; if so, sends the robot to the dock and charges it.
2. **Delivery Sequence** – checks parcel availability, picks up the parcel, navigates to the staff room, delivers it, and returns to the dock.
3. **Idle** – succeeds when neither recharge nor delivery needs to run.

The delivery sequence contains a navigation fallback. The robot first checks whether its current route is clear. If that check fails, the detour behavior waits and switches to the alternate route.

### Simplified tree structure

```text
Campus Robot (Selector / Fallback)
├── Recharge Sequence
│   ├── Inverter
│   │   └── BatteryOK
│   └── GoToDock
├── Delivery Sequence
│   ├── ParcelAvailable
│   ├── OneShot
│   │   └── PickParcel
│   ├── Retry Navigation
│   │   └── Move Or Detour (Selector)
│   │       ├── Go Clear (Sequence)
│   │       │   ├── PathClear
│   │       │   └── MoveToDestination
│   │       └── Detour
│   ├── DeliverParcel
│   └── ReturnToDock
└── Idle
```

## 5. Custom behaviors

### Conditions

| Behavior | Purpose |
|---|---|
| `BatteryOK` | Returns `SUCCESS` when the battery is at least 20%; otherwise returns `FAILURE`. |
| `ParcelAvailable` | Returns `SUCCESS` when a parcel is waiting or has been picked up. |
| `PathClear` | Returns `SUCCESS` when the current route does not contain the obstacle. |

### Actions

| Behavior | Purpose |
|---|---|
| `GoToDock` | Moves the robot to the dock and charges the battery up to the target level. |
| `PickParcel` | Changes the parcel status to `picked`. |
| `MoveToDestination` | Moves towards the staff room over multiple ticks and reduces battery by 4% per movement tick. |
| `Detour` | Waits for the configured number of ticks, changes to the alternate route, and resets movement progress. |
| `DeliverParcel` | Changes the parcel status to `delivered`. |
| `ReturnToDock` | Moves the robot back to the charging dock. |

Each behavior returns a `py_trees.common.Status` value: `SUCCESS`, `FAILURE`, or `RUNNING`.

## 6. Blackboard

The Blackboard stores shared state used by the robot's behaviors. Behaviors access it through registered Blackboard clients rather than relying on global state.

| Key | Initial value in each scenario | Description |
|---|---|---|
| `battery` | Depends on scenario | Current battery percentage. |
| `parcel_status` | `waiting` | Parcel state: `waiting`, `picked`, or `delivered`. |
| `obstacle_route` | `None` | Route containing an obstacle, if any (`A` or `B`). |
| `robot_position` | `office` | Current robot location/state. |
| `route` | `A` | Route currently selected by the robot. |
| `move_progress` | `0` | Number of movement ticks completed on the current route. |

The implementation uses separate reader and writer clients to respect `py_trees` Blackboard access permissions.

## 7. Decorators

Three decorators are used:

1. **Inverter:** Wraps `BatteryOK`. It reverses the condition result, so the recharge branch succeeds when the battery is below 20%.
2. **OneShot:** Wraps `PickParcel`. Once pickup succeeds, the action is not repeated if the delivery sequence is interrupted and resumed.
3. **Retry:** Wraps the navigation selector. It allows navigation to be attempted again after the detour behavior changes the route.

The recharge and delivery branches use memory-enabled Sequences where appropriate. The navigation check uses a non-memory Sequence so that `PathClear` is checked again on subsequent ticks.

## 8. Running the program in Google Colab

### Step 1: Install dependencies

```python
!pip install py_trees pydot
```

### Step 2: Upload the Python file

```python
from google.colab import files
uploaded = files.upload()
```

Upload `lab7_behavior_tree_final.py`.

### Step 3: Run all three scenarios

```python
!python lab7_behavior_tree_final.py
```

The program runs the normal, low-battery, and obstacle scenarios. It prints the behavior tree and Blackboard state after each tick. The configured delay is 0.5 seconds per tick.

### Optional: Run one scenario from a notebook cell

```python
from lab7_behavior_tree_final import run_scenario

run_scenario("normal", ticks=20, delay=0.5, make_diagram=True)
```

Use `"low_battery"` or `"obstacle"` as the scenario name to run the other test cases.

## 9. Test scenarios and expected behavior

The program defines the following test cases. Run them and use the actual final Blackboard values and console output in the submitted screenshots.

### Test A: Normal delivery

- Initial battery: 100%.
- No obstacle is present.
- The robot checks that a parcel is available and picks it up.
- It follows route A, reaches the staff room, delivers the parcel, and returns to the dock.

**Expected final state:** parcel status `delivered`; robot position `dock`.

### Test B: Low battery at the start

- Initial battery: 15%.
- The battery is below the 20% threshold.
- The high-priority recharge branch is selected.
- The robot travels to the dock and charges until it reaches the configured target of at least 80%.
- The delivery branch can then proceed.

**Expected final state:** parcel status `delivered`; robot position `dock`.

### Test C: Obstacle on the path

- Initial battery: 70%.
- An obstacle is introduced on route A at tick 2.
- The path condition detects that route A is blocked.
- The detour behavior waits, selects route B, and resets movement progress.
- The retry decorator allows navigation to be attempted again on the alternate route.

**Expected final state:** parcel status `delivered`; robot position `dock`; selected route B.

## 10. Behavior Tree vs. Finite State Machine (FSM) — 150–200 words

A Behavior Tree is easier to extend than a Finite State Machine for this campus delivery robot because its tasks are organised into reusable conditions, actions, sequences, selectors, and decorators. For example, battery checking and recharging are placed in a separate high-priority branch, while parcel pickup, navigation, delivery, and returning to the dock are grouped in a delivery sequence. If a new requirement is introduced, such as avoiding a restricted corridor or checking parcel weight, a new behavior can be added to the relevant branch without redesigning the entire control structure.

In an FSM, the robot's behavior is represented by states and transitions. As more conditions and exceptional situations are introduced, the number of transitions can grow, making the system harder to maintain and understand. A Behavior Tree also supports reactive checks: the robot can re-evaluate whether a path is clear and respond when an obstacle appears. Decorators such as Retry and Inverter provide additional control without requiring many extra states. Therefore, Behavior Trees offer a modular and readable approach for this robot, especially when its tasks and environmental conditions may change.

## 11. Screenshots checklist

Add the following actual screenshots to the `screenshots/` folder:

- [ ] `normal_delivery.png` — console output for the normal delivery test.
- [ ] `low_battery.png` — console output showing recharge priority.
- [ ] `obstacle_path.png` — console output showing obstacle detection and route change.
- [ ] `behavior_tree.png` — generated behavior tree diagram or a clear ASCII tree capture.

If the diagram is generated in the Colab runtime, download it from the `screenshots/` directory and place it in your GitHub repository.

## 12. Conclusion

This lab implements a campus delivery robot using `py_trees`. The robot uses a Selector to prioritize recharging, Sequences to organise delivery actions, a Blackboard to share state, and decorators to invert conditions, prevent repeated pickup, and retry navigation. The three test scenarios demonstrate how the behavior tree is designed to respond to normal operation, low battery, and an obstacle on the selected route.

---

**Submission:** Upload the Python file, this README, and the four screenshots into the `Lab7` folder in the existing GitHub repository. Submit the link to that folder in Google Classroom.
