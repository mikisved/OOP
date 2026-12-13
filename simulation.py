#this is a first line of code for traffic simulation 
print("Simulator simulatoruje")

from collections import namedtuple
from dataclasses import dataclass
t = 0
t_max = 10
dt = 1

att = namedtuple('attributes', ['w', 'l', 'a'])

class vehicle:
    
    veh         = att (2.5, 12, 2)

    bus         = att (2.5  , 12,   2)
    car         = att (2.5  , 4,    2)
    #motorbike   = att (1    , 2,    4)
    truck       = att (2.5  , 12,   1)

class vehicle_type:
    
    class bus(vehicle):
        def __init__ ()


@dataclass
class kin:
    x: float
    v: float

class factory():
    def __init__(self, )

i=0
traffic[]

while t <= t_max:
    print("t =", t)
    if t%5 == 0:
        i+=1
        u = factory(i)
        traffic.append(u)

    for u in traffic:
        print(f"x_{u}=", u.x)
        u.v+=u.a*dt
        u.x+=u.v*dt
    t+=dt    
    