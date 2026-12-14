import threading
from robot import *
from driveMode import *
from ai import *
from styrServer import *
from sensorServer import *
import BFS

def main():
    ai_running = False
    rbt = Robot()
    edges, positions, pick_node = BFS.create_standard_arena()
    graph = BFS.ArenaGraph(edges)
    ai = AI(rbt, graph, positions)

    stop = threading.Event()
    threading.Thread(target=sensor_loop, args=(rbt, stop), daemon=True).start()
    threading.Thread(target=styr_server, args=(stop, ai), daemon=True).start()
    try:
        while not stop.is_set():
            if rbt.drive_mode == 1 and not ai_running:
                ai_running = True
                goals = get_goal()
                while(not goals):
                    goals = get_goal()
                
                goal_nodes = goals.copy()
                goal_nodes.append(0)
                print(goal_nodes)
                edges = get_edges()
                positions = get_positions()
                
                graph = BFS.ArenaGraph(edges)
                ai.graph = graph
                ai.positions = positions
                ai.set_goals(goal_nodes)

                ai.travel()
                rbt.reset()
                ai_running = False
                rbt.drive_mode = 0
                clear_goal()
                ai.graph.clear_obstacles()
                rbt.kill_switch.clear()
                continue
            stop.wait(0.05)
    except KeyboardInterrupt:
        pass
    finally:
        stop.set()

if __name__ == "__main__":
   main()

