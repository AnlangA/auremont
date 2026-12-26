"""La Halle aux Poires: linen counters and an itinerant fruit wagon."""
from atelier import *
import atelier
import garden


def _stand(x,y,a,cloth,kind):
    with frame(x,y,0,a):
        block(0,0,5.8,2.9)
        atelier.roof(0,0,6.5,3.8)
        # Trestle and a double-pitched textile cover with scalloped valances.
        for s in [-1,1]:
            for t in [-1,1]:
                box(2.77*s,1.33*t,1.43,.16,.16,2.86,'timber')
                box(2.77*s,1.33*t,.23,.24,.24,.46,'stone')
                bar((2.77*s,1.33*t,2.03),(2.14*s,1.33*t,2.65),.11,.11,'oak')
                beam((2.77*s,0,3.65),(2.77*s,1.81*t,2.5),.074,'timber')
            box(0,s*1.33,2.73,6.18,.16,.134,'oak')
            lantern(s*2.43,-1.39,2.33)
            box(s*2.18,-.62,.49,.14,1.08,.98,'timber')
        box(0,0,3.59,6.57,.14,.17,'timber')
        for j in range(13):
            xx=(j-6)*.5
            m='linen' if j%2 else cloth
            for s in [-1,1]:
                for k in range(4):
                    def p(u,v):
                        return (xx+u,s*1.86*v,3.69-1.08*v-.185*sin(v*pi))
                    face([p(-.25,k*.25),p(.25,k*.25),p(.25,(k+1)*.25),p(-.25,(k+1)*.25)],m)
                face([(xx-.25,s*1.86,2.61),(xx+.25,s*1.86,2.61)]+
                     [(xx+.25*cos(i*pi/7),s*1.86,2.49-.198*sin(i*pi/7)) for i in range(8)],m)
        box(0,-.63,.955,5.38,1.29,.1,'oak')
        box(0,-1.191,.52,5.22,.069,.86,cloth)
        for z in [.135,.83]:box(0,-1.23,z,5.22,.022,.044,'gold')
        for j in range(5):
            xx=(j-2)*1.01
            if kind==0:
                # Saffron and chestnut loaves on wooden boards.
                box(xx,-.69,1.034,.904,.934,.048,'pine')
                for k in range(3):
                    ball(xx+(k-1)*.286,-.69,1.16,.15,.405,.127,'#b7713d',6)
            elif kind==1:
                # Stacked cheeses and wax rounds.
                for k in range(2):
                    cyl(xx,-.67,1.115+k*.182,.37,.184,'#c18c44' if k else '#a04627',12)
                cyl(xx,-.67,1.402,.32,.048,'#e8c78a',12)
            else:
                # Earthenware crocks.
                for k in [-1,1]:
                    u=xx+k*.206
                    cyl(u,-.65,1.184,.105,.35,'tile',9,.19)
                    cyl(u,-.65,1.445,.19,.172,'tile',9,.102)
                    cyl(u,-.65,1.554,.13,.065,'copper',9)
                    cyl(u,-.65,1.589,.09,.016,'timber',9)
        for xx in (-1.98,0,1.98):
            cyl(xx,.8,.47,.36,.94,'oak',10,.41)
            for z in (.09,.45,.86):
                cyl(xx,.8,z,.374+.05*z,.059,'iron',10)


def build(manor,start):
    manor(start,-10.6,12.5,0,8.8,8.5)
    manor(start+1,10.6,12.5,0,8.2,8.1)
    group('Outskirts • Farmers of the pear hall')
    box(0,-2,-.035,36,32,.070,'plaza')
    box(0,0,-.023,6,52,.055,'gravel')
    box(0,0,-.014,50,5,.052,'paving')
    for s in [-1,1]:
        box(17.83*s,-2,-.009,.245,32,.052,'light')
        box(3.05*s,0,-.016,.138,51.8,.046,'shade')
        box(s*10.6,17,-.032,3.03,17.95,.049,'gravel')
        for y in [-19.5,8.2,18.8]:
            with frame(s*20.3,y):
                block(0,0,.51,.51)
                cyl(0,0,.23,.325,.46,'stone',8,.236)
                cyl(0,0,1.58,.104,2.43,'iron',8,.069)
                lantern(0,0,2.9)
                cyl(0,0,3.246,.129,.217,'gold',8,.029)
        for y in [-12.4,-6.6,13.2]:
            with frame(s*21,y):
                box(0,0,.21,2.36,4.54,.434,'stone')
                block(0,0,2.36,4.54)
                box(0,0,.527,2.08,4.33,.44,'hedge')
                for i in range(8):
                    ball(.53*(-1)**i,i*.489-1.75,.767,.57,.493,.437,'leaf',6)
        for y in [-21.9,22.2]:
            with frame(s*9.7,y):
                block(0,0,8,.184)
                for i in range(-2,3):box(i*2,0,.541,.144,.158,1.095,'timber')
                for z in [.36,.84]:box(0,0,z,8,.124,.135,'oak')
    _stand(-6.97,6,pi/2,'red',0)
    _stand(6.97,6,-pi/2,'navy',1)
    _stand(-6.97,-8,pi/2,'#42685b',2)
    _stand(6.97,-8,-pi/2,'red',0)
    garden.cart(9.51,-15.21,.012,-.34)
    garden.bed(-10.6,-15.32,.01,6.7,1.67)
    # Lane medallion and corner fleurs.
    for i,(r,m) in enumerate([(2.11,'shade'),(1.94,'light'),(1.75,'basalt')]):
        cyl(0,0,.001+i*.004,r,.029,m,32)
    for i in range(8):
        with frame(0,0,0,i*pi/4):
            face([(0,.18,.029),(.246,.56,.029),(0,1.57,.029),(-.246,.56,.029)],'light')
