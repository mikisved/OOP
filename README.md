# Traffic Simulator
Vítejte u relativně jednoduchého dopravního simulátoru. Věřím, že na internetu dokážete najít propracovanější a lepší řešení. Smyslem tohoto projektu však nebylo vytvořit high-end dopravní simulátor, ale seznámit se se základy objektivně orientovaného programování, s pythonem a naučit se pracovat s git(hubem).

Projekt se skládá z návodného README.md a ze 3 skriptů, výstupem jsou dva různé soubory.

## Obecný popis projektu
Jedná se o 1D simulaci provozu, tedy bez křižovatek. I takové scénaře ve světe existují, např. semafory na přechodu nebo světelné závory pro regulaci dopravy. Uživatel může tvořit vozidla o různých parametrech, ovlivňovat frekvenci vzniku, či zkusit řízení provozu různými semafory, jejichž parametry také lze měnit. Program následně vypočítá statistiky simulace a tyvtoří její vizualizaci. Pavdou však je, že vypovídající hodnota takto primitivní simulace je mizivá. Jak však již bylo naznačeno, v tomto případě platí "cesta je cíl".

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

Nejdříve je důležité spustit skript _simulation.py_, aby vznikl soubor csv (alternativně jej lze stáhnout z githubu). Když už csv soubor existuje, lze skripty _simulation.py_ a _visualisation.py_ spouštet samostatně z terminálu bez spuštění _simulation.py_.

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

## Prohlášení o autorství
Potvrzuji, že jsem daný projekt vyhotovil sám bez práce jiných osob. Při vytohovení bylo využito nástrojů umělé inteligence (AI), konkrétne Google Gemini, avšak v omezené míře. 
Pro skript simulation.py bylo AI použito převážně pro konzultace (kde je vhodné začít, vysvětlit určité principy, najít chybu), nebyly však převzaty kusy kódu. Proto se pro zkušené programátory některé aspekty řešení mohou jevit jako ne úplně smysluplná. Při tvorbě zbylých dvou skriptů byla součinost s AI intenziovnější, avšak stále nešlo o bezhlavé přebírání kódu. I proto byl vývoj projektu pomalejší a může se zdát jako ne přiliš obsáhlý. 

Obecně byla snada se vyhnout pokročilým funkcím, kterým já, jakožto nezkušený autor, nerozumím. V určitých případech (jako tvorba mp4) však bylo nutné sáhnout po komplexnějších řešení.

<sub>PS: ve skriptech jsou schované cizojazyčné "easter_eggy", čistě pro potěšení autora:)</sub>