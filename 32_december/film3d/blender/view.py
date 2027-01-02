import sys,time,importlib
from chars import *
from mon5 import *
def stage(mood='warm',far=1):
    world('#06080c',1);f=mesh('floor',[(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)],[(0,1,2,3)],mat=plain('fl','#15161a',.35,0,.15,8,grime=.5));w=mesh('wall',[(-9,2.4,-1),(9,2.4,-1),(9,2.4,7),(-9,2.4,7)],[(0,1,2,3)],mat=plain('wl','#1a2026',.9,0,.4,3,grime=.7))
def light(h,mood):
    z=h
    if mood=='live':area((-1.5,-2.2,z+.5),(0,0,z-.15),'#fff0e0',62,.9);area((1.9,-1.3,z+.1),(0,0,z-.2),'#9cc0e8',34,1.2);area((1.3,1.5,z+.6),(0,0,z-.1),'#9cccff',80,.5);area((-1.5,1.5,z+.5),(0,0,z-.1),'#ffb480',50,.5);area((-.8,-3.2,1.1),(0,0,.5),'#dfe6f2',150,1.6)
    elif mood=='fire':area((-1.3,-1.7,z+.75),(0,0,z-.1),'#dbe6f0',70,.5);area((1.7,1.1,z+.2),(0,0,z-.1),'#ff6a18',130,.5);area((-1.6,1.3,z+.5),(0,0,z-.1),'#4a80c8',110,.5);area((0,-2.6,.3),(0,0,z-.3),'#c8a890',60,1.4)
    else:area((-1.3,-1.7,z+.75),(0,0,z-.1),'#dbe6e6',95,.5);area((1.7,1.1,z+.2),(0,0,z-.1),'#ff2a18',85,.5);area((-1.6,1.3,z+.5),(0,0,z-.1),'#3ab0b8',90,.5);area((0,-2.6,.3),(0,0,z-.3),'#8ab0b4',60,1.4);area((1.2,-2.2,z-.6),(0,0,z-.1),'#c03a2a',12,.6)
    l=area((0,1.0,z+1.4),(0,2.4,z+.3),'#2a5a66' if mood!='live' else '#27406a',60,1.5)
if __name__=='__main__':
    ids=sys.argv[1].split(',');q=sys.argv[2] if len(sys.argv)>2 else 'fast';parts_=sys.argv[3] if len(sys.argv)>3 else 'bf'
    for i in ids:
        t=time.time();RNG.__init__;reset();setup(*((340,612,12) if q=='fast' else (700,1220,26)));s=CH[i]();wristband(s) if i in ('veer','myra','kartik','zara','dcosta','pihu') else None;h=s.ec[0][0][2] if getattr(s,'ec',None) else s.jt('head')[2]+.05;mood=getattr(s,'mood','live');stage();light(h,mood);print(i,'build',round(time.time()-t,1))
        x0=getattr(s,'fx',0);H=getattr(s,'H',h+.28)
        if 'b' in parts_:cam((.25*H,-3.3*H/1.9-1.2,H*.62),(0,0,H*.49),48);bpy.context.scene.camera.data.sensor_fit='VERTICAL';bpy.context.scene.camera.data.lens=24*(3.3*H/1.9+1.2)/(H*1.12);bpy.context.scene.camera.data.sensor_height=24;shoot(f'{bpy.path.abspath("//") or ""}o/{i}_b.png' if False else f'{ROOT}/b3/{"o" if q=="fast" else "hq"}/{i}_b.png')
        if 'f' in parts_:
            r=bpy.context.scene.render
            if q=='fast':r.resolution_x,r.resolution_y=480,560
            else:r.resolution_x,r.resolution_y=1200,1200;bpy.context.scene.cycles.samples=30
            fd=getattr(s,'fd',1.0);fz=getattr(s,'fz',h-.03);cam((x0+.16,-1.25*fd+s.ec[0][0][1]+.1 if getattr(s,'ec',None) else -1.25*fd,fz+.03),(x0,(s.ec[0][0][1] if getattr(s,'ec',None) else -.1)+.05,fz),85,1.15*fd,4);bpy.context.scene.camera.data.sensor_fit='VERTICAL';bpy.context.scene.camera.data.sensor_height=32;shoot(f'{ROOT}/b3/{"o" if q=="fast" else "hq"}/{i}_f.png')
