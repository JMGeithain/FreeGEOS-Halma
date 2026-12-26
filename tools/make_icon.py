#!/usr/bin/env python3
"""Programmsymbol von Halma: drei Figuren (rot, gelb, blau) auf Holz.

Erzeugt Halma/hmicon.goh (64x40, 48x30, 32x20, 15x15 - 4 Bit mit Maske),
icon/halma-64x40.pcx zum Nachbearbeiten im Icon-Editor und icon/vorschau.png.
Aufruf: python3 tools/make_icon.py
Copyright 2026 Johannes Moeller, Syhra - Apache License 2.0"""
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np

EGA = [(0,0,0),(0,0,170),(0,170,0),(0,170,170),(170,0,0),(170,0,170),(170,85,0),(170,170,170),
       (85,85,85),(85,85,255),(85,255,85),(85,255,255),(255,85,85),(255,85,255),(255,255,85),(255,255,255)]
S = 8                                           # Ueberabtastung

def pawn(p, x, base, h, col):
    """Figur: x = Mitte, base = Fuss, h = Hoehe; col = Farbe, Schatten, Licht"""
    w = h*.62; d = ImageDraw.Draw(p); s = S; o = max(.9, h/34)
    def shape(g, c):
        d.ellipse([(x-w/2-g)*s,(base-h*.20-g)*s,(x+w/2+g)*s,(base+g)*s], fill=c)
        d.polygon([((x-w*.46-g)*s,(base-h*.12)*s),((x-w*.13-g)*s,(base-h*.66)*s),
                   ((x+w*.13+g)*s,(base-h*.66)*s),((x+w*.46+g)*s,(base-h*.12)*s)], fill=c)
        r = h*.18; cy = base-h+r
        d.ellipse([(x-r-g)*s,(cy-r-g)*s,(x+r+g)*s,(cy+r+g)*s], fill=c)
    shape(o, 0); shape(0, col[0])
    d.polygon([((x+w*.10)*s,(base-h*.10)*s),((x+w*.05)*s,(base-h*.62)*s),((x+w*.13)*s,(base-h*.62)*s),((x+w*.46)*s,(base-h*.12)*s)], fill=col[1])
    d.polygon([((x-w*.30)*s,(base-h*.12)*s),((x-w*.09)*s,(base-h*.60)*s),((x-w*.02)*s,(base-h*.60)*s),((x-w*.12)*s,(base-h*.12)*s)], fill=col[2])
    r = h*.055; d.ellipse([(x-h*.08-r)*s,(base-h*.88-r)*s,(x-h*.08+r)*s,(base-h*.88+r)*s], fill=15)
    e = h*.034                                  # Augen
    if h > 17:
        for k in (-1,1): d.ellipse([(x+k*h*.065-e)*s,(base-h*.80-e)*s,(x+k*h*.065+e)*s,(base-h*.80+e*1.6)*s], fill=0)

def small(p, w, h):
    """auf Zielgroesse: haeufigste Farbe je Punkt, 255 = durchsichtig"""
    a = np.array(p).reshape(h,S,w,S).transpose(0,2,1,3).reshape(h,w,S*S); out = np.zeros((h,w),int)
    for y in range(h):
        for x in range(w):
            v,c = np.unique(a[y,x],return_counts=True); out[y,x] = v[np.argmax(c)]
    return np.where(out == 255, -1, out)

RED,YEL,BLU = (12,4,15),(14,6,15),(9,1,11)
def icon(w, h):
    p = Image.new('L', (w*S,h*S), 255)
    if w == 15:                                 # Werkzeug: nur eine Figur
        pawn(p, 7.3, 14, 13, RED); return small(p, w, h)
    f = h/40; d = ImageDraw.Draw(p)
    board = [(8,39),(16,25),(49,25),(57,39)]    # ein Stueck Brett
    d.polygon([(x*f*S,y*f*S) for x,y in board], fill=0)
    d.polygon([(x*f*S,y*f*S) for x,y in [(10,38),(17.2,26),(47.8,26),(55,38)]], fill=6)
    for x,y in ((21,29),(32.5,29),(44,29)): d.ellipse([(x-2.4)*f*S,(y-1.3)*f*S,(x+2.4)*f*S,(y+1.3)*f*S], fill=0)
    pawn(p, 21*f, 32*f, 27*f, YEL); pawn(p, 44*f, 32*f, 27*f, BLU); pawn(p, 32.5*f, 38*f, 35*f, RED)
    return small(p, w, h)

def raw(p):
    """unkomprimiertes 4-Bit-Bitmap mit Maske, je Zeile Maske und Punkte"""
    out = []; h, w = p.shape
    for r in p:
        out += [int(''.join('1' if v >= 0 else '0' for v in r[x:x+8]).ljust(8,'0'),2) for x in range(0,w,8)]
        v = [max(int(q),0) for q in r]+[0]*(w&1); out += [v[i]<<4|v[i+1] for i in range(0,len(v),2)]
    return out

root = Path(__file__).resolve().parent.parent
out = ['/* Erzeugt von tools/make_icon.py - Halma-Symbol (drei Figuren) */\n\n']; pics = []
for name,size,style,w,h in (('HMLargeIconMoniker','large','icon',64,40),('HMSmallIconMoniker','standard','icon',48,30),
                            ('HMTinyIconMoniker','tiny','icon',32,20),('HMMiniIconMoniker','tiny','tool',15,15)):
    p = icon(w,h); pics.append(p); d = raw(p)
    out.append('@visMoniker %s = {\n    size = %s;\n    style = %s;\n    aspectRatio = normal;\n    color = color4;\n'
               '    cachedSize = %d, %d;\n    gstring {\n\tGSDrawBitmapAtCP(%d),\n\tBitmap(%d, %d, BMC_UNCOMPACTED, (BMF_4BIT | BMT_MASK)),\n'
               '%s,\n\tGSEndString()\n    }\n}\n\n'%(name,size,style,w,h,len(d)+6,w,h,
               ',\n'.join('\t\t'+', '.join('0x%02x'%v for v in d[i:i+16]) for i in range(0,len(d),16))))
(root/'Halma/hmicon.goh').write_text(''.join(out), newline='\n')
im = Image.fromarray(np.where(pics[0] < 0, 15, pics[0]).astype(np.uint8), 'P'); im.putpalette(sum(map(list,EGA),[])+[0]*720)
im.save(root/'icon/halma-64x40.pcx')
sheet = Image.new('RGB',(840,176),(170,170,170)); x = 8
for p in pics:
    a = np.array(EGA,np.uint8)[np.maximum(p,0)]; a[p < 0] = 170
    i = Image.fromarray(a).resize((p.shape[1]*4,p.shape[0]*4),0); sheet.paste(i,(x,8)); x += i.width+20
sheet.crop((0,0,x,176)).save(root/'icon/vorschau.png')
