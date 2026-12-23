# ==========================================
# 1. IMPORTY
# ==========================================
import csv
import os
# ==========================================
# 2. STATISTIKY
# ==========================================
def show_stats(csv_file="simulation_log.csv", txt_file="stats.txt"):
    # ==========================================
    # 2.1 POČÁTEČNÍ PODMÍNKY
    # ==========================================
    type_names = {
        "C" : "Car",
        "B" : "Bus",
        "T" : "Truck",
        "M" : "Motorbike",
    }

    total_rows = 0
    sum_v = 0
    stopped_rows = 0
    stops_total = 0

    speeds_by_type = {}
    vehicles_by_type = {}
    stops_by_type = {}

    prev_v = {}
    prev_x = {}
    lights_pos = {}
    lights_passed = {}

    t_min = None
    t_max = None

    # ==========================================
    # 2.2 ČTENÍ CSV A VÝPOČET STATISTIK
    # ==========================================
    with open(csv_file, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter=";")

        for row in reader: #pro každý řádek
            t = float(row["t"])
            name = row["vehicle"]
            x = float(row["x"])
            v = float(row["v"])
            direction = int(float(row["direction"]))
            v_type = name[0]

            if t_min is None: #jen při prvním průběhu
                t_min = t 
                i = 1
                while f"TL{i}_pos" in row: #načte jména a pozice semaforů
                    tl_name = f"TL{i}"
                    lights_pos[tl_name] = float(row[f"{tl_name}_pos"])
                    lights_passed[tl_name] = 0
                    i += 1
            t_max = t 

            total_rows += 1
            sum_v += v 

            if v <= 0.1: #auto s rychlostí <0.1 je bráno jako zastavené, pro vážený průměr času stráveného čekáním.
                stopped_rows += 1

            if v_type not in speeds_by_type: #
                speeds_by_type[v_type] = []
                vehicles_by_type[v_type] = set() #set jako seznam, ale každý prvek tak může být jenom jednou
                stops_by_type[v_type] = 0

            speeds_by_type[v_type].append(v)
            vehicles_by_type[v_type].add(name)

            if name in prev_v:
                if prev_v[name] > 0.1 and v <= 0.1: #zajištění že se zastavení započítá jen jednou a ne vícekrát při nižší rychlosti
                    stops_total += 1
                    stops_by_type[v_type] += 1
            
            if name in prev_x: 
                for tl_name, pos in lights_pos.items(): #počítá množství projetých aut daným semaforem
                    if direction == 1 and prev_x[name] <= pos < x:
                        lights_passed[tl_name] += 1
                    elif direction == -1 and prev_x[name] >= pos > x:
                        lights_passed[tl_name] += 1
            
            prev_v[name] = v
            prev_x[name] = x
    
    if total_rows == 0: #kdyby byl soubor prázdný
        lines.append("CSV soubor neobsahuje žádná data.")
        return

    # ==========================================
    # 2.3 VÝPIS VÝSLEDKŮ DO SOUBORU (TERMINÁLU)
    # ==========================================
    duration = t_max - t_min
    avg_v = sum_v / total_rows
    stopped_pct = (stopped_rows / total_rows) * 100
    total_vehicles = len(prev_x)

    lines = [] #vznikne jeden dlouhý seznam, kam se postupně ukládají jednotlivé řádky, celá zpráva je tak vlasnte v jednom seznamu
    lines.append("=" * 50)
    lines.append("STATISTIKY SIMULACE")
    lines.append("=" * 50)
    lines.append(f"Délka simulace:      {duration:.1f} s")
    lines.append(f"Celkem vozidel:      {total_vehicles}")
    lines.append(f"Průměrná rychlost:   {avg_v:.2f} m/s ({avg_v * 3.6:.1f} km/h)")
    lines.append(f"Počet zastavení:     {stops_total} ({stops_total / total_vehicles:.2f} na vozidlo)")
    lines.append(f"Čas strávený stáním: {stopped_pct:.1f} %")

    lines.append("\n--- Podle typu vozidla ---")
    for v_type in sorted(speeds_by_type.keys()): #seřadí statistiky dle typu abecedně
        label = type_names.get(v_type, v_type)
        count = len(vehicles_by_type[v_type])
        type_avg_v = sum(speeds_by_type[v_type]) / len(speeds_by_type[v_type])
        type_stops = stops_by_type[v_type]
        lines.append(
            f"{label:<10} | ks: {count:<3} | "
            f"prům. v: {type_avg_v:5.2f} m/s ({type_avg_v * 3.6:4.1f} km/h) | "
            f"zastavení: {type_stops}"
        )

    lines.append("\n--- Průjezdnost semaforů ---")
    for tl_name, pos in lights_pos.items(): #zápis statistik pro jednotlivé semafory
        passed = lights_passed[tl_name]
        per_min = (passed / duration) * 60 if duration > 0 else 0
        lines.append(f"{tl_name} (x = {pos:.0f} m): {passed} vozidel ({per_min:.1f} vozidel/min)")
    lines.append("=" * 50)

    report = "\n".join(lines) #udělá ze seznamu report
    #print("\n" + report) #pokud je žádoucí vypsat zprávu do terminálu

    with open(txt_file, mode="w", encoding="utf-8") as f:
        f.write(report) #zapíše report do txt

    print(f"Статистика збережена до: {txt_file}")
    os.startfile(txt_file) #otevře vytvořený soubor

if __name__ == "__main__": #slouží jako pojistka že se funkce takto zavolá jen když je spuštěn přímo stats.py skrze terminál
    show_stats()