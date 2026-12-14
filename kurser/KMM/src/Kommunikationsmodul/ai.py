import BFS
import styrServer
import robot
import time
import sensorServer
import threading

debug_counter= 0
class AI:
    def __init__(self, robot,graph, positions, goods_list = []):
        self.robot = robot
        self.goods_list = goods_list
        self.graph = graph
        self.positions = positions
        self.index = 0  # for tracking which objective on the overall list
        self.pd_bool = False
        self.running = True
        self.debug_mode = False #set to true when running digital only. Disables calls to hardware only functions and enables additional prints/input functions
        self.debug_mode_crossroads = 0
        self.commandlist = []
        itinerary = []
        self.r_speed = 0
        self.l_speed = 0
        self.crossroads_found = False
        self.pu_done = False
        self.corr_once = True
        self.hinder_found = False
        self.pickup_done = threading.Event()
        self.lean="NONE"
        self.path=[]
        self.hinder_values = []
        self.crossroads_bitmap = []
        self.dead = False
        self.previous_error = 0
        self.rescue_set = True

    def set_goals(self, goals):
        self.goods_list = goals


    # Return whatever you want to output to the console
    def log(self):
        bitmap_fram, bitmap_bak = self.robot.get_bitmap()
        bitmap_fram = [int(bit) for bit in f"{bitmap_fram:016b}"]
        bitmap_bak = [int(bit) for bit in f"{bitmap_bak:016b}"]
        #return [self.hinder_values]
        #return [self.robot.path_index, self.path, self.commandlist, self.robot.current_node, self.robot.previous_node]
        return [self.robot.get_distance_sensor(), bitmap_fram, bitmap_bak]
    def travel(self, debug_mode=False):

        # first we make a goods list of every good

        # tracks which good we should pick up
        current_target_good = 0
        
        self.path = self.make_route(current_target_good)
        self.commandlist = self.generate_commands(self.path)

        self.pd_bool = True
        hinder_found = False
        # main loop for driving

        self.robot.previous_node = 0
        self.robot.current_node = 0
        self.debug_mode = debug_mode
        while (True):
            start = time.perf_counter()
            if self.robot.kill_switch.is_set():
                print("Kill")
                self.pd_bool = False
                self.stop()
                return
            #self.dropoff()
            if current_target_good > len(self.goods_list):
                self.dropoff()
            self.crossroads()
            self.hinder()
            if not self.crossroads_found and not self.hinder_found and self.pd_bool:
                self.pdon()
                continue
            if self.crossroads_found:
                self.crossroads_found=False
                self.pd_bool = False
                self.stop()
                time.sleep(1)
                if hinder_found:
                        pass
                if self.robot.path_index == len(self.commandlist):  # om vi är i en korsning som vi ska hämta något i
                    #if current_target_good == len(self.goods_list):
                    #        self.rescue_set = True
                    if current_target_good == len(self.goods_list) - 1:
                        #Om vi nått slutet av resan så stänger vi av.
                        self.dropoff()
                        break
                    self.stop()
                    self.pickup()  # slår på pickup-läge. När vi lämnar den funktionen så antas vi vara färdiga med pickuppen
                    current_target_good += 1

                    self.robot.previous_node = self.path[len(self.path) - 2]
                    self.robot.current_node = self.path[len(self.path) - 1]

                    self.robot.path_index = 0
                    temppath = self.make_route(current_target_good)
                    self.path = temppath
                    
                    self.commandlist = self.generate_commands(self.path)

                    self.commandlist.insert(0, self.get_turn(self.robot.previous_node, self.robot.current_node, self.path[1]))
                    if self.debug_mode: print("normal new commandlist: ", self.commandlist)

                    print("turn:" , self.commandlist[self.robot.path_index])
                    match (self.commandlist[self.robot.path_index]):
                        case "RIGHT":
                            self.turnRight()
                        case "LEFT":
                            self.turnLeft()
                        case "BACK":
                            self.turn180()
                            self.lunge("FORWARD")
                    self.lunge("SMALL")
                    #self.stand_good()
                    self.lunge("SMALL")
                    self.commandlist.pop(0)
                    self.robot.update_position(self.path[self.robot.path_index + 1])
                else:
                    v1, v2 = self.robot.get_line_sensor()
                    print(f"V1: {v1} V2: {v2}")
                    diff = v2 - v1
                    print("turn:" , self.commandlist[self.robot.path_index])
                    match (self.commandlist[self.robot.path_index]):
                        case "RIGHT":
                            self.turnRight()
                            #self.lunge()
                        case "LEFT":
                            self.turnLeft()
                            #self.lunge()
                        case "BACK":
                            self.turn180()
                            #self.lunge("MINI")
                        #case "STRAIGHT":
                            #self.lunge()
                    self.lunge("MINI")
                    self.stand_good()
                    self.lunge("MINI")
                            
                    self.robot.path_index += 1
                    self.robot.update_position(self.path[self.robot.path_index])
                self.pd_bool = True

            else:
                self.pd_bool = True
            if self.hinder_found:
                self.hinder_found = False
                print("Hinder blocked edge: ", self.path[self.robot.path_index-1],"/", self.path[self.robot.path_index], " with path:", self.path, " and path index:", self.robot.path_index)
                self.graph.block_edge(self.path[self.robot.path_index], self.path[self.robot.path_index+1])
                
                next_tmp = self.path[self.robot.path_index+1]
                self.robot.current_node = self.path[self.robot.path_index]

                self.path=self.make_route(current_target_good)

                self.robot.current_node = next_tmp
                self.path.insert(0, self.robot.current_node)

                self.commandlist=self.generate_commands(self.path)
                if self.debug_mode: print("Hinder commandlist: ", self.commandlist)


                self.robot.path_index = 0
                styrServer.send(bytearray([6, 0x00, 0x01, 0xFF, 0x00, 0x01, 0xFF]))
                time.sleep(0.5)
                styrServer.send(bytearray([6, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00]))
                #self.turn180()
                styrServer.send(bytearray([6, 0x00, 0x05, 0x14, 0x01, 0x05, 0x14]))
                time.sleep(1.28) # 1.32
                styrServer.send(bytearray([6, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00]))
                styrServer.send(bytearray([6, 0x01, 0x01, 0xFF, 0x01, 0x01, 0xFF]))
                time.sleep(0.2)
                styrServer.send(bytearray([6, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00]))
                styrServer.send(bytearray([6, 0x00, 0x05, 0x14, 0x01, 0x05, 0x14]))
                time.sleep(1.35)
                styrServer.send(bytearray([6, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00]))
                self.stand_good()


                self.pd_bool = True
            print(f"Tog {time.perf_counter() - start:.6f} s")
        return

    def make_route(self, target_good=0):
        print("Target good:", target_good, "/", self.goods_list)
        if target_good == -1:
            goal = 0 #
        else:
            goal = self.goods_list[target_good]

        path = self.graph.shortest_path(self.robot.current_node, goal)

        return path

    def crossroads(self):
        if self.debug_mode:
            self.debug_mode_crossroads +=1
            if self.debug_mode_crossroads >= 5:
                self.debug_mode_crossroads=0
                return True
            return False
        l1, l2 = self.robot.get_bitmap()
        
        self.crossroads_bitmap = l1
                
        if self.robot.current_node==0 or self.robot.current_node==2:
            crossroad_check = bin(int(l1)).count("1")
        else:
            crossroad_check = bin(int(l1)).count("1")
        if crossroad_check >= 4:
            print(f"Crossroad found:{self.robot.previous_node},{self.robot.current_node}")
            self.crossroads_found = True
        return self.crossroads_found

    def crossroads_debug(self):
        if self.debug_counter == 1000:
            debug_counter=0
            return True
        self.debug_counter+=1
        return False

    def rescue(self, l2):
            print("yippie jag dog")
            if self.rescue_set:
                if self.lean=="LEFT":
                        print("Rescue lunging right")
                        styrServer.send(bytearray([6, 0x00, 0x01, 0xFF, 0x00, 0x01, 0xFF]))
                        time.sleep(1)
                        styrServer.send(bytearray([6, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00]))
                        self.lunge("RIGHT")
                else:
                        print("Rescue lunging left")
                        styrServer.send(bytearray([6, 0x00, 0x01, 0xFF, 0x00, 0x01, 0xFF]))
                        time.sleep(1)
                        styrServer.send(bytearray([6, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00]))
                        self.lunge("LEFT")

    def pdon(self):
        if self.robot.current_node==0 or self.robot.current_node==6:
            if self.debug_mode: return
            self.rescue_set = True
            ls, rs = self.pd_regulation(430, 400, 200) #511 400, 200
        else:
            if self.debug_mode: return
            self.rescue_set = False
            
            ls, rs = self.pd_regulation(self.robot.speed, self.robot.Kp, self.robot.Kd, 1)

        l_high = (ls >> 8) & 0xFF
        l_low = ls & 0xFF
        r_high = (rs >> 8) & 0xFF
        r_low = rs & 0xFF
        l1, l2 = self.robot.get_bitmap()
        gone_check = bin(int(l1)).count("1")
        if gone_check == 0:
                self.rescue(l2)
                return
        styrServer.send(bytearray([6, 0x01, l_high, l_low, 0x01, r_high, r_low]))
        return

    def pdoff(self):
        self.stop()
        return

    def stop(self):
        if self.debug_mode:
            return
        styrServer.send(bytearray([6, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00]))
        return

    def hinder(self):
        distance = self.robot.get_distance_sensor()
        self.hinder_values.append(distance)
        if self.debug_mode: return False
        
        if (max(self.hinder_values) < 15 and min(self.hinder_values) > 4 and len(self.hinder_values) == 3):
                print(f"Hinder values: {self.hinder_values}")
                if (not (self.hinder_values[0] == self.hinder_values[1] == self.hinder_values[2])):
                        print(f"Hinder values not equal")
                        print(self.hinder_values)
                        self.hinder_values = []
                        self.hinder_found = True
                        return
                
        if (len(self.hinder_values) == 3):
                self.hinder_values.pop(0)
        
        self.hinder_found = False
        return
                    

    def stand_good(self):
            self.stop()
            time.sleep(1)
            v1, v2 = self.robot.get_line_sensor()
            diff = v2 - v1
            print(diff)
            if diff < -0.1:
                self.turnLeftSlightly(abs(diff)*0.6)
            elif diff > 0.1:
                self.turnRightSlightly(abs(diff)*0.6)           

    def pickup(self):
        print("Picking up")
        self.stop()
        time.sleep(1)
        
        v1, v2 = self.robot.get_line_sensor()
        
        bitmap_fram = self.crossroads_bitmap
        bitmap_fram = [int(bit) for bit in f"{bitmap_fram:016b}"]
        
        bitmap_fram = bitmap_fram[5:]

        print(bitmap_fram)      
        
        left = bitmap_fram[0:5].count(1)
        right = bitmap_fram[5:].count(1)
        
        self.lunge("MINI")
        
        self.stand_good()
        
        self.lunge("MINI")
        self.lunge("MINI")
        
        time.sleep(1)
        
        if (left < right):
                print(f"left pickup")
                styrServer.send(bytearray([5, 0x03, 0x40, 0x02, 0x00, 0x01, 0x80, 0x02, 0x00, 0x02, 0x00, 0x02, 0x00])) #0x03, 0x35 va lite sne botten
                time.sleep(3)
                styrServer.send(bytearray([5, 0x03, 0x40, 0x02, 0x70, 0x01, 0xF0, 0x02, 0x80, 0x02, 0x00, 0x02, 0x00]))
        else:
                print("right pickup")
                styrServer.send(bytearray([5, 0x00, 0xCB, 0x02, 0x00, 0x01, 0x80, 0x02, 0x00, 0x02, 0x00, 0x02, 0x00]))
                time.sleep(3)
                styrServer.send(bytearray([5, 0x00, 0xCB, 0x02, 0x70, 0x01, 0xF0, 0x02, 0x80, 0x02, 0x00, 0x02, 0x00]))
        styrServer.send(bytearray([5, 0x04, 0x00, 0x04, 0x00, 0x01, 0xF0, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00]))
        time.sleep(3)
        styrServer.send(bytearray([5, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x01, 0x54, 0x04, 0x00, 0x04, 0x00]))
        time.sleep(3)
        styrServer.send(bytearray([5, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x00, 0x10]))
        time.sleep(4)
        styrServer.send(bytearray([5, 0x04, 0x00, 0x02, 0x50, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00]))
        time.sleep(1.4)
        styrServer.send(bytearray([5, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x02, 0x8A, 0x04, 0x00, 0x04, 0x00]))##########
        time.sleep(2)
        styrServer.send(bytearray([5, 0x02, 0x00, 0x01, 0x01, 0x01, 0x01, 0x03, 0x00, 0x02, 0x00, 0x04, 0x00]))
        time.sleep(3)
        styrServer.send(bytearray([5, 0x02, 0x28, 0x01, 0x01, 0x01, 0x01, 0x01, 0xD0, 0x02, 0x00, 0x04, 0x00]))
        time.sleep(3)
        styrServer.send(bytearray([5, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x02, 0x00]))
        time.sleep(2)
        styrServer.send(bytearray([5, 0x02, 0x00, 0x01, 0x01, 0x01, 0x01, 0x03, 0x00, 0x02, 0x00, 0x04, 0x00]))
        time.sleep(1)
       
        #print("waiting")
        #self.pickup_done.wait()
        #print("done waiting")
        #self.pickup_done.clear()
        #self.pu_done = False
        return

    def turnRight(self):
        if self.debug_mode:
            print("Turning right")
            return
        self.lunge("MINI")
        styrServer.send(bytearray([6, 0x00, 0x05, 0x14, 0x01, 0x05, 0x14]))
        time.sleep(1.28) # 1.32
        styrServer.send(bytearray([6, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00]))
        #time.sleep(39)
        #self.stand_good()
        # sväng 90 grader höger
        return

    def turnLeft(self):
        if self.debug_mode:
            print("Turning left")
            return
        #self.lunge("MINI")
        self.lunge("BAK_SMALL")
        styrServer.send(bytearray([6, 0x01, 0x05, 0x14, 0x00, 0x05, 0x14]))
        time.sleep(1.28) #1.32
        styrServer.send(bytearray([6, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00]))
        #time.sleep(30)
        #self.stand_good()
        # sväng 90 grader vänster
        return
    def turnLeftSlightly(self, duration):
        if self.debug_mode:
            print("Turning left slightly")
            return
        print("Turning left slightly")
        styrServer.send(bytearray([6, 0x01, 0x02, 0x5C, 0x00, 0x02, 0x5C]))
        time.sleep(duration)
        styrServer.send(bytearray([6, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00]))
        # sväng 90 grader vänster
        return
    def turnRightSlightly(self, duration):
        if self.debug_mode:
            print("Turning right slightly")
            return
        print("Turning right slightly")
        styrServer.send(bytearray([6, 0x00, 0x02, 0x5C, 0x01, 0x02, 0x5C]))
        time.sleep(duration)
        styrServer.send(bytearray([6, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00]))
        # sväng 90 grader höger

        return
    def turn180(self):
        if self.debug_mode:
            print("Turning 180")
            return
        styrServer.send(bytearray([6, 0x00, 0x05, 0x14, 0x01, 0x05, 0x14]))
        time.sleep(1.28) # 1.32
        styrServer.send(bytearray([6, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00]))
        styrServer.send(bytearray([6, 0x01, 0x01, 0xFF, 0x01, 0x01, 0xFF]))
        time.sleep(0.25)
        styrServer.send(bytearray([6, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00]))
        styrServer.send(bytearray([6, 0x00, 0x05, 0x14, 0x01, 0x05, 0x14]))
        time.sleep(1.30)
        styrServer.send(bytearray([6, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00]))
        self.lunge("MINI")
        return

    def lunge(self, steer="FORWARD"):

        if self.debug_mode:
            print("lunging")
            return
        match(steer):
                case "RIGHT":
                        styrServer.send(bytearray([6, 0x01, 0x00, 0x01, 0x03, 0x20]))
                        time.sleep(3.5)
                        styrServer.send(bytearray([6, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00]))
                case "LEFT":
                        styrServer.send(bytearray([6, 0x01, 0x03, 0x20, 0x01, 0x00, 0x00]))
                        time.sleep(3.5)
                        styrServer.send(bytearray([6, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00]))
                case "FORWARD":
                        styrServer.send(bytearray([6, 0x01, 0x01, 0xFF, 0x01, 0x01, 0xFF]))
                        time.sleep(0.75)
                        styrServer.send(bytearray([6, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00]))
                case "MINI":
                        print("Mini")
                        styrServer.send(bytearray([6, 0x01, 0x01, 0xFF, 0x01, 0x01, 0xFF]))
                        time.sleep(0.17)
                        styrServer.send(bytearray([6, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00]))
                case "SMALL":
                        styrServer.send(bytearray([6, 0x01, 0x01, 0xFF, 0x01, 0x01, 0xFF]))
                        time.sleep(0.08)
                        styrServer.send(bytearray([6, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00]))
                case "BAK_SMALL":
                        print("BAK_SMALL")
                        styrServer.send(bytearray([6, 0x00, 0x01, 0xFF, 0x00, 0x01, 0xFF]))
                        time.sleep(0.08)
                        styrServer.send(bytearray([6, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00]))
        return

    def dropoff(self):
        #Genomför dropooff kommando
        #TODO
        styrServer.send(bytearray([5, 0x02, 0x60, 0x01, 0xA0, 0x01, 0x80, 0x01, 0x40, 0x01, 0x38, 0x02, 0x00]))
        time.sleep(4)
        styrServer.send(bytearray([5, 0x04, 0x00, 0x02, 0x10, 0x01, 0xC0, 0x01, 0x20, 0x04, 0x00, 0x04, 0x00]))
        time.sleep(3)
        styrServer.send(bytearray([5, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x00, 0x10]))
        time.sleep(5)
        styrServer.send(bytearray([5, 0x04, 0x00, 0x02, 0x00, 0x02, 0x00, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00]))
        time.sleep(3)
        styrServer.send(bytearray([5, 0x03, 0x35, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00]))
        time.sleep(4)
        styrServer.send(bytearray([5, 0x04, 0x00, 0x02, 0x60, 0x04, 0x00, 0x01, 0x60, 0x04, 0x00, 0x04, 0x00]))
        time.sleep(3)
        styrServer.send(bytearray([5, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x02, 0x00]))
        time.sleep(3)
        styrServer.send(bytearray([5, 0x02, 0x00, 0x01, 0x01, 0x01, 0x01, 0x03, 0x00, 0x02, 0x00, 0x04, 0x00]))
        return

    # end of todo

    def direction(self, a, b):
        ax, ay = self.positions[a]
        bx, by = self.positions[b]

        dx = ax - bx
        dy = ay - by
        
        if dx > 0:
            dx = 1
        elif dx < 0:
            dx = -1

        if dy > 0:
            dy = 1
        elif dy < 0:
            dy = -1

        return (dx, dy)

    def get_turn(self, prev_node, curr_node, nxt_node):

        incoming = self.direction(prev_node, curr_node)
        outgoing = self.direction(curr_node, nxt_node)

        # rakt fram
        if incoming == outgoing:
            return "STRAIGHT"

        # tillbaka
        if incoming == (-outgoing[0], -outgoing[1]):
            return "BACK"

        # kryssprodukt
        cross = (
                incoming[0] * outgoing[1]
                - incoming[1] * outgoing[0]
        )

        if cross > 0:
            return "RIGHT"
        return "LEFT"

    # ta in en BFS-väg och översätt den till kommandon
    # path = [0, 6, 5, 8, 11]
    # commands["STRAIGHT", "LEFT", "STRAIGHT",]
    def generate_commands(self, path):

        commands = []
        print(path)
        for i in range(1, len(path) - 1):
            prev_node = path[i - 1]
            current_node = path[i]
            next_node = path[i + 1]

            turn = self.get_turn(
                prev_node,
                current_node,
                next_node
            )

            commands.append(turn)
        print("Ny command lista:", commands, " med pathet:", path)
        return commands

    def pd_regulation(self, speed_forward, Kp, Kd, dt=1):
        speed_forward = 430
        SP = 6    # 5.5 egentligen? setpoint, "mittpunkten"
        if (Kp == 0 & Kd == 0):
                Kp = 200 # 200
                Kd = 400 # 400
        #Kp = 200    # måste hitta en konstant som regulerar bra
        #Kd = 400    # måste hitta en konstant som regulerar bra
        #dt = 1      # hur ofta skickas linjedatan i s? ska vi ta hänsyn till tiden?
        #print(f"kp: {Kp}, kd: {Kd}")  
        v1, v2 = self.robot.get_line_sensor()
        #error = 5.5 - (v1 + v2) / 2
        #derr = (error - self.previous_error) / dt
        #out = Kp * error + Kd * derr
        #self.previous_error = error
        PV = (v1+v2)/2  #Process value, "uppmätta värdet", fram + bak
        e = SP - PV       #avvikelse (e = "error")
        #P-reglering
        # out = (Kp * e)
        # PD-reglering
        out = (Kp * e) + (Kd * (v2 - v1))
        
        l1, l2 = self.robot.get_bitmap()
        if v2 > 6:
                self.lean="LEFT"
        elif v2 < 6:
                self.lean="RIGHT"
        
        # out < 0 = left turn       mindre på vänster, mer höger
        # out > 0 = right turn
        left_speed = speed_forward + round(out)
        self.l_speed = left_speed
        if (left_speed > 2000):
            left_speed = 2000
        elif (left_speed < 0):
            left_speed = 0
        right_speed = speed_forward - round(out)
        self.r_speed = right_speed
        if (right_speed > 2000):
            right_speed = 2000
        elif (right_speed < 0):
            right_speed = 0
        return [left_speed, right_speed]

