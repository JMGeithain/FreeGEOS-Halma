##############################################################################
#
#  PROJEKT:   Halma 1.2.1 fuer FreeGEOS
#  DATEI:     halma.gp  -  Geode-Parameter fuer den GLUE-Linker
#
##############################################################################

name     halma.app
longname "Halma"

# Kennung HLMA mit eigener Hersteller-ID 16506 (Programm und Icon)
tokenchars "HLMA"
tokenid    16506

type   appl, process, single
class  HMProcessClass
appobj HMApp

heapspace 6000
stack     4000

library geos
library ui
library ansic
library sound

resource AppResource  ui-object
resource Interface    ui-object
# Das Spielfeld laeuft im UI-Thread; der Prozess-Thread spielt die Klaenge.
resource Content      ui-object
resource ICONRESOURCE ui-object
resource StringsUI    lmem read-only shared
# Farben, Holz und Figur, erzeugt von tools/make_daten.py
resource DataArt      lmem read-only shared
resource RuleCode     code read-only shared
resource PaintCode    code read-only shared
resource DrawCode     code read-only shared
resource SideCode     code read-only shared
resource LogicCode    code read-only shared
resource DatCode      code read-only shared

export HMContentClass
export HMFieldClass
