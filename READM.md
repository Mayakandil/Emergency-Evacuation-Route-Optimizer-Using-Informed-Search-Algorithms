# Emergency Evacuation Route Optimizer Using Informed Search Algorithms

## Project Idea

This project implements an **Emergency Evacuation Route Optimizer**.  
The agent represents a smart building system that guides a person from a starting room to the safest emergency exit.

The project uses **informed search algorithms**, which means the algorithms use a heuristic function to guide the search.

Implemented algorithms:

1. Greedy Best-First Search
2. A* Search

---

## Why This Idea Is Easy

This idea is easier than many other project ideas because the environment is a simple 2D grid.  
Each cell is easy to understand:

- `S` = Start
- `E` = Exit
- `#` = Wall / blocked path
- `.` = Clear hallway
- `m` = Smoky hallway
- `f` = Fire-risk area

The agent only moves in four directions:

- Up
- Down
- Left
- Right

---

## PEAS Description

### Performance Measure

The agent should:

- Find a path from the start position to an emergency exit.
- Prefer safer and lower-cost paths.
- Avoid blocked walls.
- Reduce the number of explored nodes if possible.

### Environment

The environment is a building represented as a 2D grid.  
The grid contains clear hallways, smoky areas, fire-risk areas, walls, a start position, and exits.

### Actuators

The agent can move:

- Up
- Down
- Left
- Right

### Sensors

The agent can sense:

- Its current position.
- Whether a neighboring cell is a wall or open.
- The cost of entering a neighboring cell.
- The estimated distance to the nearest exit.

---

## State Space

The state space is represented as a 2D grid.

Each state is a cell position written as:

```python
(row, column)
```

Example:

```python
(0, 0)
```

This means row 0, column 0.

---

## Initial State

The initial state is:

```python
start = (0, 0)
```

This is the starting position of the person inside the building.

---

## Goal State

There are two possible exits:

```python
exits = [(0, 6), (4, 6)]
```

The goal is reached when the agent reaches any exit.

---

## Valid Actions

The valid actions are:

```python
moves = [
    (-1, 0),  # Up
    (1, 0),   # Down
    (0, -1),  # Left
    (0, 1)    # Right
]
```

The agent cannot move outside the grid or into a wall.

---

## Cell Costs

Different cells have different costs:

| Symbol | Meaning | Cost |
|---|---|---:|
| `.` | Clear hallway | 1 |
| `S` | Start | 1 |
| `E` | Exit | 1 |
| `m` | Smoky hallway | 5 |
| `f` | Fire-risk area | 10 |
| `#` | Wall | Blocked |

These costs are important for A* Search.

---

## Heuristic Function

The project uses **Manhattan Distance** as the heuristic:

```python
h(n) = abs(current_row - goal_row) + abs(current_col - goal_col)
```

Manhattan Distance is suitable because the agent can only move Up, Down, Left, and Right.

Since there are multiple exits, the heuristic chooses the distance to the nearest exit.

---

## Algorithm 1: Greedy Best-First Search

Greedy Best-First Search uses only the heuristic value.

Evaluation function:

```text
f(n) = h(n)
```

This means it always chooses the node that looks closest to the goal.

### Advantage

It is usually fast because it follows the closest-looking path.

### Disadvantage

It is not always optimal because it ignores the real cost of the path.

For example, it may choose a route that looks short but passes through smoke or fire-risk cells.

---

## Algorithm 2: A* Search

A* Search uses both the real cost and the heuristic.

Evaluation function:

```text
f(n) = g(n) + h(n)
```

Where:

- `g(n)` = real cost from the start to the current node
- `h(n)` = estimated cost from the current node to the nearest exit

### Advantage

A* usually finds the best path when the heuristic is admissible.

### Why A* Is Better for This Project

In emergency evacuation, the best route is not always the shortest route.  
A slightly longer route may be safer if it avoids smoke or fire-risk areas.

That is why A* is better than Greedy Best-First Search for this problem.

---

## Data Structures Used

### PriorityQueue

Both Greedy Best-First Search and A* use a priority queue.

The priority queue always removes the node with the smallest priority value first.

For Greedy:

```python
priority = h(n)
```

For A*:

```python
priority = g(n) + h(n)
```

### Parent Dictionary

The parent dictionary stores where each node came from.

It is used to reconstruct the final path after reaching the goal.

Example:

```python
parent[neighbor] = current
```

### Cost Dictionary

A* uses a cost dictionary:

```python
cost_so_far[position]
```

This stores the cheapest known cost from the start to each position.

---

## How to Run the Project

Open the folder in VS Code or Terminal and run:

```bash
python3 main.py
```

---

## Expected Output

The program prints:

- The building map
- The path found by Greedy Best-First Search
- The path found by A* Search
- Path length
- Total path cost
- Number of expanded nodes
- Execution time
- A final comparison table

---

## Performance Analysis

Greedy Best-First Search usually expands fewer nodes because it only cares about the heuristic value.  
However, it is not guaranteed to find the safest or lowest-cost path.

A* Search considers both the real cost and the estimated distance, so it is more reliable for this problem.

In this evacuation project, **A* is the better algorithm** because it can avoid dangerous areas with high costs, such as smoke and fire-risk cells.

---

## Discussion Notes

You should be ready to explain:

1. Why the building is represented as a 2D grid.
2. What each grid symbol means.
3. Why walls cannot be entered.
4. Why smoky and fire-risk areas have higher costs.
5. What the heuristic function does.
6. Why Manhattan Distance is used.
7. Difference between Greedy and A*.
8. Why Greedy uses `f(n) = h(n)`.
9. Why A* uses `f(n) = g(n) + h(n)`.
10. Why A* is better for emergency evacuation.
