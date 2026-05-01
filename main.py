"""
Emergency Evacuation Route Optimizer - Informed Search Algorithms

Algorithms implemented:
1. Greedy Best-First Search
2. A* Search
3. Hill Climbing Search
4. Genetic Algorithm

Idea:
A smart building system guides a person from a start room to the nearest emergency exit.
The building is represented as a 2D grid.

Grid symbols:
S = Start position
E = Exit / Goal
# = Wall / blocked path
. = Clear hallway, cost = 1
m = Smoky hallway, cost = 5
f = Fire-risk area, cost = 10
"""

from queue import PriorityQueue
import time
import random


# -----------------------------
# 1. BUILDING MAP / ENVIRONMENT
# -----------------------------

building = [
    ['S', '.', '.', '#', '.', '.', 'E'],
    ['#', '#', '.', '#', '.', '#', '.'],
    ['.', '.', 'm', '.', '.', '#', '.'],
    ['.', '#', '#', '#', 'm', '.', '.'],
    ['.', '.', '.', 'f', '.', '.', 'E']
]

start = (0, 0)
exits = [(0, 6), (4, 6)]

# Movement directions: Up, Down, Left, Right
moves = [
    (-1, 0),  # Up
    (1, 0),   # Down
    (0, -1),  # Left
    (0, 1)    # Right
]

# Used by the Genetic Algorithm
move_names = ['U', 'D', 'L', 'R']
move_dictionary = {
    'U': (-1, 0),
    'D': (1, 0),
    'L': (0, -1),
    'R': (0, 1)
}


def cell_cost(cell):
    """Return the movement cost of entering a cell."""
    if cell in ['.', 'S', 'E']:
        return 1
    if cell == 'm':
        return 5
    if cell == 'f':
        return 10
    return float('inf')


def is_valid(position):
    """Check if a position is inside the grid and not a wall."""
    row, col = position
    rows = len(building)
    cols = len(building[0])

    if row < 0 or row >= rows:
        return False
    if col < 0 or col >= cols:
        return False
    if building[row][col] == '#':
        return False

    return True


def get_neighbors(position):
    """Return all valid neighboring cells from the current position."""
    neighbors = []
    row, col = position

    for dr, dc in moves:
        new_position = (row + dr, col + dc)
        if is_valid(new_position):
            neighbors.append(new_position)

    return neighbors


# -----------------------------
# 2. HEURISTIC FUNCTION
# -----------------------------

def manhattan_distance(position, goal):
    """
    Manhattan distance is used because movement is only Up, Down, Left, and Right.
    It estimates how far the current position is from the goal.
    """
    return abs(position[0] - goal[0]) + abs(position[1] - goal[1])


def heuristic(position):
    """
    Since there is more than one exit, use the distance to the nearest exit.
    """
    return min(manhattan_distance(position, exit_position) for exit_position in exits)


# -----------------------------
# 3. PATH RECONSTRUCTION
# -----------------------------

def reconstruct_path(parent, goal):
    """Build the final path by going backward from goal to start."""
    path = []
    current = goal

    while current is not None:
        path.append(current)
        current = parent[current]

    path.reverse()
    return path


def calculate_path_cost(path):
    """Calculate total path cost based on the cells entered."""
    if path is None:
        return float('inf')

    total_cost = 0
    for position in path[1:]:
        row, col = position
        total_cost += cell_cost(building[row][col])

    return total_cost


# -----------------------------
# 4. GREEDY BEST-FIRST SEARCH
# -----------------------------

def greedy_best_first_search(start):
    """
    Greedy Best-First Search chooses the node that looks closest to the goal.

    Evaluation function:
        f(n) = h(n)

    It is fast, but not always optimal because it ignores the real path cost.
    """
    frontier = PriorityQueue()
    frontier.put((heuristic(start), start))

    visited = set()
    parent = {start: None}
    expanded_nodes = 0

    while not frontier.empty():
        current_h, current = frontier.get()

        if current in visited:
            continue

        visited.add(current)
        expanded_nodes += 1

        if current in exits:
            path = reconstruct_path(parent, current)
            return path, calculate_path_cost(path), expanded_nodes

        for neighbor in get_neighbors(current):
            if neighbor not in visited and neighbor not in parent:
                parent[neighbor] = current
                frontier.put((heuristic(neighbor), neighbor))

    return None, float('inf'), expanded_nodes


# -----------------------------
# 5. A* SEARCH
# -----------------------------

def a_star_search(start):
    """
    A* Search uses both:
        g(n) = real cost from start to current node
        h(n) = estimated cost from current node to goal

    Evaluation function:
        f(n) = g(n) + h(n)

    A* gives the lowest-cost route when the heuristic is admissible.
    """
    frontier = PriorityQueue()
    frontier.put((heuristic(start), start))

    parent = {start: None}
    cost_so_far = {start: 0}
    visited = set()
    expanded_nodes = 0

    while not frontier.empty():
        current_f, current = frontier.get()

        if current in visited:
            continue

        visited.add(current)
        expanded_nodes += 1

        if current in exits:
            path = reconstruct_path(parent, current)
            return path, calculate_path_cost(path), expanded_nodes

        for neighbor in get_neighbors(current):
            row, col = neighbor
            new_cost = cost_so_far[current] + cell_cost(building[row][col])

            if neighbor not in cost_so_far or new_cost < cost_so_far[neighbor]:
                cost_so_far[neighbor] = new_cost
                priority = new_cost + heuristic(neighbor)
                frontier.put((priority, neighbor))
                parent[neighbor] = current

    return None, float('inf'), expanded_nodes


# -----------------------------
# 6. HILL CLIMBING SEARCH
# -----------------------------

def hill_climbing_search(start):
    """
    Hill Climbing always moves to the neighbor with the best heuristic value.

    Evaluation idea:
        choose the neighbor with the smallest h(n)

    Important:
    Hill Climbing is not complete and not optimal. It may get stuck in a dead end
    or local minimum, so it may fail even if a valid path exists.
    """
    current = start
    parent = {start: None}
    visited = set()
    expanded_nodes = 0

    while True:
        if current in exits:
            path = reconstruct_path(parent, current)
            return path, calculate_path_cost(path), expanded_nodes

        visited.add(current)
        expanded_nodes += 1

        neighbors = [neighbor for neighbor in get_neighbors(current) if neighbor not in visited]

        if not neighbors:
            return None, float('inf'), expanded_nodes

        # Choose the neighbor closest to any exit.
        # If two neighbors have the same heuristic, choose the one with lower cell cost.
        next_node = min(
            neighbors,
            key=lambda node: (heuristic(node), cell_cost(building[node[0]][node[1]]))
        )

        # Classic hill climbing only accepts a move if it improves the heuristic.
        if heuristic(next_node) >= heuristic(current):
            return None, float('inf'), expanded_nodes

        parent[next_node] = current
        current = next_node


# -----------------------------
# 7. GENETIC ALGORITHM
# -----------------------------

def create_random_chromosome(length):
    """Create a random sequence of moves."""
    return [random.choice(move_names) for _ in range(length)]


def simulate_chromosome(chromosome):
    """
    Convert a chromosome, which is a sequence of moves, into a path on the grid.

    Invalid moves are penalized. The simulation stops when an exit is reached.
    """
    current = start
    path = [current]
    total_cost = 0
    penalty = 0
    reached_exit = False

    for move in chromosome:
        dr, dc = move_dictionary[move]
        next_position = (current[0] + dr, current[1] + dc)

        if is_valid(next_position):
            current = next_position
            path.append(current)

            row, col = current
            total_cost += cell_cost(building[row][col])

            if current in exits:
                reached_exit = True
                break
        else:
            # Penalty for hitting a wall or going outside the grid
            penalty += 20

    distance_to_exit = heuristic(current)

    return path, total_cost, penalty, distance_to_exit, reached_exit


def fitness(chromosome):
    """
    Higher fitness is better.

    The fitness rewards reaching an exit and penalizes:
    - high path cost
    - long distance from the nearest exit
    - invalid moves
    """
    path, total_cost, penalty, distance_to_exit, reached_exit = simulate_chromosome(chromosome)

    score = 1000
    score -= total_cost
    score -= penalty
    score -= distance_to_exit * 15
    score -= len(path) * 0.5

    if reached_exit:
        score += 500

    return score


def selection(population):
    """
    Tournament selection:
    Pick a few random chromosomes and return the best one.
    """
    tournament_size = 5
    candidates = random.sample(population, tournament_size)
    return max(candidates, key=fitness)


def crossover(parent1, parent2):
    """Single-point crossover."""
    if len(parent1) <= 1:
        return parent1[:]

    point = random.randint(1, len(parent1) - 1)
    child = parent1[:point] + parent2[point:]
    return child


def mutate(chromosome, mutation_rate):
    """Randomly change some moves in the chromosome."""
    mutated = chromosome[:]

    for i in range(len(mutated)):
        if random.random() < mutation_rate:
            mutated[i] = random.choice(move_names)

    return mutated


def genetic_algorithm_search(start_position):
    """
    Genetic Algorithm searches for a good sequence of moves.

    It is not guaranteed to find the optimal route, but it can find a valid route
    through repeated selection, crossover, and mutation.
    """
    random.seed(7)  # Makes the result stable every time you run the program

    population_size = 80
    chromosome_length = 25
    generations = 120
    mutation_rate = 0.08

    population = [create_random_chromosome(chromosome_length) for _ in range(population_size)]
    expanded_nodes = 0

    best_chromosome = None
    best_score = float('-inf')
    best_path = None
    best_cost = float('inf')

    for generation in range(generations):
        population = sorted(population, key=fitness, reverse=True)

        current_best = population[0]
        current_score = fitness(current_best)
        expanded_nodes += population_size

        path, cost, penalty, distance, reached_exit = simulate_chromosome(current_best)

        if current_score > best_score:
            best_score = current_score
            best_chromosome = current_best
            best_path = path
            best_cost = cost if reached_exit else float('inf')

        # Stop early if a good valid solution is found
        if reached_exit:
            return path, calculate_path_cost(path), expanded_nodes

        # Elitism: keep the best 10% of the population
        elite_count = population_size // 10
        new_population = population[:elite_count]

        while len(new_population) < population_size:
            parent1 = selection(population)
            parent2 = selection(population)
            child = crossover(parent1, parent2)
            child = mutate(child, mutation_rate)
            new_population.append(child)

        population = new_population

    # Return the best valid path found, if any
    if best_path is not None and best_path[-1] in exits:
        return best_path, calculate_path_cost(best_path), expanded_nodes

    return None, float('inf'), expanded_nodes


# -----------------------------
# 8. DISPLAY FUNCTIONS
# -----------------------------

def print_building():
    """Print the original building grid."""
    print("Building Map:")
    for row in building:
        print(' '.join(row))
    print()


def print_path_on_building(path):
    """Print the building grid with the final path marked using *."""
    display = [row.copy() for row in building]

    if path:
        for row, col in path:
            if display[row][col] not in ['S', 'E']:
                display[row][col] = '*'

    for row in display:
        print(' '.join(row))
    print()


def run_algorithm(name, function):
    """Run an algorithm and print its result."""
    start_time = time.time()
    path, cost, expanded_nodes = function(start)
    end_time = time.time()

    execution_time = end_time - start_time

    print("=" * 60)
    print(name)
    print("=" * 60)

    if path is None:
        print("No path found.")
        print("Expanded nodes:", expanded_nodes)
        print("Execution time:", round(execution_time, 8), "seconds")
    else:
        print("Path:", path)
        print("Path length:", len(path) - 1, "moves")
        print("Total path cost:", cost)
        print("Expanded nodes:", expanded_nodes)
        print("Execution time:", round(execution_time, 8), "seconds")
        print("Path on map:")
        print_path_on_building(path)

    return {
        "algorithm": name,
        "path_length": None if path is None else len(path) - 1,
        "cost": cost,
        "expanded_nodes": expanded_nodes,
        "execution_time": execution_time
    }


# -----------------------------
# 9. MAIN PROGRAM
# -----------------------------

def main():
    print_building()

    results = []
    results.append(run_algorithm("Greedy Best-First Search", greedy_best_first_search))
    results.append(run_algorithm("A* Search", a_star_search))
    results.append(run_algorithm("Hill Climbing Search", hill_climbing_search))
    results.append(run_algorithm("Genetic Algorithm", genetic_algorithm_search))

    print("=" * 60)
    print("PERFORMANCE COMPARISON")
    print("=" * 60)
    print(f"{'Algorithm':30} {'Moves':10} {'Cost':10} {'Expanded Nodes':15}")

    for result in results:
        print(
            f"{result['algorithm']:30} "
            f"{str(result['path_length']):10} "
            f"{str(result['cost']):10} "
            f"{str(result['expanded_nodes']):15}"
        )

    print("\nConclusion:")
    print("Greedy Best-First Search is fast because it only uses h(n), but it may ignore danger costs.")
    print("A* Search is usually the best for evacuation because it considers both distance and danger cost.")
    print("Hill Climbing is simple but may fail because it can get stuck in local minima or dead ends.")
    print("Genetic Algorithm can find a route using evolution, but it is not guaranteed to find the optimal path.")


if __name__ == "__main__":
    main()