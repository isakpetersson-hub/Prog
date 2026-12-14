import tkinter as tk
import json
import socket # för test samma dator ej me pi
import threading
import time

#### ARENA FUNKTIONER ######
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
    new_node = 0
    for a, b in pick_stations:
        edges, positions, new_node = insert_pick_station(
            edges,
            positions,
            a,
            b
        )
        pick_nodes.append(new_node)
    return edges, positions, pick_nodes

##TestMode#################
#HOST = "127.0.0.1" # test
#PORT = 5000        # test
#client = socket.socket()
#client.connect((HOST, PORT))
##################################

##HallonMode :) ####################
PI_IP = "192.168.4.1"
PORT = 5000
client = socket.socket()
try:
    client.connect((PI_IP, PORT))
except OSError as e:
    print(f"Kunde inte ansluta: {e}")
    exit()
##############################

""" 
Tanke:
En hastighetsslider
Framåt skickar hastigheten
Backåt skickar hastigheten motsatt
Vänster skickar hastigheten med någon procent offset
Höger skickar hastigheten med motsatt offset

700 250
"""

def receive():
    f = client.makefile("r")

    try:
        for line in f:
            msg = json.loads(line)
 
            print("Received:", msg)

            root.after(
                0,
                lambda m=msg: textbox.insert("end", str(m) + "\n")
            )

    except OSError:
        pass

def send(command): #kommando till servern
    if command in ["F", "B", "V", "H"]:
        data = {
            "command": command,
            "speed": speed_slider.get() 
        }

    elif command in ["FL", "FR", "BL", "BR"]:
        curr_speed = speed_slider.get()
        data = {
            "command": command,
            "speed1": curr_speed,
            "speed2": curr_speed - 450 if curr_speed > 450 else 0 
        }

    elif command in ["S", "D", "R", "PR1", "PR2", "PL1", "PL2", "D", "DO", "STOP"]:
            data = {
                "command": command
            }

    
    elif command == "KP":
        data  = {
            "command": command,
            "KP_R": kp_slider.get()
        }

    elif command == "KD":
        data  = {
            "command": command,
            "KD_R": kd_slider.get()
        }

    elif command == "6":
        data  = {
            "command": command,
            "position": servo_6_slider.get()
        }

    elif command == "4":
        data  = {
            "command": command,
            "position": servo_4_slider.get()
        }
    
    elif command == "2":
        data  = {
            "command": command,
            "position": servo_2_slider.get()
        }
    
    elif command == "1":
        data  = {
            "command": command,
            "position": servo_1_slider.get()
        }
    
    elif command == "7":
        data  = {
            "command": command,
            "position": servo_7_slider.get()
        }

    elif command == "8":
        data = {
            "command": command,
            "position": servo_8_slider.get()
        }
    elif command == "START" or command == "L":
            data = {
            "command": "START",
            "goal": selected_pick_nodes,
            "edges": current_edges,
            "positions": current_positions
        }

    print(f"Skickar: {data}")

    client.sendall(
       (json.dumps(data) + "\n").encode()
    )

def recieve():
    pass

def key_press(event): #tangentbordshantering
    if event.keysym == "q":
        send("FL")

    elif event.keysym == "w":
        send("F")

    elif event.keysym == "e":
        send("FR")

    elif event.keysym == "a":
        send("V")

    elif event.keysym == "s":
        send("S")

    elif event.keysym == "d":
        send("H")

    elif event.keysym == "z":
        send("BL")
    
    elif event.keysym == "x":
        send("B")

    elif event.keysym == "c":
        send("BR")
    elif event.keysym == "L":
        send("L")

root = tk.Tk() ##fönstret
root.title("Robot Controller")
root.geometry("800x800")



title = tk.Label(
    root,
    text="Robot Controller",
    font=("Arial", 16, "bold")
)
title.pack(pady=10)

main_frame = tk.Frame(root)
main_frame.pack(fill="both", expand=True)
                
# Control frame
control_frame = tk.Frame(main_frame)
control_frame.pack(side="left", padx=20, pady=20, anchor="n")

# Right side: map
map_frame = tk.Frame(main_frame)
map_frame.pack(side="right", padx=20, pady=20, fill="both", expand=True)
scrollbar = tk.Scrollbar(map_frame, orient=tk.VERTICAL)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)



# Navigate buttons
navigate_frame = tk.Frame(control_frame)
navigate_frame.pack(pady=20)

# Action buttons
action_frame = tk.Frame(control_frame)
action_frame.pack(pady=20)


canvas = tk.Canvas(
    map_frame,
    width=600,
    height=600,
)

current_edges = []
current_positions = {}

current_pick_nodes = []
selected_pick_nodes = []

def pick_station_clicked(node):

    print ("clicked")
    print(node)

    global selected_pick_nodes

    if node in selected_pick_nodes:
        selected_pick_nodes.remove(node)
        print(f"Removed {node}")
    else:
        selected_pick_nodes.append(node)
        print(f"Added {node}")

    generate_map()

    print(selected_pick_nodes)


def generate_map():
    global current_edges
    global current_positions
    global current_pick_nodes
    global selected_pick_nodes

    canvas.delete("all")

    try:
        cols = int(x_entry.get())
        rows = int(y_entry.get())

    except ValueError:
        print("Felaktiga värden")
        return

    #
    # Standardarena om båda fälten är 0
    #
    if cols == 0 and rows == 0:

        edges, positions, pick_nodes = create_standard_arena()

    #
    # Annars skapa egen arena
    #
    else:

        pick_stations = []

        pick_text = pick_entry.get().strip()

        if pick_text:

            for pair in pick_text.split(";"):

                a, b = pair.split(",")

                pick_stations.append(
                    (int(a), int(b))
                )

        edges, positions, pick_nodes = create_custom_arena(
            cols,
            rows,
            pick_stations
        )


    current_edges = edges
    current_positions = positions
    current_pick_nodes = pick_nodes
    print("Pick nodes", pick_nodes)

    scale = 100
    offset = 50

    #
    # Rita alla kanter
    #
    for node_a, node_b in edges:

        x1, y1 = positions[node_a]
        x2, y2 = positions[node_b]

        canvas.create_line(
            offset + x1 * scale,
            offset + y1 * scale,
            offset + x2 * scale,
            offset + y2 * scale,
            width=4
        )

    #
    # Rita alla noder
    #
    for node, (x, y) in positions.items():

        px = offset + x * scale
        py = offset + y * scale

        if node in selected_pick_nodes:
            color = "gray"
        elif node in current_pick_nodes:
            color = "orange"
        else:
            color = "lightblue"

        circle_id = canvas.create_oval(
            px - 12,
            py - 12,
            px + 12,
            py + 12,
            fill=color
        )

        text_id = canvas.create_text(
            px,
            py,
            text=str(node)
        )

        if node in current_pick_nodes:

            canvas.tag_bind(
                str(circle_id),
                "<Button-1>",
                lambda event, n=node: pick_station_clicked(n)
            )
            canvas.tag_bind(
                text_id,
                "<Button-1>",
                lambda event, n=node: pick_station_clicked(n)
            )

    print("Edges:")
    print(edges)

    print("Positions:")
    print(positions)

canvas.pack(fill="both", expand=True)
canvas['yscrollcommand'] = scrollbar.set
scrollbar.config(command = canvas.yview)

x_entry = tk.Entry(canvas, width=10)
x_entry.pack(padx=(250, 0))

y_entry = tk.Entry(canvas, width=10)
y_entry.pack(padx=(250, 0))

pick_label = tk.Label(
    canvas,
    text="Pick stations (ex: 2,5;4,5;6,9)"
)
pick_label.pack(padx=(250, 0))

pick_entry = tk.Entry(canvas, width=30)
pick_entry.pack(padx=(250, 0))

generate_button = tk.Button(canvas, text="Generate", command=generate_map)
generate_button.pack(padx=(250, 0))

size = 200

canvas.config(scrollregion = canvas.bbox("all"))
frame = control_frame

left_turn_btn = tk.Button(
    navigate_frame,
    text="↖",
    width=8,
    height=3,
    command=lambda: send("FL")
)
left_turn_btn.grid(row=0, column=0)

forward_btn = tk.Button(
    navigate_frame,
    text="↑",
    width=8,
    height=3,
    command=lambda: send("F")
)
forward_btn.grid(row=0, column=1)

right_turn_btn = tk.Button(
    navigate_frame,
    text="↗",
    width=8,
    height=3,
    command=lambda: send("FR")
)
right_turn_btn.grid(row=0, column=2)

left_btn = tk.Button(
    navigate_frame,
    text="←",
    width=8,
    height=3,
    command=lambda: send("V")
)
left_btn.grid(row=1, column=0)

stop_btn = tk.Button(
    navigate_frame,
    text="STOP",
    width=8,
    height=3,
    bg="red",
    fg="white",
    command=lambda: send("S")
)
stop_btn.grid(row=1, column=1)

right_btn = tk.Button(
    navigate_frame,
    text="→",
    width=8,
    height=3,
    command=lambda: send("H")
)
right_btn.grid(row=1, column=2)

back_left_turn_btn = tk.Button(
    navigate_frame,
    text="↙",
    width=8,
    height=3,
    command=lambda: send("BL")
)
back_left_turn_btn.grid(row=2, column=0)

backward_btn = tk.Button(
    navigate_frame,
    text="↓",
    width=8,
    height=3,
    command=lambda: send("B")
)
backward_btn.grid(row=2, column=1)

back_right_turn_btn = tk.Button(
    navigate_frame,
    text="↘",
    width=8,
    height=3,
    command=lambda: send("BR")
)
back_right_turn_btn.grid(row=2, column=2)

rest_btn = tk.Button(
    action_frame,
    text="Rest",
    width=7,
    height=2,
    command=lambda: send("R")
)
rest_btn.grid(row=0, column=0)

def pickup_l_func():
    send("PL1")
    time.sleep(3)
    send("PL2")

pickup_l_button = tk.Button(
    action_frame,
    text="Pick Up L",
    width=7,
    height=2,
    command=pickup_l_func
)
pickup_l_button.grid(row=0, column=1)

def pickup_r_func():
    send("PR1")
    time.sleep(3)
    send("PR2")

pickup_r_button = tk.Button(
    action_frame,
    text="Pick Up R",
    width=7,
    height=2,
    command=pickup_r_func
)
pickup_r_button.grid(row=0, column=2)

done_button = tk.Button(
    action_frame,
    text="Done",
    width=7,
    height=2,
    command=lambda: send("D")
)
done_button.grid(row=0, column=3)

dropoff_button = tk.Button(
    action_frame,
    text="Drop off",
    width=7,
    height=2,
    command=lambda: send("DO")
)
dropoff_button.grid(row=0, column=4)

def product_func():
    servo_8_slider.set(0x80)
    send("8")
    time.sleep(3)
    servo_2_slider.set(0x250)
    send("2")
    time.sleep(1)


product_button = tk.Button(
    action_frame,
    text="Product",
    width=7,
    height=2,
    command=product_func
)
product_button.grid(row=0, column=5)

auto_mode = False
def toggle_auto():
    global auto_mode
    auto_mode = not auto_mode
    if auto_mode:
        auto_btn.config(
            text="Auto: ON",
            bg="green",
            activebackground="green"
        )
        send("START")
    else:
        auto_btn.config(
            text="Auto: OFF",
            bg="red",
            activebackground="red"
        )
        send("STOP")

auto_btn = tk.Button(
    action_frame,
    text="Auto: OFF",
    width=15,
    height=2,
    bg="red",
    fg="white",
    activebackground="red",
    activeforeground="white",
    highlightthickness=0,
    command=toggle_auto
)
auto_btn.grid(row=1, column=0, columnspan=2, pady=10)

def slider_changed(value): # uppdaterar textfältet för slider
    speed_entry.delete(0, tk.END)
    speed_entry.insert(0, value)

speed_frame = tk.Frame(frame)
speed_frame.pack()

servo_1_label = tk.Label(speed_frame, text="Hastighet")
servo_1_label.pack(side="left", padx=(0, 5), anchor="se")

speed_slider = tk.Scale(
    speed_frame,
    from_=0,
    to=2000,
    orient="horizontal",
    length=300,
    command=slider_changed
)
speed_slider.pack()

servo_1_frame = tk.Frame(frame)
servo_1_frame.pack()

servo_1_label = tk.Label(servo_1_frame, text="Servo 1")
servo_1_label.pack(side="left", padx=(0, 5), anchor="se")

servo_1_slider = tk.Scale(
    servo_1_frame,
    from_=0,
    to=0x3ff,
    orient="horizontal",
    length=300,
    showvalue=True,
)
servo_1_slider.set(0x200)
servo_1_slider.bind("<ButtonRelease-1>", lambda x: send("1"))
servo_1_slider.pack(side="right", anchor="center")

servo_2_frame = tk.Frame(frame)
servo_2_frame.pack()

servo_2_label = tk.Label(servo_2_frame, text="Servo 2")
servo_2_label.pack(side="left", padx=(0, 5), anchor="se")

servo_2_slider = tk.Scale(
    servo_2_frame,
    from_=0,
    to=0x3ff,
    orient="horizontal",
    length=300,
    showvalue=True,
)
servo_2_slider.set(0x200)
servo_2_slider.bind("<ButtonRelease-1>", lambda x: send("2"))
servo_2_slider.pack(side="right", anchor="center")

servo_4_frame = tk.Frame(frame)
servo_4_frame.pack()

servo_4_label = tk.Label(servo_4_frame, text="Servo 4")
servo_4_label.pack(side="left", padx=(0, 5), anchor="se")

servo_4_slider = tk.Scale(
    servo_4_frame,
    from_=0,
    to=0x3ff,
    orient="horizontal",
    length=300,
    showvalue=True,
)
servo_4_slider.set(0x200)
servo_4_slider.bind("<ButtonRelease-1>", lambda x: send("4"))
servo_4_slider.pack(side="right", anchor="center")

servo_6_frame = tk.Frame(frame)
servo_6_frame.pack()

servo_6_label = tk.Label(servo_6_frame, text="Servo 6")
servo_6_label.pack(side="left", padx=(0, 5), anchor="se")

servo_6_slider = tk.Scale(
    servo_6_frame,
    from_=0,
    to=0x3ff,
    orient="horizontal",
    length=300,
)
servo_6_slider.set(0x300)
servo_6_slider.bind("<ButtonRelease-1>", lambda x: send("6"))
servo_6_slider.pack()

servo_7_frame = tk.Frame(frame)
servo_7_frame.pack()

servo_7_label = tk.Label(servo_7_frame, text="Servo 7")
servo_7_label.pack(side="left", padx=(0, 5), anchor="se")

servo_7_slider = tk.Scale(
    servo_7_frame,
    from_=0,
    to=0x3ff,
    orient="horizontal",
    length=300,
)
servo_7_slider.set(0x200)
servo_7_slider.bind("<ButtonRelease-1>", lambda x: send("7"))
servo_7_slider.pack()

servo_8_frame = tk.Frame(frame)
servo_8_frame.pack()

servo_8_label = tk.Label(servo_8_frame, text="Servo 8")
servo_8_label.pack(side="left", padx=(0, 5), anchor="se")

servo_8_slider = tk.Scale(
    servo_8_frame,
    from_=0x80,
    to=0x200,
    orient="horizontal",
    length=300,
)
servo_8_slider.bind("<ButtonRelease-1>", lambda x: send("8"))
servo_8_slider.pack()

kp_frame = tk.Frame(frame)
kp_frame.pack()

kp_label = tk.Label(kp_frame, text="KP")
kp_label.pack(side="left", padx=(0, 5), anchor="se")

kp_slider = tk.Scale(
    kp_frame,
    from_=0x00,
    to=0x400,
    orient="horizontal",
    length=300,
)
kp_slider.bind("<ButtonRelease-1>", lambda x: send("KP"))
kp_slider.pack()

kd_frame = tk.Frame(frame)
kd_frame.pack()

kd_label = tk.Label(kd_frame, text="KD")
kd_label.pack(side="left", padx=(0, 5), anchor="se")

kd_slider = tk.Scale(
    kd_frame,
    from_=0x00,
    to=0x400,
    orient="horizontal",
    length=300,
)
kd_slider.bind("<ButtonRelease-1>", lambda x: send("KD"))
kd_slider.pack()

def update_speed(event):
    speed_slider.set(speed_entry.get())


speed_entry = tk.Entry(
    frame,
    width=10
)

speed_entry.insert(0, "0")
speed_entry.bind("<Return>", update_speed)
speed_entry.pack(pady=5)

textbox = tk.Text(frame)
textbox.pack()

def change_focus(event):
    event.widget.focus_set()

root.bind("<Key>", key_press) ## tangentbord -> key_press()
root.bind("<Button>", change_focus)
root.focus_force()

threading.Thread(
    target=receive,
    daemon=True
).start()

try:
    x_entry.insert(0, "0")
    y_entry.insert(0, "0")

    generate_map()
    root.mainloop()
finally:
    client.close()
