# scene 3: the lift
from film import *
P_=dict(dcosta=(-.98,.42),zara=(-.50,.10),pihu=(-.18,-.22),myra=(-.08,.52),kartik=(.34,-.18),veer=(.62,-.62))
GX=(.86,.70)
def one(an=None,sh=None):
    c=actor('girdhari')
    if getattr(c,'one',0):return
    c.one=1;b=[p for p in c.parts if p['n']=='button'];b=max(b,key=lambda p:p['M'][0,3]);r=.0196;M_=Matrix(b['M'].tolist())
    o=kit.text('1',.0135,kit.paint('#140404',.5,0,0),(0,0,0),(0,0,1),ext=.0003);o.matrix_world=Matrix.Identity(4);bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o);me.materials.clear();me.materials.append(kit.paint('#140404',.5,0,0));o=bpy.data.objects.new('one',me);c.coll.objects.link(o);m=M_@Matrix.Translation((0,r*.56,.0036))
    c.parts.append(dict(m=dict(k='rigid',bone='head'),o=o,n='one',M=np.array(m)))
def six(emo='worried',look=None,skip=(),**k):
    o=[]
    for n,(x,y) in P_.items():
        if n in skip:continue
        o.append(A(n,(x,y),dict(dcosta=150,zara=140,pihu=130,myra=150,kartik=145,veer=170)[n],emo=emo,look=look or 'girdhari',mute=1,**k))
    return o
G=lambda rot=0,**k:A('girdhari',GX,rot,ms=.35,noblink=1,mute=1,**k)
bulb=dict(k='bulb')
def needle(a,b):
    def pre(an,sh):
        o=kit.rod([(0,0,-.03),(0,0,.225)],.0062,kit.paint('#0c0a0a',.5,0,0));o['live']=1;f=lambda t,d:math.radians(a+(b-a)*sst(0,max(.5,d-1.0),t)+(0 if t<d-1. else 5*math.sin((t-d)*40)*math.exp(-(t-d+1)*3)))
        sh['props']=[dict(fn=lambda t,d:setattr(o,'matrix_world',Matrix.Translation((0,-1.255,2.13))@Matrix.Rotation(f(t,d),4,'Y')))];sh['pv']=lambda t,d:(f(t,d)*.24,0,0)
    return pre
def sh3(t,cam,who=(),**k):
    if 'ndl' in k:k['pre']=needle(*k.pop('ndl'));k['hide']=('needle',)
    sh3_(t,cam,who,**k)
def sh3_(t,cam,who=(),**k):k.setdefault('fx',[]);k['fx']=k['fx']+[bulb];k.setdefault('pre',one);SH(t,'lift',cam,who,**k)
# --- the door is shut. somebody was already here
sh3(M('freeze',77.35),((-1.22,-1.17,1.95),(.42,.55,1.36),22),[A('veer',(.30,-.30),-20,emo='worried',look=[(0,(.0,-1.3,1.2)),(1.5,'girdhari',.6)],mute=1),A('kartik',(-.12,.05),-35,emo='dread',look=[(0,(-.2,-1.3,1.)),(1.9,'girdhari',.6)],mute=1),A('pihu',(-.50,.12),-20,emo='fear',look=[(0,'zara'),(1.2,'girdhari',.7)]),A('zara',(-.82,.40),-10,emo='fear',look=[(0,'pihu'),(1.7,'girdhari',.6)],mute=1,pose='chest'),A('myra',(-.30,.74),-15,emo='fear',look=[(0,(0,-1.3,1.4)),(1.6,'girdhari',.5)],mute=1),G(180)],zoom=(1.0,1.10),pan=(0,0,.05,-.02),focus='kartik',fx=[dict(k='shake',a=[(0,7),(.9,0)])],spp=5)
sh3(w_(25,'लिफ़्ट',0,-.12),on('girdhari','ms',az=168,lens=38,ox=-.06),[G(180)],zoom=(1.0,1.22),mood=dict(side=-1),fs=4)
sh3(w_(25,'Panel',0,-.15),((.55,.12,1.52),(1.33,.46,1.40),30),[],zoom=(1.02,1.16),pan=(0,-.05,0,.04),fx=[dict(k='spark',at=(.62,.42),s=3),dict(k='spark',at=(.45,.60),s=8)])
sh3(w_(25,'बस',0,-.1),((.95,.36,1.25),(1.33,.455,1.195),48),[],zoom=(1.0,1.28),fx=[dict(k='pulse',c='#ff2a10',at=(.5,.5),r=.5,a=.35)],fs=5.6)
sh3(L(26,-.1),on('zara','mcu',az=-14,el=2,lens=42),[A('zara',P_['zara'],125,emo='fear',look='girdhari',pose=[(0,'low'),(.3,{'R':((-.30,-.42,1.16),(-.8,.2,-.7))})],lean=(0,5)),A('pihu',(-.86,-.10),110,emo='fear',look='girdhari',mute=1),A('kartik',(-.72,.72),115,emo='worried',look='girdhari',mute=1)],zoom=(1.02,1.10),fs=3.2)
# --- he turns round
sh3(E(26,.06),on('girdhari','cu',az=0,lens=44,el=-3),[A('girdhari',GX,[(0,180),(.45,172),(1.2,-24)],ms=.35,noblink=1,mute=1,tilt=[(0,0),(.9,0),(1.5,-9)],face=dict(open=[(0,0),(1.0,.1),(1.5,.7)]))],camt=.97,zoom=(1.0,1.26),fx=[dict(k='shake',a=[(0,0),(1.0,0),(1.1,14),(1.7,0)]),dict(k='red',a=[(0,0),(1.0,0),(1.2,.35),(2.,.15)])],kt=(2,5))
sh3(L(27,-.08),on('girdhari','xcu',az=14,lens=70,oz=.52),[G(-22,look='cam',tilt=-4,face=dict(open=[(0,.1),(2.,.5)]))],zoom=(1.0,1.16),fs=5.6)
sh3(w_(27,'आँखों',0,-.1),on('girdhari','xcu',az=-8,lens=80),[G(-22,look='cam',tilt=[(0,-6),(1.8,7)])],zoom=(1.0,1.16),fs=5.6)
sh3(w_(27,'होंठ',0,-.1),on('zara','ms',az=-10,lens=34,el=1,ox=-.03),[A('zara',(-.55,.20),112,emo='fear',look='girdhari',mute=1,pose='chest'),A('pihu',(-.30,-.14),114,emo='fear',look='girdhari',mute=1),A('kartik',(-.72,-.46),112,emo='dread',look='girdhari',mute=1),A('myra',(-.88,.66),108,emo='fear',look='girdhari',mute=1)],zoom=(1.0,1.10),fs=4,focus='zara')
sh3(w_(27,'आवाज़',0,-.12),((.62,.45,1.86),(.93,1.25,1.94),46),[],zoom=(1.02,1.22),fx=[dict(k='voice',at=(.5,.5),c='#ff7a3a',a=1.4)])
# --- welcome
sh3(L(28),on('girdhari','cu',az=10,lens=52,el=-2),[G(-14,look='cam',tilt=[(0,-4),(3,9)],face=dict(open=.35))],zoom=(1.0,1.18),fs=4,fx=[dict(k='voice',at=(.5,.3),c='#ff7a3a',a=.25)])
sh3(w_(28,'दिसंबर',0,-.1),((-1.15,-.55,2.05),(.60,.55,1.38),25),[A('myra',(-.25,.62),145,emo='fear',look='girdhari',mute=1),A('pihu',(-.05,-.05),130,emo='fear',look='girdhari',mute=1),A('zara',(-.48,.12),135,emo='fear',look='girdhari',mute=1),A('veer',(.38,-.42),150,emo='worried',look='girdhari',mute=1),G(-35,look='myra',pose='chest')],zoom=(1.0,1.08),focus='girdhari')
sh3(L(29),on('myra','cu',az=-18,lens=60,el=1),[A('myra',(-.20,.58),100,emo=[(0,'fear'),(.5,'cry')],look=[(0,'girdhari'),(1.2,(1.2,-.9,1.0),.5)])],zoom=(1.0,1.10),fs=3)
sh3(L(30),on('girdhari','ms',az=12,lens=40,el=-1),[G(-36,look='myra',tilt=[(0,0),(1.6,-8)],pose=[(0,'low'),(.5,{'R':((-.16,-.42,1.20),(-.7,.3,-.8),(0,0,-30))},.6),(3.4,'low',.6)],face=dict(open=.3),bend=[(0,2),(2.5,8)])],zoom=(1.0,1.12))
sh3(w_(30,'उसका',0,-.12),((.98,.30,1.52),(1.33,.36,1.505),50),[],zoom=(1.0,1.45),fx=[dict(k='red',a=[(0,0),(2.,.25)])],fs=5)
sh3(L(31),on('pihu','mcu',az=-16,lens=52,el=-2,ox=.05),[A('pihu',(-.20,-.26),118,emo=[(0,'wonder'),(1.6,'worried')],look=[(0,(-.35,-.3,1.7)),(.9,'girdhari',.4)],pose=[(0,'low'),(1.2,'point',.5)]),A('veer',(-.66,-.62),112,emo='worried',look='pihu',mute=1)],zoom=(1.0,1.10),fs=3)
sh3(w_(31,'आँख',0,-.12),on('girdhari','eye',az=10,lens=90,at='button'),[G(-16,look='cam',tilt=-3)],zoom=(1.0,1.5),fs=8)
sh3(L(32),on(('veer','pihu'),1.12,az=-6,lens=21,el=3,oz=-.06),[A('veer',(-.46,-.40),112,emo='stern',look=[(0,'pihu'),(1.,'girdhari',.3)],add={'spine03':(5,0,0)}),A('pihu',(-.22,-.72),104,emo='worried',look=[(0,'girdhari'),(.9,'veer',.4)],mute=1)],zoom=(1.0,1.08),fs=4.5,focus='veer')
# --- the only rule
sh3(L(33),on('girdhari','cu',az=6,lens=48,el=-4),[G(-18,look='cam',tilt=[(0,8),(4,-8)],bend=[(0,0),(4,9)],face=dict(open=.3))],zoom=(1.0,1.20),fs=4,fx=[dict(k='voice',at=(.5,.3),c='#ff7a3a',a=.22)])
sh3(w_(33,'तेरह',1,-.12),((.10,-.42,2.02),(0,-1.27,2.215),44),[],zoom=(1.0,1.2),fx=[dict(k='red',a=[(0,0),(1.2,.3)])],ndl=(-78,39),kt=(1,3))
sh3(w_(33,'आप',0,-.1),on('girdhari','xcu',az=-10,lens=62,oz=.22),[G(-24,look='cam',tilt=[(0,-7),(1.5,-13)],face=dict(open=[(0,.3),(.6,.9)]))],zoom=(1.0,1.2),fx=[dict(k='red',a=[(0,.1),(.6,.4)])],fs=5)
sh3(w_(33,'कभी',0,.15),on('kartik','ms',az=-8,lens=36,ox=.04),[A('kartik',(-.34,.04),112,emo='dread',look='girdhari',mute=1),A('myra',(-.80,.46),105,emo='fear',look='girdhari',mute=1),A('dcosta',(-.90,-.34),108,emo='stern',look=[(0,'girdhari'),(.9,(-.6,-1.2,.9),.5)],mute=1)],zoom=(1.0,1.12),fx=[dict(k='glitch',a=.35),dict(k='red',a=[(0,.15),(1,0)])],fs=4,focus='kartik',al=lambda t,d:1)
sh3(L(34,-.1),on('veer','cu',az=-20,lens=58,ox=.06),[A('veer',(-.12,-.46),125,emo='worried',look=[(0,'girdhari'),(1.9,(.2,-1.2,.6),.7)],mute=1),A('zara',(-.70,-.60),110,emo='worried',look='pihu' if 0 else (-.2,-1.2,1.),mute=1)],zoom=(1.0,1.12),fs=3,focus='veer')
sh3(w_(34,'लिफ़्ट',0,-.15),((-.12,-.40,2.00),(0,-1.27,2.215),42),[],zoom=(1.0,1.15),fx=[dict(k='shake',a=lambda t,d:(3 if t<d-1.0 else 26*math.exp(-(t-d+1.0)*3.5)))],ndl=(-78,-39),kt=(1,3),end=E(34,.95))
