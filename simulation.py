#this is a first line of code for traffic simulation 
print("Simulator simulatoruje")

from dataclasses import dataclass

t = 0
t_max = 60
dt = 1
spawn = 10 #spawn rate, perioda generování vozů, při vysokém ratu nikdy nevznikne bezpečný odstup vozidel

class Road:
    def __init__(self, length):
        self.length = length
        self.road_list=[]

    def add_vehicle(self, new_vehicle):
        self.road_list.append(new_vehicle)

    def remove_vehicle(self, u):
        self.road_list.remove(u) #remove však není z kopie, to je důležité... jinak by to nedávalo smysl

    def step(self, dt):
        #enumerate(self.road_list[:]) #alternativa k "i", ale jeste tomu tolik nerozumim, zaloha
        i=0
        for u in self.road_list[:]: #[:] vytváříí kopii, protože pak při smazání vozu dojde k posunu indexů a v ten moment se jedno vozidlo přeskočí
            print(f"{u.name} = {u.x}; {u.v}/{u.v_max:.1f}", end =", ")
            safe_gap = u.v * 2 #běžně se doporučuje rozestup alespoň 2 vteřiny
            
            if i==0:
                u.v_max=u.base_v_max
            else:
                ahead = self.road_list[i-1]
                if (safe_gap > (ahead.x - ahead.l - u.x)):
                    u.v_max = ahead.v

            u.move(dt)

            if u.x > self.length:
                self.remove_vehicle(u)
            i+=1
            
        print()

# region Vozidla
class Vehicle:
    w = 2.5 #width
    l = 12  #length
    a = 2 #acceleration
    v_max = 30 #maximum velocity
    base_v_max = 30 #pro opětovná zrychlení
    def __init__(self, name, x=0, v=0):
        self.name=name
        self.x=x
        self.v=v

    def move(self, dt):
        self.v = min(self.v+self.a*dt, self.v_max)
        self.x += self.v*dt

class Bus(Vehicle):
    pass #potřeba pass, jinak error

class Car(Vehicle):
    l = 4

class Motorbike(Vehicle):
    w = 1
    l = 2

class Truck(Vehicle):
    a = 1
#endregion

road1 = Road(length=1000)
all_roads = []
all_roads.append(road1)

vehicle_types = [Bus, Car, Motorbike, Truck]
all_vehicles = []


def factory(index):
    new_vehicle_type=vehicle_types[index % len(vehicle_types)]
    first_letter = new_vehicle_type.__name__[0].upper()
    name = f"{first_letter}{index}"
    new_vehicle=new_vehicle_type(name=name, x=0, v=0)
    all_vehicles.append(new_vehicle)
    road1.add_vehicle(new_vehicle)
    # road1.road_list.append(new_vehicle) #redundance, takto lze také přidávat prvky do seznamu, ale při větších projektech to je nepřehledné

i=2
while t <= t_max:
    print("\nt =", t)
    if t%spawn == 0:
        i+=1
        factory(i)
        
    for road in all_roads:
        road.step(dt)
    
    t+=dt    
#for u in road1.road_list:
 #   print(f"{u.name} =", u.x, end =", ")
    