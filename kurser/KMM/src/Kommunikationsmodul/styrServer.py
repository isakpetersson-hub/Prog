import json
import socket

import threading
import time

import UART_send

HOST = "0.0.0.0"
PORT = 5000
GOAL = []
ARENA_EDGES = []
POSITIONS = {}

dead = False
send_lock = threading.Lock()

def commands(arg, speed1 = 0, speed2 = 0):
    high1 = (speed1 >> 8) & 0xFF ## dela upp i low och high byte
    low1 = speed1 & 0xFF
    high2 = (speed2 >> 8) & 0xFF
    low2 = speed2 & 0xFF
    match arg:
        case 'A':
            return bytearray([5, 0x01, 0x02 , 0x03, 0x04, 0x05, 0x06, 0x07, 0x08])
        case 'F':
            return bytearray([6, 0x01, high1, low1, 0x01, high1, low1])
        case 'B':
            return bytearray([6, 0x00, high1, low1, 0x00, high1, low1])
        case 'V':
            return bytearray([6, 0x01, high1, low1, 0x00, high1, low1])
        case 'H':
            return bytearray([6, 0x00, high1, low1, 0x01, high1, low1])
        case 'S':
            return bytearray([6, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00])
        case 'FL':
            return bytearray([6, 0x01, high2, low2, 0x01, high1, low1])
        case 'FR':
            return bytearray([6, 0x01, high1, low1, 0x01, high2, low2])
        case 'BL':
            return bytearray([6, 0x00, high1, low1, 0x00, high2, low2])
        case 'BR':
            return bytearray([6, 0x00, high2, low2, 0x00, high1, low1])
        case 'R':
            return bytearray([5, 0x02, 0x00, 0x01, 0x01, 0x01, 0x01, 0x03, 0x00, 0x02, 0x00, 0x04, 0x00])   
        case 'PL1':
            return bytearray([5, 0x03, 0x40, 0x02, 0x00, 0x01, 0x80, 0x02, 0x00, 0x02, 0x00, 0x02, 0x00])
        case 'PL2':
            return bytearray([5, 0x03, 0x40, 0x02, 0x70, 0x01, 0xF0, 0x02, 0x80, 0x02, 0x00, 0x02, 0x00])
        case 'PR1':
            return bytearray([5, 0x00, 0xCB, 0x02, 0x00, 0x01, 0x80, 0x02, 0x00, 0x02, 0x00, 0x02, 0x00])
        case 'PR2':
            return bytearray([5, 0x00, 0xCB, 0x02, 0x70, 0x01, 0xF0, 0x02, 0x80, 0x02, 0x00, 0x02, 0x00])
        case 'G':
            return bytearray([5, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x00, 0x00])
        case 'UG':
            return bytearray([5, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x02, 0x00])
        case 'DO':
            return bytearray([5, 0x02, 0x28, 0x01, 0x01, 0x01, 0x01, 0x01, 0xD0, 0x02, 0x00, 0x04, 0x00]) 
        case '1':
            return bytearray([5, high1, low1, 0x04, 0x00, 0x04, 0x00, 0x004, 0x00, 0x04, 0x00, 0x04, 0x00])
        case '2':
            return bytearray([5, 0x04, 0x00, high1, low1, 0x04, 0x00, 0x004, 0x00, 0x04, 0x00, 0x04, 0x00])
        case '4':
            return bytearray([5, 0x04, 0x00, 0x04, 0x00, high1, low1, 0x004, 0x00, 0x04, 0x00, 0x04, 0x00])
        case '6':
            return bytearray([5, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, high1, low1, 0x04, 0x00, 0x04, 0x00])
        case '7':
            return bytearray([5, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x004, 0x00, high1, low1, 0x04, 0x00])
        case '8':
            return bytearray([5, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, high1, low1])

def telemetry_loop(conn, ai):
    try:
        while True:

            msg = {
                "log": ai.log(),
            }
            with send_lock:
                conn.sendall(
                    (json.dumps(msg) + "\n").encode()
                )

            time.sleep(0.5)  # 10 Hz
    except OSError as e:
        print(e)

def handle_client(conn, ai):
    threading.Thread(
        target=telemetry_loop,
        args=(conn, ai),
        daemon=True
    ).start()
    
    try:
        with conn.makefile("r") as f, conn.makefile("w") as w:
            for line in f:
                packet = ""
                msg = json.loads(line)

                command = msg["command"]
                print(f"Command={command}")
                if "speed" in msg:
                    speed = max(0, min(msg["speed"], 2000))
                    print(f"Speed={speed}")
                    packet = commands(command, speed)

                if "speed1" in msg:
                    speed1 = max(0, min(msg["speed1"], 2000))
                    speed2 = max(0, min(msg["speed2"], 2000))

                    packet = commands(command, speed1, speed2)


                if "position" in msg:
                    position = max(0, min(msg["position"], 0x3ff))
                    print(f"Position={position}")

                    packet = commands(command, position)

                if command == "S":
                    packet = commands(command)
                    ai.robot.kill_switch.set()

                if command in ["R", "PL1", "PL2", "PR1", "PR2", "DO"]:
                    packet = commands(command)
                
                if command in ["STOP"]:
                    #ai.robot.dead.set()
                    #ai.self.stop()
                    ai.stop()
                    dead = True
                    ai.robot.kill_switch.set()
                    
                if command in ["START"]:
                    #ai.robot.dead.clear()
                    dead = False
                    ai.robot.kill_switch.clear()
                    

                if command == "D":
                    ai.pickup_done.set()
                    #print("STOOOOOOOOOOOOOOOOOP")
                if "goal" in msg:
                    global GOAL, ARENA_EDGES, POSITIONS
                    ai.robot.kill_switch.clear()
                    print("BABBABABABAABBA")
                    ai.robot.set_mode(1)
                    
                    
                    ARENA_EDGES = [
                        tuple(edge) for edge in msg["edges"]
                    ]
                    
                    POSITIONS = {
                        int(node): tuple(pos)
                        for node, pos in msg["positions"].items()
                    }

                    #print("satt till 1")
                    #ARENA_EDGES = msg["edges"]
                    #POSITIONS = msg["positions"]
                    GOAL = msg["goal"]
                    print("GOAL:", GOAL)
                    print("ARENA_EDGES:", ARENA_EDGES)
                    print("POSITIONS:", POSITIONS)
                    print(GOAL)
                    
                if "KP_R" in msg:
                    ai.robot.set_Kp(msg["KP_R"])
                    
                if "KD_R" in msg:
                    ai.robot.set_Kd(msg["KD_R"])
                
                #if "edges" in msg:
                 #   edges = [tuple(edge) for edge in msg["edges"]]
                 #   positions = {
                 #      int(node): tuple(pos)
                 #       for node, pos in msg["positions"].items()
                 #   }
                 #   graph = ArenaGraph(edges)

                response = {
                    "status": "ok"
                }
                with send_lock:
                    w.write(json.dumps(ai.goods_list) + "\n")
                    w.flush()

                if packet != "":
                    send(packet)

                
                
    except OSError:
        pass
    finally:
        conn.close()
        print("Klient frånkopplad")

def get_goal():
        global GOAL
        return GOAL
        
def get_edges():
    global ARENA_EDGES
    return ARENA_EDGES
    
def get_positions():
    global POSITIONS
    return POSITIONS

def clear_goal():
	global GOAL
	GOAL = []

def send(packet):
    if dead:
        return bytearray([6, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00])
    else:
        UART_send.send(packet)

def styr_server(stop, ai):
    server = socket.socket()
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen(1)
    server.settimeout(1.0)
    print("väntar på anslutning...")
    try:
        while not stop.is_set():
            try:
                conn, addr = server.accept()
            except socket.timeout:
                continue
            handle_client(conn, ai)

    except Exception as e:
        print(e)
    finally:
        server.close()
