from atelier import *
def fir(x,y,h):
    k=(sin(83*x+71*y)*0.5+0.5)
    m='#354930' if k<.42 else '#435838' if k<.88 else '#986332'
    with frame(x,y,-.088,x*y):
        cyl(0,0,h*.22,.023*h,h*.49,'bark',6,.009*h)
        block(0,0,h*.047,h*.047)
        for i in range(3):
            with frame(0,0,0,i*pi/3):
                r=h*.251
                face([(-r,0,0),(r,0,0),(r,0,h),(-r,0,h)],m)
