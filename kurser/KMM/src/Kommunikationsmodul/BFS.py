from collections import deque

class ArenaGraph:
    def __init__(self, edges=()):
        self._adjacent = {}
        self._blocked_nodes = set()
        self._blocked_edges = set()
        for a, b in edges:
            self.add_edge(a, b)

    # ---- building the arena -------------------------------------------

    def add_edge(self, a, b):
        for u, v in ((a, b), (b, a)):
            neighbors = self._adjacent.setdefault(u, [])
            if v not in neighbors:
                neighbors.append(v)

    # ---- obstacles -----------------------------------------------------

    def block_node(self, node):
        self._blocked_nodes.add(node)

    def unblock_node(self, node):
        self._blocked_nodes.discard(node)

    def block_edge(self, a, b):
        self._blocked_edges.add(frozenset((a, b)))

    def unblock_edge(self, a, b):
        self._blocked_edges.discard(frozenset((a, b)))

    def clear_obstacles(self):
        self._blocked_nodes.clear()
        self._blocked_edges.clear()

    # ---- search --------------------------------------------------------

    def shortest_path(self, start, goal):
        if goal in self._blocked_nodes:
            return None
        if start == goal:
            return [start]

        parent = {start: None}
        queue = deque([start])

        while queue:
            node = queue.popleft()
            for neighbor in self._open_neighbors(node):
                if neighbor in parent:
                    continue
                parent[neighbor] = node
                if neighbor == goal:
                    return self._rebuild_path(parent, goal)
                queue.append(neighbor)

        return None  # goal never discovered, so it is unreachable

    # ---- helpers -------------------------------------------------------

    def _open_neighbors(self, node):
        for neighbor in self._adjacent[node]:
            if neighbor in self._blocked_nodes:
                continue
            if frozenset((node, neighbor)) in self._blocked_edges:
                continue
            yield neighbor

    @staticmethod
    def _rebuild_path(parent, goal):
        path = []
        node = goal
        while node is not None:
            path.append(node)
            node = parent[node]
        path.reverse()
        return path


# ---- the arena ----------------------------------------------------------
#
# Node numbers follow the sketch of the course:
#
#  1 ----- 2 ----- 3
#  |       |       |
#  |     --*15     |
#  |   |   |       |
#  4--*16--5 ----- 6------ 0 start_node
#  |       |       |
#  |       |     --*17
#  |       |       |
#  7 ----- 8 ----- 9
#  |       |       |
#--*18     *19--   |
#  |       |       |
#  10 ---- 11-*20-12
#          |   |   |
#          |       |
#          |       |
#         13--*21- 14
#              |


ARENA_EDGES = []
POSITIONS = {}

def create_grid(cols, rows):

    node_cols = cols + 1
    node_rows = rows + 1

    edges = []
    positions = {}

    # skapa noder och positioner
    node = 1
    for r in range(node_rows):
        for c in range(node_cols):
            positions[node] = (c, r)
            node += 1
    positions[0] = (cols+1, 1)

    # horisontella kanter
    for r in range(node_rows):
        for c in range(node_cols - 1):
            n = r * node_cols + c + 1
            edges.append((n, n + 1))
    edges.append((2*node_cols, 0))

    # vertikala kanter
    for r in range(node_rows - 1):
        for c in range(node_cols):
            n = r * node_cols + c + 1
            edges.append((n, n + node_cols))

    return edges, positions

def insert_pick_station(edges, positions, node_a, node_b):

    if (node_a, node_b) in edges:
        edges.remove((node_a, node_b))
    elif (node_b, node_a) in edges:
        edges.remove((node_b, node_a))
    else:
        raise ValueError("No edge between the nodes")

    new_node = max(positions.keys()) + 1

    x1, y1 = positions[node_a]
    x2, y2 = positions[node_b]

    positions[new_node] = (
        (x1 + x2) / 2,
        (y1 + y2) / 2
    )

    edges.append((node_a, new_node))
    edges.append((new_node, node_b))

    return edges, positions, new_node

def create_standard_arena():
    edges, positions = create_grid(2, 4)

    # ta bort dessa vägar helt från banan
    edges.remove((10, 13))
    edges.remove((13, 14))

    positions.pop(13)

    pick_nodes = []

    edges, positions, new_node = insert_pick_station(edges, positions, 2, 5)
    pick_nodes.append(new_node)

    edges, positions, new_node = insert_pick_station(edges, positions, 4, 5)
    pick_nodes.append(new_node)

    edges, positions, new_node = insert_pick_station(edges, positions, 6, 9)
    pick_nodes.append(new_node)

    edges, positions, new_node = insert_pick_station(edges, positions, 7, 10)
    pick_nodes.append(new_node)

    edges, positions, new_node = insert_pick_station(edges, positions, 8, 11)
    pick_nodes.append(new_node)

    edges, positions, new_node = insert_pick_station(edges, positions, 11, 12)
    pick_nodes.append(new_node)

    edges, positions, new_node = insert_pick_station(edges, positions, 14, 15)
    pick_nodes.append(new_node)

    return edges, positions, pick_nodes

#picks_staions är en lista av edges där den nya noden ska placeras
def create_custom_arena(cols, rows, pick_stations):
    edges, positions = create_grid(cols, rows)

    pick_nodes = []

    for a, b in pick_stations:
        edges, positions, new_node = insert_pick_station(
            edges,
            positions,
            a,
            b
        )
    pick_nodes.append(new_node)
    return edges, positions, pick_nodes