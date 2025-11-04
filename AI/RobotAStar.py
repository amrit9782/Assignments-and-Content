import numpy as np
import heapq

# Constants
MOVES = [(-1, 0), (1, 0), (0, -1), (0, 1)]

# Robot avoids all furniture and people
ROBOT_OBSTACLES = {'W', 'T', 'H', 'S', 'c', 'b', 'A', 'k', 'F', 'G'} | set('12345678')

# Person avoids only walls and large furniture (but can step on chairs!)
PERSON_OBSTACLES = {'W', 'T', 'S', 'c', 'b', 'A', 'k', 'F', 'G'}

# Robot can walk on: empty, door, room labels, its own position
WALKABLE = {'.', 'd', 'L', 'D', 'K', 'B', 'C', ' ', 'r'}


def is_valid_robot_pos(grid, x, y):
    h, w = grid.shape
    if x < 0 or y < 0 or x + 1 >= w or y + 1 >= h:
        return False
    for dy in [0, 1]:
        for dx in [0, 1]:
            if grid[y + dy][x + dx] in ROBOT_OBSTACLES:
                return False
    return True

def find_robot_position(grid):
    r_positions = [(x, y) for y in range(grid.shape[0]) for x in range(grid.shape[1]) if grid[y][x] == 'r']
    for x, y in r_positions:
        if ((x + 1, y) in r_positions and (x, y + 1) in r_positions and (x + 1, y + 1) in r_positions):
            print(f"Found 2x2 robot block at top-left: ({x}, {y})")
            return (x, y)
    print("No valid 2x2 'r' block found")
    return (0, 0)

def find_people_and_chairs(grid):
    people = {}
    chairs = []
    for y in range(grid.shape[0]):
        for x in range(grid.shape[1]):
            val = grid[y][x]
            if val in '12345678':
                people[int(val)] = (x, y)
            elif val == 'H':
                chairs.append((x, y))
    print(f"Found {len(people)} people and {len(chairs)} chairs")
    return people, chairs

def heuristic(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def a_star(grid, start, goal, is_robot=True):
    obstacles = ROBOT_OBSTACLES if is_robot else PERSON_OBSTACLES
    def is_valid(x, y):
        h, w = grid.shape
        if not (0 <= x < w and 0 <= y < h):
            return False
        return grid[y][x] not in obstacles

    open_set = [(heuristic(start, goal), 0, start)]
    came_from = {}
    g_score = {start: 0}

    while open_set:
        _, cost, current = heapq.heappop(open_set)
        if current == goal:
            return cost

        for dx, dy in MOVES:
            nx, ny = current[0] + dx, current[1] + dy
            if not is_valid(nx, ny):
                continue
            neighbor = (nx, ny)
            tentative = cost + 1
            if neighbor not in g_score or tentative < g_score[neighbor]:
                g_score[neighbor] = tentative
                heapq.heappush(open_set, (tentative + heuristic(neighbor, goal), tentative, neighbor))
                came_from[neighbor] = current

    return None

def find_adjacent_valid_robot_positions(grid, person_pos):
    x, y = person_pos
    adjacent = []
    for dx, dy in MOVES:
        rx, ry = x + dx, y + dy
        if is_valid_robot_pos(grid, rx, ry):
            adjacent.append((rx, ry))
    return adjacent

def assign_chairs_to_people(people, chairs):
    assignments = {}
    sorted_people = sorted(people.items())
    for i, (pid, ppos) in enumerate(sorted_people):
        if i < len(chairs):
            assignments[pid] = chairs[i]
    return assignments

def main():
    
    robot_pos = find_robot_position(grid)
    people, chairs = find_people_and_chairs(grid)
    assignments = assign_chairs_to_people(people, chairs)

    total_cost = 0

    for pid in sorted(people):
        person_pos = people[pid]
        chair_pos = assignments.get(pid)

        if not chair_pos:
            print(f"No chair assigned to person {pid}")
            continue

        print(f"\nGuiding person {pid} at {person_pos} to chair at {chair_pos}")

        adj_positions = find_adjacent_valid_robot_positions(grid, person_pos)
        if not adj_positions:
            print(f"No adjacent valid 2x2 robot position near person {pid}")
            continue

        # Find shortest robot→adjacent
        min_robot_cost = None
        for adj in adj_positions:
            cost = a_star(grid, robot_pos, adj, is_robot=True)
            if cost is not None and (min_robot_cost is None or cost < min_robot_cost):
                min_robot_cost = cost
                robot_goal = adj

        if min_robot_cost is None:
            print(f"No path from robot to person {pid}")
            continue

        person_to_chair = a_star(grid, person_pos, chair_pos, is_robot=False)
        if person_to_chair is None:
            print(f"No path from person {pid} to chair")
            continue

        total = min_robot_cost + person_to_chair
        total_cost += total
        robot_pos = chair_pos  # Robot follows person

        print(f"Guided person {pid}: Robot→Person = {min_robot_cost}, Person→Chair = {person_to_chair}, Total = {total}")

    print(f"\nTotal cost to guide all people: {total_cost}")

if __name__ == "__main__":
    main()