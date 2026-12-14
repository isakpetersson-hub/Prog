from robot import *
from ai import *


robot = Robot()
goods = [21, 20, 19,18, 0]

ai = AI(robot, goods)

path = ai.make_route()


print(path)

ai.travel(True)
#for i in range(1,len(path)-1):
    #if i == 0:
    #    print(ai.get_turn(path[0, i, i+1]))
    #else:
#    print(path[i])
#    print(ai.get_turn(path[i-1], path[i], path[i+1]))


#print(ai.get_turn(5,16,5))