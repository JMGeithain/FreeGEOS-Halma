# Halma für FreeGEOS

Das alte Brettspiel um den kürzesten Weg ins gegenüberliegende Haus: auf dem
Sternbrett für 2, 3, 4 oder 6 Spieler, auf dem quadratischen Brett für 2 bis 4.
Jeden Platz kann auch der Computer besetzen, in drei Stärken. Die Figuren hüpfen
federnd von Feld zu Feld, schauen zu, wer gerade zieht, und freuen sich, wenn
sie zu Hause sind.

![Halma in FreeGEOS](bilder/halma.gif)

| Stern, 64K Farben | Quadrat |
|---|---|
| ![Stern](bilder/stern.png) | ![Quadrat](bilder/quadrat.png) |

## Installation

`fertig/halma.geo` in den Ordner `WORLD` kopieren und **Halma** öffnen.
`halmaec.geo` ist die Fehlerprüf-Version.

`fertig/HALMAH.000` (»Halma Hilfe«) in den Ordner `USERDATA\HELP` kopieren. Die
Hilfe öffnet sich mit F1 oder dem Fragezeichen in der Titelleiste.

## Bedienung

| Eingabe | Wirkung |
|---|---|
| Klick auf eine Figur | auswählen; goldene Ringe zeigen die Ziele |
| Klick auf einen Ring | dorthin ziehen |
| Tabulator | nächste Figur, die ziehen kann |
| Pfeile, Leertaste, Eingabe | Zeiger bewegen, wählen, ziehen |
| H | Tipp; Eingabe führt ihn aus |
| Z, Rücktaste | Zug zurücknehmen |
| N, F2 | neues Spiel: Brett, Mitspieler, Stärke |
| R, G, T, V | Rekorde, Gesichter, Töne, volle Fenstergröße |

Ein angefangenes Spiel wird beim Beenden gesichert und beim nächsten Start
fortgesetzt. Spielstand, Rekorde und Mitspieler stehen in `USERDATA\HALMA.DAT`, die Optionen in `GEOS.INI` unter `[Halma]`.

## Regeln

- Ein Schritt auf ein freies Nachbarfeld, oder Sprünge über Figuren (eigene und
  fremde) auf das freie Feld dahinter, so oft es geht. Niemand wird geschlagen.
- Wer im Zielhaus ist, darf darin rücken, es aber nicht verlassen.
- Fertig ist, wessen Zielhaus voll ist. Stehen dort noch fremde Figuren, genügt
  es, wenn mehr als die Hälfte eigene sind.
- Wer von fertigen Figuren endgültig eingesperrt ist, bekommt den nächsten Platz.

## Quelltext

| Datei | Inhalt |
|---|---|
| `halma.goc` | Klassen, Menüs, Dialoge, Zustand, Nachrichten – **hier anfangen** |
| `hmregel.goh` | Bretter, erlaubte Züge, Computergegner |
| `hmlogik.goh` | Spielablauf, Bewegung der Figuren, Eingaben |
| `hmbild.goh` | das Brett und was sich darauf geändert hat |
| `hmtafel.goh` | Seitentafel und Tafel |
| `hmmal.goh`, `hmasm.h` | Bilder im Speicher zusammensetzen |
| `hmton.goh` | Klänge |
| `hmdaten.goh` | Farben, Holz, Figur; erzeugt von `tools/make_daten.py` |
| `hmicon.goh` | Programmsymbol; erzeugt von `tools/make_icon.py` |
| `datei.goh` | Datenblöcke in `USERDATA\HALMA.DAT`; in mehreren Programmen gleich |

Es gibt nur eine einzige Figur als Vorlage. Das Programm verkleinert sie auf die
Größe des Bretts, staucht und streckt sie und färbt sie ein. Darum passt jede
Fenstergröße. Ab 64K Farben zeichnet GEOS mit einer eigenen Palette aus 232
Farben, sonst wird auf 256 oder 16 Farben gerastert. Schrift ist die
Systemschrift.

Alle Texte liegen in Ressourcen und lassen sich im ResEdit übersetzen. Kennung
`HLMA`, Hersteller-ID 16506.

## Bauen

```
copy Halma %LOCAL_ROOT%\Appl\Halma
cd %LOCAL_ROOT%\Appl\Halma
mkmf
pmake depend
pmake halmaec.geo
pmake halma.geo
```

## Geprüft

FreeGEOS CI-latest (Dezember 2026) unter DOSBox: 1024 x 768 mit 64K und 256
Farben, 1280 x 1024 mit 256 Farben, VGA mit 16 Farben. Auf dem Fehlerprüf-Kernel
lief eine ganze Partie mit sechs Computern durch. `tools/pruefe_regel.c` lässt
die Computergegner auf dem PC gegeneinander spielen.

## Änderungen

- 1.2.1: Echte Hilfe mit elf Themen und Verweisen, erzeugt von `tools/hilfe.py` aus
  `hilfe/halma.txt`. F1 öffnet sie über die Oberfläche wie das Fragezeichen. Info-Fenster
  ergänzt: „Programmiert mit Hilfe von KI (Muse, ChatGPT und Claude)“.
  Im Logo fehlte die Endemarke `GSEndString()`; dadurch konnten beim Öffnen des
  Info-Fensters schwarze Streifen auf dem Bildschirm bleiben. Behoben.
- 1.2: Der Rekord zählt nur noch die eigenen Züge. Bisher war es einer zu viel, wenn
  ein anderer angefangen hatte. Angefangene Partien aus 1.0 und 1.1 gehen weiter.
- 1.1: Spielstand, Rekorde und Mitspieler stehen nicht mehr in der `GEOS.INI`, sondern in `USERDATA\HALMA.DAT`. Die
  `GEOS.INI` darf höchstens 25 000 Bytes groß werden, sonst startet FreeGEOS nicht.
  Alte Einträge ziehen beim ersten Start von selbst um.

2026 © Johannes Möller, Syhra – Apache-Lizenz 2.0

Programmiert mit Hilfe von KI (Muse, ChatGPT und Claude)
