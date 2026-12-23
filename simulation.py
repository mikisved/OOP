# ==========================================
# 1. IMPORTY
# ==========================================
import csv #pro práci s csv
from dataclasses import dataclass #umožňuje používt magické metody
import random #pro pseudo-náhodné generování
import visualisation #import dslšího skriptu
import stats #import dalšího skriptu

# ==========================================
# 2. TŘÍDY
# ==========================================
class Road:
    def __init__(self, length, direction=1):
        self.length = length
        self.direction = direction
        self.road_list=[]
        self.traffic_light_list=[]

    def add_vehicle(self, new_vehicle): #při vzniku vozidla ho přidá do seznamu aktivních vozidel silnice
        self.road_list.append(new_vehicle)

    def remove_vehicle(self, u): #výjezdu vozidla ze silnice ho odstraní ze seznamu aktivních vozidel silnice
        self.road_list.remove(u)

    def get_next_light(self, vehicle): #zjistí přítomnost a vzdálenost nejbližšího semaforu pro dané vozidlo, nepotřebuje totiž znát všechny semafory
        nearest_light = None
        nearest_dist = float("inf")
        for w in self.traffic_light_list:
            dist = (w.position - vehicle.x) * vehicle.direction
            if 0<dist<nearest_dist:
                nearest_light = w
                nearest_dist = dist
        return nearest_light
        
    def step(self, dt): #aktualizuje provoz na silnici
        i = 0
        vrl = self.road_list[:] #[:] vytváříí kopii, protože pak při smazání vozu dojde k posunu indexů a v ten moment se jedno vozidlo přeskočí # vrl = vehicle_road_list
        for u in vrl: 
            if i > 0:
                ahead = vrl[i-1]
            else: 
                ahead = None

            next_light = self.get_next_light(u) #zjistí polohu nejbližšíhio semaforu
            u.update(dt, ahead, next_light) #řekne vozidlu ať aktualizuje svůj stav

            if u.x > self.length or u.x < 0: #kontroluje výjezd vozidla ze silnice
                self.remove_vehicle(u)
            i+=1

class Traffic_light:
    states = ["red", "orange", "green", "orange"]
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

    def duration_for_state(self, state): #přepínač časovače semaforu dle barvy
        if state == "red":
            return self.red_duration
        if state == "orange":
            return self.orange_duration
        if state == "green":
            return self.green_duration

    def update(self,dt, vehicles): #hlídá časovač, při jeho přetečení zavolá změnu barvy
        if self.timer >= self.limit:
            self.change_state()
            self.timer = 0
            self.change = 1
        else: self.change = 0
        self.timer+=dt
    
    def change_state(self): #změní barvu semaforu dle pořadí states[], nastaví nový limit časovače
        self.state_index = (self.state_index+1) % len(self.states)
        self.state = self.states[self.state_index]
        self.limit = self.duration_for_state(self.state)

class Traffic_light_itelligent(Traffic_light): #polymorfní potomek, reaguje na přítomnost autobusu v dané vzdálenost, pozdrží zelenou nebo zkrátí červenou
    def __init__(self, position, detect_distance=80, **kwargs): #kwargs je takový koš pro zbytek parametrů, aby je nebylo potřeba 2x vypisovat
        super().__init__(position, **kwargs) #při __init__ potomka neproběhne __init__ rodiče, je potřeba přidat super()., alternativa ke zkopírování obsahu rodičovského __init__ do potomka
        self.detect_distance = detect_distance

    def is_bus_approaching(self, vehicles): #zjistí přítomnost/blízkost busu
            for v in vehicles:
                if isinstance(v, Bus): #jen když vozidlo je bus
                    dist = (self.position - v.x) * v.direction 
                    if 0 < dist <= self.detect_distance:
                        return True
            return False

    def update(self,dt, vehicles = None): #aktualizace stavu semaforu
        bus_near = self.is_bus_approaching(vehicles)
        if self.state_index == 2 and bus_near: 
            self.change = 0 #pozdrží zelenou
            self.timer += dt #aby se zbytečně neprodlužoval čas zelené i po průjezdu busu
        elif self.state_index == 0 and bus_near:
            self.change_state() #zkrátí červenou
            self.timer = 0
            self.change = 1
        else:
            super().update(dt, vehicles) #když ani jedno, zavolá rodičovský update, tedy časový cyklus. teoreticky by sem šlo přepsat časovač s rodiče


# region Vozidla #umožní "schovat" celou třídu Vehicle, pouze kosmetické, pro přehlednost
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

    def move(self, dt): #aktualizuje stav vozidla
        self.v = min(self.v+self.a*dt, self.v_max)
        self.v = max (self.v, self.v_min)
        self.x += self.v*dt*self.direction

    def vehicle_ahead_velocity(self, ahead): #zjistí maximální zrychlení, aby vozidlo nenabouralo do toho předchozího
        if ahead is None: #nic před ním nejede
            return self.a_max
        safe_gap = self.v * 2 #běžně se doporučuje rozestup alespoň 2 vteřiny  
        gap = (ahead.x - self.x) * self.direction - ahead.l
        if gap < safe_gap: #pokud je mezera mezi auty příliš malá
            return (ahead.v - self.v)/2

        return self.a_max   

    def traffic_light_velocity(self, next_light): #zjistí maximální zrychlení, aby neprojelo nelegálně semafor
        if next_light is None: #nemá pře sebou semafor
            return self.a_max

        dist = (next_light.position - self.x) * self.direction
        go_dist = self.v * next_light.orange_duration/1.5

        if next_light.state_index == 2:
            self.state = "go"
        elif (next_light.state_index != 2) and (dist <= 50): #stav aut v blízkosti nezeleného semaforu začnou brzdit
            self.state = "stop"
            if (next_light.state_index == 3) and (next_light.change == 1) and (dist < go_dist): #pro případy, že je vozidlo blízko oranžové, v realitě stav "řidič nestihne bezpečně zabrzdit"
                self.state = "go"

        if self.state == "go":
            return self.a_max
        else:
            return -(self.v**2) / (2*(dist))

    def update(self, dt, ahead, next_light): #aktualizuje stav vozidla, zjistí minimální povlené zrychlení, aby nedošlo ke kolizi
        a_free = self.a_max

        a_vehicle = self.vehicle_ahead_velocity(ahead)

        a_light = self.traffic_light_velocity(next_light)

        self.a = min(a_free, a_vehicle, a_light)

        self.move(dt)

    #region vehicle_types
class Bus(Vehicle):
    pass #potřeba pass, jinak vznikne error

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
def factory(index): #zde probíhá tvorba instancí vozidel
    
    road = random.choice(all_roads) if ran_road == True else all_roads[index % len(all_roads)] #přepínač mezi pseudo-náhodnou volbou silnice pro nové vozidlo a střídavým cyklem
    start_x = 0 if road.direction == 1 else road.length #počáteční pozice vozidla dle směru silnice
    new_vehicle_type = random.choice(vehicle_types)  if ran_veh_typ == True else vehicle_types[index % len(vehicle_types)] #přepínač mezi pseudo-náhodným generováním vozdel a pravidelným tvořícím cyklem

    first_letter = new_vehicle_type.__name__[0].upper()
    name = f"{first_letter}{index}" #vytvoří jméno instance XY, X je velké počáteční písmeno podtřídy a Y celkové pořadí vzniklého vozidla

    new_vehicle=new_vehicle_type(name=name, x=start_x, v=0, direction=road.direction)

    all_vehicles.append(new_vehicle) #přidá vozidla na celkový seznam 
    road.add_vehicle(new_vehicle)    #přidá do seznamu aktivních aut pro danou silnici

# ==========================================
# 4. NASTAVENÍ
# ==========================================
t = 0
t_max = 300 #trvání simulace
dt = 1 #krok simulace
spawn = 5 #perioda generování vozů, při vysoké hodnotě nikdy nevznikne bezpečný odstup vozidel
i=0 #typ prvního vytvořeného vozidla, pro nenáhodnou volbu typu vozidel při tvorbě instance
random.seed(42)
run_visu = True #pro automatické spuštění visualisation
run_stats = True #pro automatické spuštění stats.py
ran_road = True #pro náhodné zvolení silnice pro přizazení vozidla
ran_veh_typ = True #pro náhodnou volbu typu vozidla

# ==========================================
# 5. TVORBA SILNIC A SEMAFORŮ
# ==========================================

all_roads = [] #seznam všech silnic
road1 = Road(length=1000, direction=1)
all_roads.append(road1)
road2 = Road(length=1000, direction=-1)
all_roads.append(road2)


all_traffic_lights=[] #seznam všech semaforů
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

all_vehicles = [] #seznam všech vytvořených vozidel
vehicle_types = [Bus, Car, Motorbike, Truck]

# ==========================================
# 6. BĚH SIMULACE
# ==========================================
filename = "simulation_log.csv"
with open(filename, mode="w", newline="", encoding="utf-8") as f:
    csv_writer = csv.writer(f, delimiter=";")

    header = ["t"]
    j = 1
    for w in road1.traffic_light_list: #"dynamické" přidávání semaforových hlaviček, dle jejich počtu
        header.append(f"TL{j}_pos")
        header.append(f"TL{j}_state")
        header.append(f"TL{j}_timer")
        j += 1
    header = header + ["vehicle", "x", "v", "v_max", "a", "l", "w", "direction", "state"]
    csv_writer.writerow(header) #do csv zapíše hlavičku

    while t <= t_max:
        if t%spawn == 0: #kontrola času pro tvorbu vozidel
            i+=1
            factory(i)

        active_vehicles = road1.road_list + road2.road_list #všechna aktivní vozidla

        for w in all_traffic_lights: #updatuje stav semaforů
            w.update(dt, active_vehicles)

        for road in all_roads: #updatuje silnice
            road.step(dt)    

        lights_data = []
        for w in all_traffic_lights:
            lights_data.append(w.position)
            lights_data.append(w.state)
            lights_data.append(w.timer)

        for road in all_roads: #pro každé aktivní vozidlo na každé silnici zapíše hodnoty do csv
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

if run_stats: #zavolá funkci ve stats.py
    stats.show_stats()   

if run_visu: #zavolá funkci ve visualisation.py
    visualisation.create_video()