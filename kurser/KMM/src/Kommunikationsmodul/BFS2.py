from collections import deque

class Node:
    def __init__(self, state, parent=None, action=None):
        self.state = state
        self.parent = parent
        self.action = action

class GridProblem:
    def __init__(self, initial_state, goal_state, grid):
        self.initial_state = initial_state
        self.goal_state = goal_state
        self.grid = grid

    def is_goal(self, state):
        return state == self.goal_state

def is_valid_cell(self, row, col):
    return (
        0 <= row < len(self.grid)
        and 0 <= col < len(self.grid[0])
        and self.grid[col][row] == 0
    )

def expand(self, node):
    row, col = node.state
    children = []

    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        new_row, new_col = row + dr, col + dc

        if self.is_valid_cell(new_row, new_col):
            child_state = (new_row, new_col)
            child_node = Node(child_state, parent=node)
            children.append(child_node)

    return children

def reconstruct_path(node):
    path = []

    while node:
        path.append(node.state)
        node = node.parent

    return list(reversed(path))

def print_complete_path(path):
    for step, point in enumerate(path):
        print(f"Step {step}: {point}")
        
grid = [
    [0, 1, 0, 0, 1, 0, 0],
    [0, 1, 0, 0, 1, 0, 0],
    [0, 0, 0, 0, 1, 0, 0],
    [0, 0, 1, 0, 1, 0, 0],
    [0, 0, 1, 0, 0, 0, 0],
    [0, 0, 1, 0, 0, 0, 0],
    [0, 0, 1, 0, 0, 0, 0]
]

initial_state = (0, 0)
goal_state = (6, 0)

problem = GridProblem(initial_state, goal_state, grid)

solution_node = breadth_first_search(problem)

print('!! Reached the Goal!!' if solution_node else None)
if solution_node:
    print("Solution found!")
    solution_path = reconstruct_path(solution_node)
    print("Complete Path:")
    print_complete_path(solution_path)
else:
    print("No solution found")