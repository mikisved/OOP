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
        self.traffic_light_list=[]

    def add_vehicle(self, new_vehicle):
        self.road_list.append(new_vehicle)

    def remove_vehicle(self, u):
        self.road_list.remove(u) #remove však není z kopie, to je důležité... jinak by to nedávalo smysl

    def step(self, dt):
        #enumerate(self.road_list[:]) #alternativa k "i", ale jeste tomu tolik nerozumim, zaloha
        i=0
        for u in self.road_list[:]: #[:] vytváříí kopii, protože pak při smazání vozu dojde k posunu indexů a v ten moment se jedno vozidlo přeskočí
            print(f"{u.name} = {u.x:.1f}; {u.v:.1f}/{u.v_max:.1f}", end =", ")
            safe_gap = u.v * 2 #běžně se doporučuje rozestup alespoň 2 vteřiny
            
            if i==0:
                u.v_max=u.base_v_max
            else:
                ahead = self.road_list[i-1]
                if (safe_gap > (ahead.x - ahead.l - u.x)):
                    u.v_max = ahead.v

            for w in self.traffic_light_list:
                if w.state != "green" and w.position - 50 < u.x < w.position - 10: #lepší by byla proměnná vzdálenost, ale zase to nejde jen jednouše svázat s rychlostí (nad, pod, nad, pod...), zatím řešeno konstantou
                    if u.v >= 0:
                        #u.a = - u.a_brake
                        u.a = - (w.position - u.x )/(30)
                    else:
                        u.a = 0
                else:
                    u.a = u.a_max

            u.move(dt)

            if u.x > self.length:
                self.remove_vehicle(u)
            i+=1
            
        print()

class Traffic_light:
    #timer = 0 # redundant, teoreticky by tady mohl být, ale byl by sdílený pro všechny vytvořené semafory, dokud by nevznikla instanční proměnná (která vznikne např při update... self.timer+=dt)
    states = ["red", "orange", "green", "orange"] #pokus o zmenšení počtu "self.", ale zatím to nevyšlo
    def __init__(self, position, green_duration=10, orange_duration=4, red_duration=10, initial_state="red"):
        self.position=position
        self.green_duration=green_duration
        self.orange_duration=orange_duration
        self.red_duration=red_duration

        self.state_index = self.states.index(initial_state) if initial_state in self.states else 0
        self.state = self.states[self.state_index]

        self.timer = 0
        self.limit = self.duration_for_state(self.state)

    def duration_for_state(self, state):
        if state == "red":
            return self.red_duration
        if state == "orange":
            return self.orange_duration
        if state == "green":
            return self.green_duration

    def update(self,dt):
        if self.timer >= self.limit:
            self.change_state()
            self.timer = 0
        self.timer+=dt
    
    def change_state(self):
        self.state_index = (self.state_index+1) % len(self.states)
        self.state = self.states[self.state_index]
        self.limit = self.duration_for_state(self.state)
        print(f"traffic light = {self.state}".upper())


# region Vozidla
class Vehicle:
    w = 2.5 #width
    l = 12  #length
    a_max = 2 / 3.6 #acceleration
    a_brake = 10 / 3.6
    v_max = 30 / 3.6 #maximum velocity
    v_min = 0
    base_v_max = 30 / 3.6 #pro opětovná zrychlení
    def __init__(self, name, x=0, v=0):
        self.name=name
        self.x=x
        self.v=v

    def move(self, dt):
        self.v = min(self.v+self.a*dt, self.v_max)
        self.v = max (self.v, self.v_min)
        self.x += self.v*dt

class Bus(Vehicle):
    pass #potřeba pass, jinak error

class Car(Vehicle):
    l = 4 #toto nepřepíše délku všech Vehicle, ale pro všechny Car. Každé vytvořené Car "odkazuje" na stejnou proměnnou l, nevytvoří se instanční proměnná.

class Motorbike(Vehicle):
    w = 1
    l = 2
    a_max = 4/3.6

class Truck(Vehicle):
    a_max = 1/3.6
#endregion

road1 = Road(length=1000)
all_roads = []
all_roads.append(road1)

trfl1 = Traffic_light(position=200)
road1.traffic_light_list.append(trfl1)
all_traffic_lights=[]
all_traffic_lights.append(trfl1)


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

    for ligth in all_traffic_lights:
        ligth.update(dt)
    
    t+=dt    
#for u in road1.road_list:
 #   print(f"{u.name} =", u.x, end =", ")
    