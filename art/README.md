# art/ — Aseprite-források a DMD-képekhez

Itt vannak a kézzel rajzolt képek forrásai (`.aseprite`). Ezek verziózott forrásfájlok, nem
build-termékek. A játék képeit egy paranccsal lehet belőlük az `images/` mappába írni (lásd
lent: **Export**). Az első adag a mode_7 / mode_9 „shot made” animációhoz készült, a storyboard
szerint (https://claude.ai/artifact/LLaferDYhsXJJW69VDisqu, privát oldal).

## Az első indítás előtt (Aseprite 1.3)

- **Paletta:** minden fájlban be van állítva. Új fájlhoz: a paletta panel ☰ menüje →
  *Load Palette* → `art/palette/wows_dmd.gpl`. 2026-12-28 óta ez a **panelre szabott paletta**
  (lásd lent: **Színek a valódi panelen**). A 0. szín az átlátszó, utána szürkék, tenger, acélkék,
  tűz, sárgaréz, zöldek, cián és kék, mindegyik sötéttől világosig. A régi, monitorra készült
  paletta a `wows_dmd_v1_monitor.gpl`; ne használd. Ha új szín kell, szólj: a szabály miatt
  nem minden szín látszik külön a panelen.
- **Pixel-perfect ceruza:** a ceruza eszköz felső sávján a *Pixel-perfect* jelölőnégyzet. Ezzel
  a vonalakban nem lesznek dupla pixelek.
- **Onion skin:** az idővonal gombja (vagy F3). Halványan mutatja az előző és a következő
  képkockát, így könnyebb a mozgást folyamatosan rajzolni.
- **Élsimítás nincs:** csak ceruzával és vödörrel rajzolj; ecset- és elmosó eszközöket ne
  használj, mert azok köztes színeket csinálnak.

## A szabályok

1. **Egy réteg = egy kép, és a réteg neve a kép neve.** Kisbetű, szám és `_` lehet benne
   (`^[a-z0-9_]+$`), és az egész projektben egyedinek kell lennie (pl. `m9_breech_block_open`).
   Átnevezni a rétegre duplán kattintva lehet.
2. **A `ref` réteg csak vázlat.** Ez a storyboard helykitöltő képe, zárolt és félig áttetsző.
   Mutatja, hova és mekkorát kell rajzolni. Nem exportálódik. Ugyanígy nem exportálódik
   egyetlen `ref`- vagy `_`-kezdetű réteg sem, ezeket segédrétegnek használhatod.
3. **A rejtett rétegek is exportálódnak.** Az alternatív állapotok (zárt fedél, felemelt cső,
   égő lámpa) rejtett rétegek, hogy rajzolás közben ne takarják egymást. A szem ikonnal
   kapcsolhatod őket.
4. **A jelenet darabjai a teljes 128×32-es vásznon vannak, a végleges helyükön.** Például a
   csövet, a fedelet és a lámpát ugyanazon a vásznon, egymáshoz igazítva rajzolod meg.
   Godot mindet a (0,0) pontra teszi, így a helyük pontosan az lesz, amit itt látsz. Ami
   mozog, azt a mozgás végpontjában rajzold. A mozgást (becsúszás, emelkedés) Godot csinálja.
   Kivétel a több jelenetben használt figura (célhajó, lövedék), annak szoros vászna van.
5. **Egy fájl = egy idővonal.** Az animált réteg minden képkockája egyforma hosszú legyen: ez
   adja az FPS-t (100 ms = 10 FPS, 40 ms = 25 FPS). A képkocka hosszát a képkocka számára
   duplán kattintva lehet beállítani. Egy réteg, amely minden képkockán ugyanaz, egyetlen
   PNG-ként exportálódik. Ha egy elemnek más hosszú animációja van, kapjon külön fájlt.
6. **Átlátszó háttér.** A slide-ok háttere úgyis fekete. Ahol egy elemnek takarnia kell azt,
   ami mögötte van, oda rajzolj tényleges feketét (a paletta 1. színe).
7. **Ne rajzold meg** azt, amit Godot csinál: villanás, rázás, szikra, sebességcsík, röppálya,
   szöveg, felpörgő érték. A robbanást, a vízoszlopot, a csobbanást és a torkolattüzet Claude
   generálja le egy első változatban, és azt átrajzolhatod.

## Színek a valódi panelen

A gép kijelzője egy színes LED-panel (PIN2DMD), és a színeket egészen másként mutatja, mint
a monitor. Az MPF minden színt egy gammatáblán vezet át, és a panel kb. 64 fényerő-fokozatot
tud. Amit a monitoron látsz, az **nem** az, amit a gépen fogsz látni. A palettát 2026-12-28-án
a panelen, szemre mértük be (`tools/dmd_calibration`, a játékablakban F5–F9):

1. **Csak a paletta színeit használd.** Minden színcsaládban a szomszédos színek a panelen kb.
   kétszeres fényerő-különbséggel követik egymást, ezért ott külön látszanak. Egy saját,
   „köztes” szín a panelen a szomszédjával összeolvad.
2. **Fekete háttér.** Nagy világos vagy közepes felület (nappali ég, köd) a panelen nem
   működik: minden belesimul. A nappali jeleneteket ezért kerüljük: alkony, éjszaka, fekete ég.
3. **A sötét szürkék szinte feketék.** A „grey near-black” (2.) alig világít, és minden ennél
   sötétebb árnyalat fekete. Részlet sose legyen két ilyen sötét szín között.
4. **A tárgy és a háttér között legalább két palettalépés legyen**, vagy egy fekete körvonal.
   Fényes élek, csúcsfények: fehér. A „grey light” és a fehér egymás mellett még megkülönböztethető,
   a köztük lévő árnyalatok már nem.
5. **Részletet színnel válassz el**, ne két közeli szürkével: lámpa, sárgaréz, piros jelölés.
6. **Narancs és sárga:** csak a palettáéi. Ha a második csatorna (pl. a narancs zöldje) gyenge,
   a panelen sima piros lesz belőle.
7. **Ellenőrzés a gépen:** ha valami fontos, nézd meg a panelen. A vpin-felvételek és a
   képernyőképek csak a formát mutatják, a kontrasztot nem.

## A fájlok

Mindegyikben vázlat van (a storyboard helykitöltő formái); ezeket kell átrajzolni vagy kidolgozni.

| Fájl | Rétegek (= képek) | Mit kell rajzolni |
| --- | --- | --- |
| `enemy_ship` (104×22) | `enemy_ship`, `enemy_ship_left`, `enemy_ship_right` (rejtett) | A közös célhajó oldalnézetben (a cons_7_end hajója a kiindulás). A két fele a mode_7 kettétöréséhez kell, a törésnél rajzolj szaggatott, sérült élt. |
| `m7_run` (128×32, 13 kocka, 10 FPS) | `m7_run` | A cons_7_end befejezése: 3 nyomvonal fut a hajó felé. |
| `m7_tube_side` | `m7_tube`, `m7_tube_hatch_open`, `m7_tube_hatch_closed`, `m7_tube_light_on` | Torpedócső oldalnézetben, a fedél két állapota, a kész lámpa. A torpedó a meglévő `cons_7_torp`. |
| `m7_own_hull` | `m7_own_hull` | A saját hajó oldalának részlete az indításhoz (a torpedók innen csobbannak a vízbe). |
| `m9_breech` | `m9_breech`, `m9_rammer`, `m9_breech_block_open`, `m9_breech_block_closed`, `m9_breech_light_on` | A zár metszete: ház, töltőtálca, töltőlánc, zárblokk nyitva és zárva, lámpa. |
| `m9_shell` (22×7) | `m9_shell` | A lövedék oldalnézetben (a töltésnél és a röppályán is ez látszik). |
| `m9_turret_top` | `m9_turret_top`, `m9_turret_shell_1..3` | Hármas torony felülnézetben, a torpedóvetővel azonos elrendezésben; a lövedék a csövön belül, csövenként. |
| `m9_turret_side` | `m9_turret_side`, `m9_barrels_low`, `m9_barrels_mid`, `m9_barrels_high` | A saját torony oldalról, a csövek 3 emelési állásban. |

## Export

A projekt mappájából, az MPF venv pythonjával:

```powershell
E:\MPF\wows\venv\mpf\Scripts\python.exe tools\art\export_art.py              # minden fájl
E:\MPF\wows\venv\mpf\Scripts\python.exe tools\art\export_art.py m9_breech    # csak ez
```

- Minden réteg egy kép az `images/` mappában: egy képkocka esetén `<réteg>.png`, animáció
  esetén `<réteg>_spritesheet.png` (vízszintes csík) és `<réteg>.gif`. A projekt a kettő
  szélességéből számolja a képkockák számát.
- A szkript csak a saját maga írta képeket írja felül (`art/exported.txt`). Ha egy réteg neve
  egy már meglévő, kézzel készült képével ütközik, hibát ír, és a réteget át kell nevezni.
- Godot az új képeket akkor importálja, amikor a szerkesztő ablaka fókuszt kap.
- Próbaexport máshová: `... export_art.py --images <mappa>`.
