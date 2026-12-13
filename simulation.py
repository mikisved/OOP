#this is a first line of code for traffic simulation 
print("Simulator simulatoruje")

from dataclasses import dataclass
t = 0
t_max = 10
dt = 1

class vehicle:
    w = 2.5
    l = 12
    a = 2
    def __init__(self, name, x=0, v=0):
        self.name=name
        self.x=x
        self.v=v
        
    
class bus(vehicle):
    pass #potřeba pass, jinak error

class car(vehicle):
    l = 4

class motorbike(vehicle):
    w = 1
    l = 2

class truck(vehicle):
    a = 1

vehicle_types = [bus, car, motorbike, truck]

traffic_list=[]

def factory(index):
    new_vehicle_type=vehicle_types[index % len(vehicle_types)]
    first_letter = new_vehicle_type.__name__[0].upper()
    name = f"{first_letter}{index}"
    new_vehicle=new_vehicle_type(name=name, x=0, v=0)
    traffic_list.append(new_vehicle)

i=0

while t <= t_max:
    print("t =", t)
    if t%5 == 0:
        i+=1
        factory(i)
        
        
    for u in traffic_list:
        print(f"{u.name}=", u.x)
        u.v+=u.a*dt
        u.x+=u.v*dt
    t+=dt    


    