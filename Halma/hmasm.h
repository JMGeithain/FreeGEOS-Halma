/***********************************************************************
 *
 *  PROJEKT:   Halma 1.2.1 fuer FreeGEOS
 *  DATEI:     hmasm.h  -  kleine Assembler-Funktionen fuer Watcom
 *
 *  In diesen Schleifen steckt fast die ganze Rechenzeit beim
 *  Zusammensetzen der Bilder.
 *
 ***********************************************************************/

/* n Bytes ab d mit v fuellen; pair = v * 0x101 */
/* Pixel-Schleifen in Assembler, weil sie je Bild viele
 * tausend Punkte anfassen: FillPair fuellt mit einem
 * Farbpaar, erst wortweise, dann das letzte Byte. */
extern void FillPair(byte *d, word pair, word n);
#pragma aux FillPair =          \
    "shr cx,1"                  \
    "rep stosw"                 \
    "adc cx,cx"                 \
    "rep stosb"                 \
    parm [es di] [ax] [cx]      \
    modify exact [cx di];

/* Holz: n Punkte ab d aus der 256 Bytes langen Zeile tex, ab Spalte x;
 * am Ende der Zeile geht es vorn weiter. base = erste Farbe der Reihe.
 * n muss groesser als 0 sein. */
/* WoodRun: Holzzeile aus der Textur lesen, Basis-
 * farbe dazuzaehlen, in die Leinwand schreiben. bl
 * laeuft in der Textur rund, bh bleibt die Zeile. */
extern void WoodRun(byte *d, const byte *tex, word x, byte base, word n);
#pragma aux WoodRun =           \
    "push ds"                   \
    "mov ds,dx"                 \
    "xor bh,bh"                 \
    "again: mov al,[bx+si]"     \
    "add al,ah"                 \
    "stosb"                     \
    "inc bl"                    \
    "dec cx"                    \
    "jnz again"                 \
    "pop ds"                    \
    parm [es di] [dx si] [bx] [ah] [cx] \
    modify exact [al bx cx di];

/* n Punkte ab d durch die Tabelle tab (256 Bytes) ersetzen, n > 0 */
/* MapRun: jeden Punkt durch eine Tabelle ersetzen,
 * fuer Abdunkeln, Aufhellen und Farbraster. xlatb
 * macht das in einem Befehl je Punkt. */
extern void MapRun(byte *d, const byte *tab, word n);
#pragma aux MapRun =            \
    "push ds"                   \
    "mov ds,dx"                 \
    "again: mov al,es:[di]"     \
    "xlatb"                     \
    "stosb"                     \
    "dec cx"                    \
    "jnz again"                 \
    "pop ds"                    \
    parm [es di] [dx bx] [cx]   \
    modify exact [al cx di];

/* n Vierergruppen ab d mit vier Tabellen umrechnen, die ab tab
 * hintereinander liegen: fuer das Raster aus 4 x 4 Punkten */
extern void MixRun(byte *d, const byte *tab, word n);
#pragma aux MixRun =            \
    "push ds"                   \
    "mov ds,dx"                 \
    "again: mov al,es:[di]"     \
    "xlatb"                     \
    "stosb"                     \
    "inc bh"                    \
    "mov al,es:[di]"            \
    "xlatb"                     \
    "stosb"                     \
    "inc bh"                    \
    "mov al,es:[di]"            \
    "xlatb"                     \
    "stosb"                     \
    "inc bh"                    \
    "mov al,es:[di]"            \
    "xlatb"                     \
    "stosb"                     \
    "sub bh,3"                  \
    "dec cx"                    \
    "jnz again"                 \
    "pop ds"                    \
    parm [es di] [dx bx] [cx]   \
    modify exact [al cx di];
