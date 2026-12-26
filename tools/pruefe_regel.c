/* Laesst die Computergegner aus Halma/hmregel.goh auf dem PC gegeneinander
 * spielen und zaehlt nach, ob dabei alles stimmt.
 *      gcc -O2 -o pruefe tools/pruefe_regel.c && ./pruefe
 * Copyright 2026 Johannes Moeller, Syhra - Apache License 2.0 */
#include <stdio.h>
#include <stdlib.h>
typedef unsigned char byte; typedef unsigned short word; typedef short sword;
typedef unsigned int dword; typedef word Boolean;
#define TRUE 1
#define FALSE 0
#include "../Halma/hmregel.goh"

static void check(void) {
    word i, k, n = 0;
    for (i = 0; i < numNodes; i++) if (who[i] != NOBODY) n++;
    if (n != numPl * numSt) { puts("Figurenzahl falsch"); exit(1); }
    for (i = 0; i < numPl; i++) for (k = 0; k < numSt; k++)
        if (who[stones[i][k]] != i) { puts("Feld falsch"); exit(1); }
}
static void show(int b) {
    int x, y; for (y = 0; y < 17; y++) { for (x = 0; x < 32; x++) { word n = gridNode[y][x];
        putchar(n == NO_NODE ? ' ' : who[n] == NOBODY ? (house[n]==NOBODY?'.':'a'+house[n]) : '0' + who[n]); } puts(""); } }
int main(int argc, char **argv) {
    static const int np[] = {2,3,4,6}; int b, j, lv, g, games = argc > 1 ? atoi(argv[1]) : 200, bad = 0;
    for (b = 0; b < 2; b++) { InitBoard(b, 2); show(b); }
    for (b = 0; b < 2; b++) for (j = 0; j < 4 - b; j++) for (lv = 0; lv < 3; lv++) {
        long sum = 0, mx = 0; int stuck = 0;
        for (g = 0; g < games; g++) {
            int t, p, done = 0; sSeed = g * 7919 + 1; InitBoard(b, np[j]);
            if (!g && !lv) { for (p = 0; p < numPl; p++) { int c=0,i; for (i=0;i<numNodes;i++) c += house[i]==goalOf[p];
                if (c != numSt) { printf("Haus %d hat %d Felder\n", goalOf[p], c); return 1; } } }
            for (t = 0; t < 600 && !done; t++) for (p = 0; p < numPl && !done; p++) {
                ThinkStart(p, lv); while (!ThinkStep());
                if (thinkBest == NO_NODE) continue;
                PutStone(p, cand[thinkBest].stone, cand[thinkBest].to); check();
                if (HasWon(p)) done = 1; }
            if (!done) { if (!stuck++ && argc > 2) show(b); } else { sum += t; if (t > mx) mx = t; }
        }
        printf("Brett %d  %d Spieler  Staerke %d: im Schnitt %ld Zuege, laengstens %ld, ohne Ende %d\n",
               b, np[j], lv, sum / (games - stuck + !(games - stuck)), mx, stuck);
        bad += stuck;
    }
    /* Staerken gegeneinander, Anzug abwechselnd */
    for (b = 0; b < 2; b++) for (lv = 1; lv < 3; lv++) { int win = 0;
        for (g = 0; g < games; g++) { int t, p, done = 0; sSeed = g * 31337 + 5; InitBoard(b, 2);
            for (t = 0; t < 600 && !done; t++) for (p = 0; p < 2 && !done; p++) {
                ThinkStart(p, (p ^ (g & 1)) ? lv : lv - 1); while (!ThinkStep());
                if (thinkBest == NO_NODE) continue;
                PutStone(p, cand[thinkBest].stone, cand[thinkBest].to);
                if (HasWon(p)) { done = 1; if (p ^ (g & 1)) win++; } } }
        printf("Brett %d: Staerke %d schlaegt %d in %d von %d\n", b, lv, lv - 1, win, games); }
    /* bis zum letzten Platz weiterspielen, wie es das Programm tut */
    for (b = 0; b < 2; b++) for (j = 1; j < 4 - b; j++) { int open_ = 0, locked = 0, k;
        for (g = 0; g < games; g++) { int t, p, left = np[j]; byte out[6] = {0}; sSeed = g * 977 + 3; InitBoard(b, np[j]);
            for (t = 0; t < 900 && left > 1; t++) for (p = 0; p < numPl && left > 1; p++) {
                if (out[p]) continue;
                ThinkStart(p, g % 3); while (!ThinkStep());
                if (thinkBest == NO_NODE) continue;
                PutStone(p, cand[thinkBest].stone, cand[thinkBest].to); check();
                if (HasWon(p)) { out[p] = 1; left--; }
                for (k = 0; k < numPl; k++) if (!out[k] && IsLocked(k, out)) { out[k] = 1; left--; locked++; } }
            if (left > 1) open_++; }
        printf("Brett %d, %d Spieler bis zum letzten Platz: eingesperrt %d, ohne Ende %d\n", b, np[j], locked, open_); bad += open_; }
    return bad != 0;
}
