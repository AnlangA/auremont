"""Rosebank. A shared orchard, oven and open-air bread counter."""
from atelier import *
import garden


def oven():
    block(0,0,4.6,4.2)
    box(0,0,.55,4.56,4.12,1.16,'fieldstone')
    arch(0,-2.08,.09,1.89,.98,.05,'timber')
    trim(0,-2.102,.09,1.89,.98,.15,.12,'ashlar')
    for j in range(3):
        for i in range(8-j):
            beam((.234*(i-3.5+.5*j),-2.21,.205+j*.213),
                 (.234*(i-3.5+.5*j),-1.75,.205+j*.213),.11,'bark')
    box(0,-.22,1.199,4.94,4.82,.18,'ashlar')
    arch(0,0,1.25,4.03,2.35,3.84,'oldbrick')
    arch(0,-1.99,1.29,1.98,1.39,.18,'iron')
    trim(0,-2.04,1.29,1.98,1.39,.36,.25,'fieldstone')
    for i in range(11):
        a=pi*i/11+.011
        b=pi*(i+1)/11-.011
        solid([(r*cos(t),1.69+r*sin(t)) for r,t in
               ((1,a),(1,b),(1.29,b),(1.29,a))],-2.275,-2.19,'light' if i==5 else 'stone')
    for i in range(11):
        x=(i-5)*.151
        cyl(x,-2.14,1.39,.114,.24,'glow',6,.024)
        beam((x,-2.124,1.42),(x+.081,-2.12,1.66+.24*sin(i*2)),.077,'glow',5,.001)
    for side in (-1,1):
        for h in (1.36,1.52):
            beam((side*.91,-2.25,h),(-side*.28,-2.25,h+.147),.068,'bark')
    box(.0,.76,4.66,.98,1.12,3.62,'oldbrick')
    for h in (5.9,6.4):
        box(0,.76,h,1.27,1.35,.19,'ashlar')
    for s in (-1,1):
        cyl(.283*s,.76,6.79,.219,.66,'tile',10,.187)
        cyl(.283*s,.76,7.12,.25,.13,'tile',10)
        cyl(.283*s,.76,7.19,.164,.017,'iron',10)
        solid([(0,5.67),(s*3.9,3.11),(s*3.9,3.28),(0,5.84)],-3.35,3.35,'tile')
        box(s*3.82,0,3.14,.23,6.94,.26,'timber')
        for y in (-2.74,2.74):
            x=s*3.34
            block(x,y,.55,.55)
            box(x,y,.32,.64,.64,.69,'stone')
            box(x,y,1.97,.33,.33,2.94,'timber')
            for h in (.74,2.81,3.31):
                box(x,y,h,.38,.38,.113,'iron')
            bar((x,y,2.48),(x-s*.91,y,3.42),.191,.22,'oak')
            bar((s*3.86,y,3.03),(0,y,5.59),.22,.31,'oak')
        lantern(s*2.36,-2.74,2.94)
    for y in (-2.74,2.74):
        box(0,y,3.43,7.12,.33,.19,'timber')
    beam((0,-3.44,5.84),(0,3.44,5.84),.123,'tile',10)


def table(x,y):
    with frame(x,y):
        block(0,0,2.45,.96)
        for s in (-1,1):
            for t in (-1,1):
                bar((s*.95,t*.408,0),(s*.95,-t*.34,.89),.092,.114,'oak')
        box(0,0,.9,2.55,.99,.095,'oak')
        box(.46,0,.957,1.42,.98,.021,'linen')
        for i in range(4):
            for j in (-1,1):
                u=.027+.322*i
                ball(u,.218*j,1.06,.145,.185,.111,'pine',8)
                for v in (-.061,.061):
                    beam((u-.07,.218*j+v,1.149),(u+.07,.218*j+v+.028,1.149),.012,'linen',4)
        beam((-1.169,.284,1.),(-.541,-.329,1.),.042,'pine')
        beam((-1.067,.184,1.),(-.64,-.232,1.),.093,'pine',8)


def roses(rng,x,y):
    with frame(x,y):
        block(0,0,9.6,1.02)
        box(0,0,.135,9.6,1.127,.301,'fieldstone')
        box(0,0,.48,9.37,.87,.54,'hedge')
        for i in range(37):
            u=i*.244-4.435
            for s in (-1,1):
                for k in range(3):
                    garden._spray((u,s*.245,.54),s*pi/2+k-.95,
                                  rng.uniform(.42,1.4),rng.uniform(-1.6,1.6),
                                  .76,.87,'#df6175' if k else '#50723b')
                if i%2==0:
                    garden._rosette(u,s*.34,.91+rng.uniform(0,.21),.137,
                                    rng.choice(('red','flower','linen')))


def build(manor,start):
    rng=random.Random(6208)
    for i,x in enumerate((-12,12)):
        manor(start+i,x,12,0,8.74,8.4)
    group('Outskirts • Rosebank oven')
    box(0,-12.2,-.056,4.36,27.6,.115,'gravel')
    box(0,2.8,-.038,37,4.82,.09,'plaza')
    box(0,6.24,-.054,9.58,8.76,.113,'paving')
    with frame(0,6.62):
        oven()
    for side in (-1,1):
        table(6.07*side,5.8)
        box(12*side,8.51,-.061,3.53,7.06,.127,'paving')
        for y in (-5.4,-16.4):
            garden.tree(13.44*side,y,0,1.17,1)
        for y in (-10.89,-22.15):
            roses(rng,13.55*side,y)
        for y in (16.4,-11.5):
            x=21.3*side
            block(x,y,.31,13.98)
            for j in range(8):
                box(x,y+2*j-7,.572,.167,.167,1.184,'timber')
            for h in (.44,.94):
                box(x,y,h,.108,14,.139,'oak')
