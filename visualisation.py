# ==========================================
# 1. IMPORTY
# ==========================================
import csv
import os
import imageio_ffmpeg
import matplotlib.pyplot as plt
from matplotlib.animation import FFMpegWriter
from matplotlib.patches import Rectangle #aby auta mohly být čtverčky a ne kolečka

# ==========================================
# 2. VIZUALIZACE
# ==========================================
def create_video():
    # ==========================================
    # 2.1 NASTAVENÍ
    # ==========================================
    csv_file = "simulation_log.csv"
    video_file = "simulation.mp4"
    road_length = 1000
    fps = 5 
    ylim = 10 #vizuální šířka vizualizace 
    lane_width = 3 #vizuální šířka pásu

    plt.rcParams["animation.ffmpeg_path"] = imageio_ffmpeg.get_ffmpeg_exe() #cesta pro matplotlib jak najít ffmpeg.exe

    fig, ax = plt.subplots(figsize=(20, 2)) #tytvoří okno o určité velikosti(x,y)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.85, bottom=0.15) #nastavení okrajů
    mp4_writer = FFMpegWriter(fps=fps) #vytvoří "zapisovač"

    # ==========================================
    # 2.2 FUNKCE PRO VYKRESLENÍ JEDNOHO SNÍMKU
    # ==========================================
    def draw_frame(t, lights, vehicles):
        ax.clear()
        #vykreslení "silnic"
        ax.axhline(lane_width, color="grey", linewidth=2, zorder=1)
        ax.axhline(0, color="grey", linewidth=2, zorder=1)
        ax.axhline(-lane_width, color="grey", linewidth=2, zorder=1)

        for pos, state in lights: #vykreslení semaforů
            ax.scatter(pos, 0, color=state, s=50, zorder=3)

        for name, x, l, w, direction in vehicles: #vykreslení vozidel
            if direction == 1:
                ystart = -w-0.2
                xstart = x-l
                xtext = x-l/2
                ytext = -lane_width - 0.5
                va = "top"
            else: 
                ystart = 0.2
                xstart = x
                xtext = x+l /2 
                ytext = lane_width + 0.5
                va = "bottom"

            rect = Rectangle((xstart, ystart), l , w, facecolor="black", edgecolor="grey", zorder=2) #vytvoří vozidlový obdelník
            ax.add_patch(rect) #přidá obdelník do grafu
            ax.text(xtext, ytext, name, ha="center", va=va, fontsize=8) #zakreslí název vozidla

        ax.set_xlim(0, road_length)
        ax.set_ylim(-ylim,ylim)
        ax.set_yticks([])
        ax.set_title(f"t = {t:.1f} s") #nahoru vždy vypíše aktuální čas

    # ==========================================
    # 2.3 ČTENÍ CSV A UKLÁDÁNÍ DO MP4
    # ==========================================
    with mp4_writer.saving(fig, video_file, dpi=200):
        with open(csv_file, mode = "r", encoding = "utf-8") as f:
            reader = csv.DictReader(f, delimiter = ";")

            current_t = None
            lights = []
            vehicles = []

            for row in reader:
                t = float(row["t"])

                if current_t is not None and t != current_t: #zaručí, že pro jeden časový krok bude vždy jen jeden snímek, a ne pro každý řádek.
                    draw_frame(current_t, lights, vehicles)
                    mp4_writer.grab_frame()
                    vehicles = []

                if t != current_t: #pro každý nový čas načte semafory
                    current_t = t
                    lights = []
                    i = 1
                    while f"TL{i}_pos" in row:
                        pos = float(row[f"TL{i}_pos"])
                        state = row[f"TL{i}_state"]
                        lights.append([pos, state])
                        i += 1
                    
                name = row["vehicle"]
                x = float(row["x"])
                l = float(row["l"])
                w = float(row["w"])
                direction = float(row["direction"])
                vehicles.append([name, x, l, w, direction]) #seznam seznamů stavů vozidel

            if current_t is not None: #vykreslení posledního snímku
                draw_frame(current_t, lights, vehicles)
                mp4_writer.grab_frame()
        
    print("Fatto! Il video viene salvato come:", video_file)
    os.startfile(video_file)  #otevře vytvořený soubor

if __name__ == "__main__": #slouží jako pojistka že se funkce takto zavolá jen když je spuštěn přímo stats.py skrze terminál
    create_video()