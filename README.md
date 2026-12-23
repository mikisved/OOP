# Traffic Simulator
Vítejte u relativně jednoduchého dopravního simulátoru. Věřím, že na internetu dokážete najít propracovanější a lepší řešení. Smyslem tohoto projektu však nebylo vytvořit high-end dopravní simulátor, ale seznámit se se základy objektivně orientovaného programování, s pythonem a naučit se pracovat s git(hubem).

Projekt se skládá z návodného README.md a ze 3 skriptů, výstupem jsou dva různé soubory.

## Požadavky
1) Projekt byl tvořen při python verzi Python *3.14.8*, doporučuji tedy alespoň tuto verzi. Kompabilita se staršími verzemi nebyla zkoušena a není zaručena.
2) Zapotřebí je stáhnou dvě knihovny pro vytvoření vizualizace:
- _imageio-ffmpeg_, verze _0.8.2_
- _matplotlib_, verze _3.11.2_
3) libovolný terminál, ze kterého lze skript(y) spustit

### Návod na instalaci knihoven
Knihovny lze nainstalovat těmito příkazy do terminálu:
- pip install imageio-ffmpeg
- pip install matplotlib

## Návod na spuštění
1) Stáhněte a uložte následující skripty do libovné složky ve vašem počítači (např. do složky "OOP v "Documents" pod vaším profilem). Otevřete ať už defaultní terminál (Win + cmd = > otevřít Command Promt), nebo termínál ve vašem vývojovém prostředí (např. VS code).
- simulation.py
- stats.py
- visualisation.py 

2) V terminálu se nyní musíte dostat ke složce. Pro uvedený příklad by příkaz vypadal takto: cd c:\Users\_jmeno uzivatele_\Documents\OOP
3) Spusťte program pomocí příkazu v temrinálu: py simulaion.py

## Popis skriptů a výstupů
### simulation.py
V tomto skriptu jsou definovány všechny nadtřídy (Vehicle, Road, Traffic_light), i jejich potřídy. Instance silnic (Road) a semaforů (Traffic_light) jsou vytvořeny uživatlem a žádné další instance těchto tříd v průběhu simulace nevznikají. Pro tvorbu instancí vozidel (Vehicle) je zde pomocná funkce _factory_, která na základě parametrů tvoří instance vozidel v průběhu simulace. Jsou zde uživatelské parametry jako krok, délka simulace, perioda tvorby vozidel nebo logické proměnné pro spouštění vizualizace a vyhodnocení statistik. Poslední část skriptu má na starost samotnou simulaci, kdy volá jednotlivé metody instancí, a zároveň vše zapisuje do CSV souboru. Nakonec dle hodnoty proměnných sám spustí zbylé skripty.

### stats.py
Skript načte data z CSV souboru a vyhodnotí statistiky jak celkové simulace, tak statistiky dle podtříd pro vozidla, resp. instancí pro semafory. Skript je pomyslně rozdělen do dvou částí. V první dojde ke čtení dat, vytvoření objektů (proměnné, slovníky, seznamy) pro výpočet/výsledky a následné zpracování dat. V druhé části dojde k samotnému vytvoření výpisu výsledků a následně zapsání výsledků do vytvořeného _stats.txt_.

#### stats.txt
Výstup skriptu _stats.py_, kde jsou vypsané statistiky. Soubor je automaticky po dokončení skriptu otevřen.

### visualisation.py
Skript pro tvorbu vizualizace. Prvotně je vytvořeno "okno" vizualizace, následně je definována funkce pro vykreslení snímku. V poslední části kódu je vždy z řádků se stejnou časovou stopou zavolána funkce pro tvorbu snímku a následně jeho přidání do tvořice mp4.

#### simulation.mp4
Výstup skriptu _visualisation.py_. Jedná se o video zobrazující průběh simulace. Video je automaticky po dokončení skriptu otevřeno.

<small>PS: v jednom ze skriptů je cizojačný "easter_egg", čistě pro potěšení autora:)</small>