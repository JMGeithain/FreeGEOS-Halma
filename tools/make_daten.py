#!/usr/bin/env python3
"""Erzeugt Halma/hmdaten.goh: Palette, Holzmaserung, Kegelfigur und die
Mischtabellen fuer 256 und 16 Farben, dazu bilder/figuren.png zum Ansehen.
Aufruf: python3 tools/make_daten.py
Copyright 2026 Johannes Moeller, Syhra - Apache License 2.0"""
from pathlib import Path
import numpy as np
from PIL import Image

root = Path(__file__).resolve().parent.parent
rng = np.random.default_rng(16506)

# ---------------------------------------------------------------- Palette
WOOD_LV, FELT_LV, PAWN_LV = 12, 8, 16
def ramp(cols, n):
    """n Stufen durch die Stuetzfarben"""
    c = np.array(cols, float); x = np.linspace(0, len(c)-1, n); i = np.minimum(x.astype(int), len(c)-2)
    f = (x-i)[:, None]; return c[i]*(1-f)+c[i+1]*f
pal = []
woods = [  # dunkel .. mittel .. hell
    [(26,10,4),(96,48,22),(150,86,44)],          # Rahmen: Nussbaum
    [(74,40,14),(206,150,88),(250,216,160)],     # Ahorn hell
    [(60,30,10),(168,110,58),(222,170,110)],     # Ahorn dunkel
    [(80,10,8),(206,92,70),(250,160,132)],       # Haeuser: rot
    [(90,58,4),(226,178,54),(255,228,124)],      # gelb
    [(16,14,14),(98,86,78),(150,136,124)],       # schwarz
    [(12,30,80),(92,132,186),(160,196,236)],     # blau
    [(100,92,80),(224,212,190),(255,250,238)],   # weiss
    [(8,56,16),(108,158,84),(172,212,140)]]      # gruen
for w in woods: pal += list(ramp(w, WOOD_LV))
pal += list(ramp([(2,26,24),(10,66,60),(24,92,82)], FELT_LV))
pawns = [
    [(44,0,4),(150,8,12),(222,32,26),(250,96,70),(255,236,220)],
    [(84,44,0),(196,128,0),(248,196,16),(255,228,92),(255,255,232)],
    [(4,4,8),(26,26,32),(52,52,62),(104,106,122),(240,244,255)],
    [(2,8,56),(12,44,150),(30,86,222),(96,152,250),(230,244,255)],
    [(92,84,80),(168,160,152),(224,218,208),(248,246,240),(255,255,255)],
    [(0,34,8),(6,100,28),(26,158,48),(100,212,96),(232,255,220)]]
for p in pawns: pal += list(ramp(p, PAWN_LV))
pal += list(ramp([(120,70,0),(255,196,40),(255,255,200)], PAWN_LV))      # Gold
MISC = len(pal); pal += [(0,0,0),(255,255,255),(204,204,204),(255,255,204)]
pal = np.clip(np.round(np.array(pal)), 0, 255).astype(int); N = len(pal); assert N <= 256

# --------------------------------------------- Abdunkeln und Aufhellen
fak = [.86,.70,.54,.38,.24]
shade = np.zeros((8,256), int)
def near(c, lo=0, hi=N):
    return lo+int(np.argmin(((pal[lo:hi]-c)**2*[3,5,2]).sum(1)))
for g in range(8):
    for i in range(N):
        # in der eigenen Farbreihe bleiben, damit nichts bunt wird
        if i < 108: lo = i//12*12; hi = lo+12
        elif i < 116: lo, hi = 108, 116
        else: lo = 116+(i-116)//16*16; hi = min(lo+16, N)
        c = pal[i]*fak[g] if g < 5 else pal[i]+(255-pal[i])*[.16,.34,.55][g-5]
        shade[g][i] = near(c, lo, hi)

# ------------------------------------------------------- Mischtabellen
bayer = np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])
lut8 = np.zeros((16,256), int); lut4 = np.zeros((16,256), int)
ega = np.array([(0,0,0),(0,0,170),(0,170,0),(0,170,170),(170,0,0),(170,0,170),(170,85,0),(170,170,170),
       (85,85,85),(85,85,255),(85,255,85),(85,255,255),(255,85,85),(255,85,255),(255,255,85),(255,255,255)], float)
wt = np.array([.30,.59,.11])
def lin(c): return (np.asarray(c,float)/255)**2.0
pairs = [(a,b,k) for a in range(16) for b in range(a,16) for k in ((0,) if a==b else (4,8,12))]
pm = np.array([lin(ega[a])*(16-k)/16+lin(ega[b])*k/16 for a,b,k in pairs])
pc = np.array([abs(((ega[a]-ega[b])/255*wt).sum())+.25*np.abs((ega[a]-ega[b])/255).sum()/3 for a,b,k in pairs])
GROUP = [(0,6),(6,15),(6,7),(4,12,15),(6,14,15),(8,7),(9,7),(7,15),(2,10,7),(0,3),
         (0,4,12,15),(6,14,15),(0,8,7,15),(0,1,9,15),(8,7,15),(0,2,10,15),(6,14,15),range(16)]
DARK = [(0,6),(0,6),(0,6),(0,4),(0,6),(0,8),(0,1),(0,8),(0,2)]      # Schatten im Holz
for i in range(N):
    for t in range(16):
        th = (bayer.flat[t]+.5)/16
        r,g,b = [int(min(5, v/51+1-th if v/51 % 1 else v/51)) for v in pal[i]]
        lut8[t][i] = 40+36*r+6*g+b
    # nur Farben, die zur Reihe passen; sonst mischt sich etwa Rot ins Holz
    ok = GROUP[i//12 if i < 108 else 9 if i < 116 else 10+(i-116)//16 if i < 228 else 17]
    if i < 108 and i%12 < 4: ok = DARK[i//12]
    d = np.sqrt((((pm**.5)-lin(pal[i])**.5)**2*[2,4,1.6]).sum(1))+.10*pc
    d = d+np.array([0 if a in ok and b in ok else 99 for a,b,k in pairs])
    a,b,k = pairs[int(np.argmin(d))]
    for t in range(16): lut4[t][i] = b if bayer.flat[t] < k else a

# Schwarz, Weiss, Grau und Papier der Seitentafel glatt
for i,c in enumerate((0,15,7,15)): lut4[:,MISC+i] = c

# ------------------------------------------- Holz: 256 x 64, 0 .. 11
W,H = 256,64
def noise(fx, fy, seed):
    r = np.random.default_rng(seed); out = np.zeros((H,W)); y,x = np.mgrid[0:H,0:W]
    for _ in range(14):
        kx = r.integers(-fx,fx+1); ky = r.integers(-fy,fy+1)
        out += np.cos(2*np.pi*(kx*x/W+ky*y/H)+r.uniform(0,6.3))
    return out/14**.5
y,x = np.mgrid[0:H,0:W]
warp = noise(3,2,1)*2.2+noise(6,3,2)*.8
rings = np.sin(2*np.pi*(y/H*7)+warp*1.7)            # Jahresringe laengs
fine = rng.normal(size=(H,W)); k = np.ones(23)/23**.5
fine = np.real(np.fft.ifft(np.fft.fft(fine,axis=1)*np.fft.fft(k,W)[None,:],axis=1))   # Fasern
wood = 7.2+rings*.75+fine*.55+noise(2,1,3)*.45
wood = np.clip(np.round(wood+rng.uniform(-.3,.3,(H,W))), 4, 10).astype(int)

# --------------------------------------- Kegelfigur, 64 breit, 1 .. 15
SS = 4; PW,PH = 64,130
def profile():
    """Umriss der Figur: Hoehe und Halbmesser, von unten nach oben"""
    a = np.linspace(-np.pi/2,np.pi/2,160)
    foot = np.c_[.05+.05*np.sin(a), .43+.05*np.cos(a)]
    t = np.linspace(0,1,700)
    body = np.c_[.10+t*.60, .43*(1-t)**1.25*.72+.118+.012*np.cos(t*3)]
    body[:,1] = np.minimum(body[:,1], .43)
    b = np.linspace(-.95,np.pi/2,500)
    head = np.c_[.875+.225*np.sin(b), .225*np.cos(b)]
    collar = np.c_[.675+.028*np.sin(a), .150+.028*np.cos(a)]
    parts = [np.c_[np.zeros(60)+.0,np.linspace(0,.43,60)],foot,body,collar,head]
    for i,up in ((1,0),(2,.22),(3,.22),(4,.22)):        # schlanker Hals
        q = parts[i]; q[:,0] += up*np.clip((q[:,0]-.10)/.60,0,1)
    return parts
def pawn():
    w,h = PW*SS,PH*SS; zb = np.full((h,w),-9.); im = np.zeros((h,w)); s = w/1.0
    e = np.radians(20); ce,se = np.cos(e),np.sin(e)
    L = np.array([-.52,.62,.60]); L /= np.linalg.norm(L)      # von links oben vorn
    V = np.array([0,se,ce]); Hf = (L+V)/np.linalg.norm(L+V)
    ph = np.linspace(0,2*np.pi,2600)
    for part,p in enumerate(profile()):
        q = np.repeat(p,3,0) if len(p) < 100 else p
        q = np.c_[np.interp(np.linspace(0,1,1400),np.linspace(0,1,len(p)),p[:,0]),np.interp(np.linspace(0,1,1400),np.linspace(0,1,len(p)),p[:,1])]
        d = np.gradient(q,axis=0); n = np.c_[-d[:,1],d[:,0]]; n /= np.linalg.norm(n,axis=1)[:,None]+1e-9
        for (hh,r),(nh,nr) in zip(q,n):
            X = r*np.cos(ph); Z = r*np.sin(ph); nx = nr*np.cos(ph); nz = nr*np.sin(ph)
            sy = hh*ce-Z*se; dep = hh*se+Z*ce
            f = nx*L[0]+nh*L[1]+nz*L[2]; spec = np.maximum(0,nx*Hf[0]+nh*Hf[1]+nz*Hf[2])
            vis = nx*V[0]+nh*V[1]+nz*V[2]
            sh = 1.
            if part in (2,3): sh = 1-.55*np.exp(-((.92-hh)/.12)**2)      # Schatten des Kopfes
            if part == 2: sh *= 1-.25*np.exp(-((hh-.10)/.05)**2)
            c = .20+.62*np.maximum(0,f)*sh+.10*(1-np.maximum(vis,0))**2*(nx>0)+.75*spec**46*sh+.10*spec**8*sh
            px = np.clip((w/2+X*s).astype(int),0,w-1); py = np.clip((h-1-(sy+.165)*s).astype(int),0,h-1)
            o = np.argsort(dep); px,py,dep,c = px[o],py[o],dep[o],c[o]
            m = dep > zb[py,px]; zb[py[m],px[m]] = dep[m]; im[py[m],px[m]] = c[m]
    cov = (zb > -9).reshape(PH,SS,PW,SS).mean((1,3)); v = (im*(zb>-9)).reshape(PH,SS,PW,SS).mean((1,3))/np.maximum(cov,1e-6)
    return np.where(cov > .5, np.clip(np.round(1+v*13.2),1,15), 0).astype(int)
P = pawn()
rows = np.nonzero(P.any(1))[0]; P = P[rows[0]:rows[-1]+1]; PH = P.shape[0]

# ------------------------------------------------------------ Ausgabe
def hexes(v, per=20): 
    v = list(v); return ',\n'.join('    '+','.join('0x%02x'%q for q in v[i:i+per]) for i in range(0,len(v),per))
def pack(a):
    a = np.asarray(a).ravel(); return a[0::2]<<4|a[1::2]
o = ['''/***********************************************************************
 *
 *  PROJEKT:   Halma 1.0 fuer FreeGEOS
 *  DATEI:     hmdaten.goh  -  Farben, Holz und Figur
 *
 *  Erzeugt von tools/make_daten.py - nicht von Hand aendern.
 *
 ***********************************************************************/

/* Eigene Palette: Farbreihen von dunkel nach hell */
#define PAL_NUM     %d
#define C_WOOD      0           /* Holz: je %d Stufen, siehe WD_... */
#define C_FELT      108         /* Tischtuch, %d Stufen */
#define C_PAWN      116         /* Figuren: je %d Stufen, Farbe 0 .. 5 */
#define C_GOLD      212         /* Markierungen, 16 Stufen */
#define C_INK       %d         /* Schwarz, Weiss, Grau der Tafel, Papier */
#define C_SNOW      %d
#define C_GREY      %d
#define C_PAPER     %d

/* Die Figur: Bildpunkte, 4 Bit je Punkt, 0 = durchsichtig, 1 .. 15 hell */
#define MASTER_W    %d
#define MASTER_H    %d
'''%(N,WOOD_LV,FELT_LV,PAWN_LV,MISC,MISC+1,MISC+2,MISC+3,PW,PH)]
o.append('\n@start DataArt, data;\n')
for n,k,v in (('ArtPal','Rot, Gruen, Blau je Farbe',pal.ravel()),('ArtWood','Holzmaserung 256 x 64, 4 Bit: Helligkeit',pack(wood)),
            ('ArtPawn','die Figur',pack(P)),('ArtShade','je 256 Farben: fuenfmal dunkler, dreimal heller',shade.ravel()),
            ('ArtMix8','Farbe je Rasterpunkt (4 x 4) bei 256 Farben',lut8.ravel()),('ArtMix4','... und bei 16 Farben',lut4.ravel())):
    o.append('/* %s */\n@chunk byte %s[] = {\n%s\n};\n'%(k,n,hexes(v)))
o.append('@end DataArt;\n')
(root/'Halma/hmdaten.goh').write_text(''.join(o), newline='\n')

# --------------------------------------------------- Bild zum Ansehen
im = np.zeros((520,900,3),np.uint8)+30
for j,mode in enumerate((0,1,2)):
    idx = np.zeros((170,900),int)
    for i in range(9): idx[:, i*100:i*100+100] = i*12+np.tile(wood,(3,1))[:170,:100]
    idx[130:] = 108+rng.integers(3,6,(40,900))
    for c in range(7):
        a = P[::2,::2] if c%2 else P; h,w = a.shape; b = 116+c*16
        s = idx[30:30+h, 20+c*120:20+c*120+w]; s[a>0] = (b+a)[a>0]
    if mode == 0: r = pal[idx]
    else:
        yy,xx = np.mgrid[0:170,0:900]; q = (lut8 if mode==1 else lut4)[(yy&3)*4+(xx&3),idx]
        cube = np.array([ega[i] if i<16 else (0,0,0) if i<40 else ((i-40)//36*51,(i-40)//6%6*51,(i-40)%6*51) for i in range(256)])
        r = cube[q]
    im[j*173:j*173+170] = r
Image.fromarray(im).save(root/'bilder/figuren.png')
print('Farben',N,'Figur',P.shape)
