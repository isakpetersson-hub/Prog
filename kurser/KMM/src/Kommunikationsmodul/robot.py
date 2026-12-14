
import threading
MAX_SPEED = 1500
MIN_SPEED = 500

class Robot:
    def __init__(self):
        self.kill_switch = threading.Event()
        self.dead = threading.Event()
        self.reset()

    def reset(self):
        self.current_node = 0
        self.previous_node = 0
        self.next_node = 0
    
        self.path = []
        self.path_index = 0

        self.drive_mode = 1

        self.speed = 0          # aktuell PWM
        self.target_speed = 0   # önskad PWM
        
        self.Kp = 0
        self.Kd = 0

        self.turn_left = False
        self.turn_right = False
        self.turn_back = False

        self.arm = 0

        self.lineValue = []
        self.distanceValue = 0
        self.bitmap = []
    
    def update_position(self, node):
        self.previous_node = self.current_node
        self.current_node = node

    def update_sensor(self, line, distance):
        #print(line)
        self.lineValue = line[0:2]
        #print(self.lineValue)
        self.distanceValue = distance
        self.bitmap = line[2:]
        #print(self.bitmap)
    def drive(self):
        #TODO drive
        #probably set_speed
        return
    def set_mode(self, mode):
        self.drive_mode = mode

    def set_speed(self, speed):
        self.target_speed = max(0, min(speed, MAX_SPEED))

    def update_speed(self):
        if self.speed < self.target_speed:
            self.speed += 100

            if self.speed > self.target_speed:
                self.speed = self.target_speed

        elif self.speed > self.target_speed:
            self.speed -= 100

            if self.speed < self.target_speed:
                self.speed = self.target_speed

    def set_Kp(self, New_Kp):
        self.Kp = New_Kp
        
    def set_Kd(self, New_Kd):
        self.Kd = New_Kd
        
    def set_turn_left(self, turn: bool):
        self.turn_left = turn

    def set_turn_right(self, turn: bool):
        self.turn_right = turn

    def set_turn_back(self, turn: bool):
        self.turn_back = turn

    def get_current_node(self):
        return self.current_node

    def get_line_sensor(self):
        return self.lineValue
    def get_distance_sensor(self):
        return self.distanceValue
    def get_bitmap(self):
        return self.bitmap
