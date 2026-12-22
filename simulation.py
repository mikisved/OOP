# ==========================================
# 1. IMPORTY
# ==========================================
import csv
from dataclasses import dataclass
#from datetime import datetime #pro případ, že nechceme přepisovat stále jeden csv soubor, ale vytvořit další s časovým názvem.
import visualisation

# ==========================================
# 2. TŘÍDY (model simulace)
# ==========================================
class Road:
    def __init__(self, length, direction=1):
        self.length = length
        self.direction = direction
        self.road_list=[]
        self.traffic_light_list=[]

    def add_vehicle(self, new_vehicle):
        self.road_list.append(new_vehicle)

    def remove_vehicle(self, u):
        self.road_list.remove(u) #remove však není z kopie, to je důležité... jinak by to nedávalo smysl

    def get_next_light(self, vehicle): 
        nearest_light = None
        nearest_dist = float("inf")
        for w in self.traffic_light_list:
            dist = (w.position - vehicle.x) * vehicle.direction
            if 0<dist<nearest_dist:
                nearest_light = w
                nearest_dist = dist
        return nearest_light
        
        #region sub
        """
        lights_ahead = [w for w in self.traffic_light_list if w.position > vehicle.x]
        if not lights_ahead:
            return None
        return min(lights_ahead, key=lambda w: w.position)
        """
        # endregion
    def step(self, dt):
        i = 0
        vrl = self.road_list[:]#[:] vytváříí kopii, protože pak při smazání vozu dojde k posunu indexů a v ten moment se jedno vozidlo přeskočí # vrl = vehicle_road_list
        for u in vrl: 
            if i > 0:
                ahead = vrl[i-1]
            else: 
                ahead = None

            next_light = self.get_next_light(u)
            u.update(dt, ahead, next_light)

            if u.x > self.length or u.x < 0:
                self.remove_vehicle(u)
                print(f"MAŽU {u.name}: x={u.x}, dir={u.direction}")
            i+=1
        #region
        """
        for i, u in enumerate(self.road_list[:]):
            ahead = self.road_list[i - 1] if i > 0 else None
            next_light = self.get_next_light(u)

            u.update(dt, ahead, next_light)

            if u.x > self.length:
                self.remove_vehicle(u)
        """
        #endregion

class Traffic_light:
    #timer = 0 # redundant, teoreticky by tady mohl být, ale byl by sdílený pro všechny vytvořené semafory, dokud by nevznikla instanční proměnná (která vznikne např při update... self.timer+=dt)
    states = ["red", "orange", "green", "orange"] #pokus o zmenšení počtu "self.", ale zatím to nevyšlo
    def __init__(self, position, green_duration=10, orange_duration=5, red_duration=20, initial_state="red"):
        self.position=position
        self.green_duration=green_duration
        self.orange_duration=orange_duration
        self.red_duration=red_duration

        self.state_index = self.states.index(initial_state) if initial_state in self.states else 0
        self.state = self.states[self.state_index]

        self.timer = 0
        self.change = 0
        self.limit = self.duration_for_state(self.state)

    def duration_for_state(self, state):
        if state == "red":
            return self.red_duration
        if state == "orange":
            return self.orange_duration
        if state == "green":
            return self.green_duration

    def update(self,dt, vehicles):
        if self.timer >= self.limit:
            self.change_state()
            self.timer = 0
            self.change = 1
        else: self.change = 0
        self.timer+=dt
    
    def change_state(self):
        self.state_index = (self.state_index+1) % len(self.states)
        self.state = self.states[self.state_index]
        self.limit = self.duration_for_state(self.state)
        print(f"traffic light = {self.state}".upper())

class Traffic_light_itelligent(Traffic_light):
    def __init__(self, position, detect_distance=80, **kwargs): #kwargs je takový koš pro zbytek parametrů, abych je nemusel 2x vypisovat
        super().__init__(position, **kwargs) #když zavolám init v potomkovi, tak se nezačne rodičovský... takže buďto můžu přepsat vše z rodiče, nebo tímto zahájit také rodičovský init
        self.detect_distance = detect_distance

    def is_bus_approaching(self, vehicles):
            if not vehicles:
                return False
            for v in vehicles:
                dist = (self.position - v.x) * v.direction
                if isinstance(v, Bus) and 0 < dist <= self.detect_distance: #je vehicle bus?
                    return True
            return False

    def update(self,dt, vehicles = None):
        bus_near = self.is_bus_approaching(vehicles)
        if self.state_index == 2 and bus_near: 
            self.change = 0 #pozdrží zelenou
            self.timer += dt #aby se tím zbytečně neprodlužoval čas zelené i po průjezdu busu
        elif self.state_index == 0 and bus_near:
            self.change_state() #zkrátí červenou
            self.timer = 0
            self.change = 1
        else:
            super().update(dt, vehicles) #když ani jedno, zavolá rodičovský update, tedy časový cyklus.
            #teoreticky by šlo přepsat časovač s rodiče, ale toto je pokročilejší.


# region Vozidla
class Vehicle:
    w = 2.5 #width
    l = 12  #length
    a_max = 2 / 3.6 #acceleration
    a_brake = 10 / 3.6
    a_min = 1
    v_max = 30 / 3.6 #maximum velocity
    v_min = 0
    base_v_max = 30 / 3.6 #pro opětovná zrychlení
    def __init__(self, name, x=0, v=0, direction=1):
        self.name=name
        self.x=x
        self.v=v
        self.a=self.a_max
        self.direction = direction
        self.state = "go"
        print(f"{self.direction}")

    def move(self, dt):
        self.v = min(self.v+self.a*dt, self.v_max)
        self.v = max (self.v, self.v_min)
        self.x += self.v*dt*self.direction

    def vehicle_ahead_velocity(self, ahead):
        if ahead is None:
            return self.a_max
        safe_gap = self.v * 2 #běžně se doporučuje rozestup alespoň 2 vteřiny  
        gap = (ahead.x - self.x) * self.direction - ahead.l
        #gap = ahead.x - ahead.l - self.x
        if gap < safe_gap:
            return (ahead.v - self.v)/2

        return self.a_max   

    def traffic_light_velocity(self, next_light):
        if next_light is None:
            return self.a_max

        dist = (next_light.position - self.x) * self.direction
        go_dist = self.v * next_light.orange_duration/1.5
        #go = next_light.position - self.v * next_light.orange_duration/1.5

        if next_light.state_index == 2: #or self.x < brake
            self.state = "go"
        elif (next_light.state_index != 2) and (dist <= 50):
            self.state = "stop"
            if (next_light.state_index == 3) and (next_light.change == 1) and (dist < go_dist):
                self.state = "go"

        if self.state == "go":
            return self.a_max
        else:
            return -(self.v**2) / (2*(dist))
            #(2*(next_light.position - self.x - self.v/dt) / (dt)**2)

    def update(self, dt, ahead, next_light):
        a_free = self.a_max

        a_vehicle = self.vehicle_ahead_velocity(ahead)

        a_light = self.traffic_light_velocity(next_light)

        self.a = min(a_free, a_vehicle, a_light)

        self.move(dt)

    #region vehicle_types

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
#endregion

# ==========================================
# 3. POMOCNÉ FUNKCE
# ==========================================
def factory(index):
    road = all_roads[index % len(all_roads)]
    #road = random.choice(all_roads)

    if road.direction == 1:
        start_x = 0
    else: 
        start_x = road.length
    #start_x = 0 if road.direction == 1 else road.length #alternativně

    new_vehicle_type=vehicle_types[index % len(vehicle_types)]
    #new_vehicle_type = random.choice(vehicle_types) 
    first_letter = new_vehicle_type.__name__[0].upper()
    name = f"{first_letter}{index}"

    new_vehicle=new_vehicle_type(name=name, x=start_x, v=0, direction=road.direction)
    all_vehicles.append(new_vehicle)

    road.add_vehicle(new_vehicle)
    print(road)
    
    # road1.road_list.append(new_vehicle) #redundance, takto lze také přidávat prvky do seznamu, ale při větších projektech to je nepřehledné

# ==========================================
# 4. NASTAVENÍ A BĚH SIMULACE
# ==========================================
t = 0
t_max = 150
dt = 1
spawn = 20 #spawn rate, perioda generování vozů, při vysokém ratu nikdy nevznikne bezpečný odstup vozidel
i=0 #i+1 je typ prvního vytvořeného vehicle
random.seed(42)

all_roads = []
road1 = Road(length=1000, direction=1)
all_roads.append(road1)
road2 = Road(length=1000, direction=-1)
all_roads.append(road2)


all_traffic_lights=[]
trfl1 = Traffic_light(position=200, green_duration=20, red_duration=10)
road1.traffic_light_list.append(trfl1)
road2.traffic_light_list.append(trfl1)
all_traffic_lights.append(trfl1)
trfl2 = Traffic_light_itelligent(position=500, detect_distance=100, green_duration=20, red_duration=40)
road1.traffic_light_list.append(trfl2)
road2.traffic_light_list.append(trfl2)
all_traffic_lights.append(trfl2)
trfl3 = Traffic_light_itelligent(position=800, detect_distance=20, green_duration=20, red_duration=40, initial_state = "green")
road1.traffic_light_list.append(trfl3)
road2.traffic_light_list.append(trfl3)
all_traffic_lights.append(trfl3)

all_vehicles = []
vehicle_types = [Bus, Car, Motorbike, Truck]

# ==========================================
# 5. BĚH SIMULACE
# ==========================================

#filename = f"simulation_{datetime.now().strftime('%H-%M-%S')}.csv" #viz import
filename = "simulation_log.csv"
with open(filename, mode="w", newline="", encoding="utf-8") as f:
    csv_writer = csv.writer(f, delimiter=";")

    header = ["t"]
    j = 1
    for w in road1.traffic_light_list:
        header.append(f"TL{j}_pos")
        header.append(f"TL{j}_state")
        header.append(f"TL{j}_timer")
        j += 1
    header = header + ["vehicle", "x", "v", "v_max", "a", "l", "w", "direction", "state"]
    csv_writer.writerow(header)
    #writer.writerow(["t", "light_pos", "light_state", "light_timer", "light_pos", "light_state", "light_timer", "vehicle", "x", "v", "v_max", "a", "status"])

    while t <= t_max:
        #print("\nt =", t)
        if t%spawn == 0:
            i+=1
            factory(i)

        #for ligth in all_traffic_lights:
        #    ligth.update(dt)

        active_vehicles = road1.road_list + road2.road_list

        for w in all_traffic_lights:
            w.update(dt, active_vehicles)

        for road in all_roads:
            road.step(dt)    

        lights_data = []
        for w in all_traffic_lights:
            lights_data.append(w.position)
            lights_data.append(w.state)
            lights_data.append(w.timer)

        for road in all_roads:
            for u in road.road_list:
                csv_writer.writerow([
                    round(t, 1)
                    ] + lights_data + [
                    u.name,
                    round(u.x, 1),
                    round(u.v, 1),
                    round(u.v_max, 1),
                    round(u.a, 1),
                    round(u.l, 1),
                    round(u.w, 1),
                    u.direction,
                    u.state,
                ])
        t+=dt   
                
visualisation.create_video()
#teoreticky by to šlo bez této funkce a jen dát import sem, je to jednodušší ale taky primitivnější řešení, který by do budoucna mohlo dělat nepořádky
    