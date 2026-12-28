"""Editable design examples, not standard fastener tolerances."""
from math import sqrt, floor

STOCK=[('原设计','Original',4.8),('胶合板','Plywood',3),('中密度纤维板','MDF',4),
       ('亚克力','Acrylic',5),('胶合板','Plywood',6)]
SHEETS=[(457.2,304.8),(300,200),(600,400),(900,600),(1200,800)]
# name, nominal diameter, clearance hole, screw length, pocket width, pocket thickness, inset
SCREWS=[('Original',2,2.25,9.525,4.82,1.65,2),
        ('M2 × 8',2,2.25,8,4.2,1.7,1.6),
        ('M2 × 10',2,2.25,10,4.2,1.7,2),
        ('M2.5 × 10',2.5,2.75,10,5.2,2.1,1.8),
        ('M3 × 10',3,3.3,10,5.8,2.5,1.8),
        ('M3 × 12',3,3.3,12,5.8,2.5,2)]
KEYS=('diameter','hole','length','nut_width','nut_depth','inset')


def preset(j):
    return dict(zip(KEYS,SCREWS[j][1:]))


def defaults():
    return dict(stock=0, screw=0, hardware=preset(0))


def limits(cfg):
    # Part 2 is square. Part 4 has diagonal length plus a 5 mm lip.
    short,long=sorted((cfg['sheet_w'],cfg['sheet_h']))
    short-=4+cfg['kerf']
    long-=4+cfg['kerf']
    w,h=cfg['width'],cfg['height']
    hw=cfg['hardware']
    minimum=max(61,40+2*(hw['length']+.475))
    wmax=min(short,sqrt(max(0,(long-5)**2-(h/4)**2)))
    hmax=min(long,4*sqrt(max(0,(long-5)**2-w*w)))
    return minimum,floor(wmax*100)/100,floor(hmax*100)/100


def validate(cfg):
    d,hole,length,nw,nd,inset=[cfg['hardware'][k] for k in KEYS]
    t=cfg['thickness']
    if not (1<=d<hole<nw<9 and 0.5<=nd<=5 and .5<=inset<=5 and 4<=length<=16):
        raise ValueError('Check screw and pocket dimensions')
    if t-hole<.49:
        raise ValueError('Stock too thin for hole. Use thicker stock or a smaller screw.')
    if length<t+inset+nd:
        raise ValueError('Screw too short for stock and nut pocket')
    low,wm,hm=limits(cfg)
    if min(cfg['width'],cfg['height'])<low:
        raise ValueError('Box too small for this screw')
    if cfg['width']>wm or cfg['height']>hm:
        raise ValueError('Reduce dimensions or select a larger sheet')
