# red hotel corridor, every door is 13, the lift at the far end. runs along +Y
from kit import *
import props
WORLD=('#050102',.8)
W_,L_,H_=3.3,26.,2.95
def damask(im,d):
    w,h=im.size;d.rectangle((0,0,w,h),fill=(168,34,30,255));c=(96,14,16,255)
    for ox,oy in ((0,0),(w//2,h//2)):
        for dx in (0,w,-w):
            for dy in (0,h,-h):
                x,y=ox+dx,oy+dy
                d.ellipse((x-46,y-74,x+46,y+74),outline=c,width=9);d.ellipse((x-20,y-38,x+20,y+38),fill=c)
                for s in (-1,1):d.arc((x+s*60-44,y-104,x+s*60+44,y-4),0,360,fill=c,width=8);d.ellipse((x+s*66-15,y+40,x+s*66+15,y+92),fill=c)
                d.polygon([(x,y-128),(x+17,y-92),(x,y-76),(x-17,y-92)],fill=c);d.polygon([(x,y+128),(x+17,y+92),(x,y+76),(x-17,y+92)],fill=c)
def paper(dirt=.7):
    f=sheet('damask',256,300,damask);m=G('paper');p=m.pos();s=m.n('SeparateXYZ',{0:p});v=m.n('CombineXYZ',{0:m.math('MULTIPLY',s.outputs[1],1/.62),1:m.math('MULTIPLY',s.outputs[2],1/.73)}).outputs[0]
    im=bpy.data.images.load(f,check_existing=True);im.colorspace_settings.name='sRGB';t=m.n('TexImage',{'Vector':v},image=im);n=m.noise(1.1,3,.7,p);g=m.ramp(n,(.42,0),(.72,1));c=m.mix(m.math('MULTIPLY',g,dirt),t.outputs[0],col('#170504'));lo=m.ramp(s.outputs[2],(0,1),(.5,0));c=m.mix(m.math('MULTIPLY',lo,.5),c,col('#0c0302'));return m.done(m.bsdf(Base_Color=c,Roughness=.62,Specular_IOR_Level=.25))
def door(x,y,sg,open_=0.,num='13'):
    """door in the side wall at x, facing sg"""
    wd=wood('#3a1a10','#120503',rough=.35,coat=.4);br=metal('#a8803a',.35,.3,'#2a1a0c');fr=wood('#2a120a','#0c0402')
    for dy in (-.56,.56):box((x+sg*.03,y+dy,1.14),(.14,.10,2.28),fr,.012)
    box((x+sg*.03,y,2.31),(.14,1.22,.10),fr,.012);box((x+sg*.012,y,1.13),(.03,1.03,2.24),wd,.004)
    for z,h in ((.52,.74),(1.50,.94)):
        for a,b,c,e in ((-.36,z,.03,h),(.36,z,.03,h),(0,z-h/2,.75,.03),(0,z+h/2,.75,.03)):box((x+sg*.032,y+a,b),(.018,c,e),fr,.005)
    ball('kn',(x+sg*.085,y+.42*1,1.02),.032,br,(1,1,1),20,C());cyl((x+sg*.03,y+.42,1.02),.045,.012,br,'x',24);box((x+sg*.034,y,1.82),(.012,.24,.15),br,.006);o=text(num,.135,paint('#1a0404',.5,0,0),(x+sg*.0425,y,1.82),(sg,0,0),ext=.002)
def sconce(x,y,sg,on=1,e=26,c='#ff7a3a'):
    br=metal('#a8803a',.3,.3,'#2a1a0c');cyl((x+sg*.02,y,1.95),.06,.03,br,'x',28);rod([(x+sg*.03,y,1.95),(x+sg*.11,y,1.90),(x+sg*.15,y,1.96)],.010,br,20);gl=glow(c,9) if on else glassy('#8a6050',.2,.3);turn([(.030,0),(.055,.03),(.075,.11),(.085,.16),(.08,.16),(.07,.11),(.05,.035)],gl,(x+sg*.15,y,1.96),n=28)
    if on:lamp((x+sg*.22,y,2.10),c,e,.07)
def leaf(s,al=None):
    """one door leaf of the lift, origin = middle of the opening on the floor"""
    al=al or metal('#7a5a2c',.55,.25,'#200c06',brush=1);br=metal('#a8803a',.35,.3,'#2a1a0c');box((s*.385,0,1.10),(.765,.035,2.18),al,.006)
    for z in (.45,1.55):box((s*.385,.022,z),(.56,.012,.70),br,.008);box((s*.385,.028,z),(.50,.012,.64),al,.004)
def cabin(y1,wp,al):
    """the lift stands open: wooden cabin behind the wall"""
    br=metal('#a8803a',.35,.3,'#2a1a0c');w=wood('#5a3a28','#180804',worn=.6);w2=wood('#6a4630','#1c0a04',sc=.7,worn=.55);fr=metal('#8a6428',.5,.3,'#1e0e08')
    for s in (-1,1):box((s*(.77+(W_/2-.77)/2),y1+.06,H_/2),(W_/2-.77,.12,H_),wp);box((s*.86,y1-.02,1.2),(.18,.14,2.5),fr,.02)
    box((0,y1+.06,2.2+(H_-2.2)/2),(1.56,.12,H_-2.2),wp);box((0,y1-.02,2.34),(1.9,.14,.26),fr,.02);a,b=y1+.12,y1+2.75
    box((0,(a+b)/2,-.03),(2.8,b-a,.06),carpet('#4a0a10','#8a6a2a',5.5,.75));box((0,(a+b)/2,2.53),(2.8,b-a,.06),w);box((0,y1+.03,.004),(1.54,.18,.02),al)
    for x,sx,sy,y in ((0,2.8,.06,b),(-1.4,.06,b-a,(a+b)/2),(1.4,.06,b-a,(a+b)/2)):
        box((x,y,1.25),(sx,sy,2.5),w)
        for i in range(3):
            u=-.9+.9*i;q=(u,b-.04) if sy<.1 else (x-math.copysign(.04,x),(a+b)/2+u*.95)
            for z,h in ((.5,.66),(1.6,1.1)):box((*q,z),(.76 if sy<.1 else .03,.03 if sy<.1 else .76,h),w2,.012)
        if sy>.1:rod([(x-math.copysign(.11,x),a+.1,.95),(x-math.copysign(.11,x),b-.1,.95)],.018,br)
    for s in (-1,1):box((s*1.1,a+.02,1.25),(.62,.05,2.5),w)
    for i in range(7):rod([(-1.35+i*.45,a,2.49),(-1.35+i*.45,b,2.49)],.012,br)
    c=(a+b)/2;turn([(0,0),(.075,0),(.085,-.02),(.05,-.035),(.03,-.07)],br,(0,c,2.48),n=32);ball('bulb',(0,c,2.33),.045,glow('#ffd28a',14),(1,1,1.25),24,C());lamp((0,c,2.18),'#ffe0b8',210,.06)
    box((1.34,c+.3,1.38),(.03,.34,.86),br,.008)
    for i in range(6):
        for j in range(3):cyl((1.322,c+.3+(j-1)*.095,1.72-i*.105),.027,.006,paint('#020202',.9,0,0),'x',20)
def build(lamps=1,drip=0,lift=1,open_=0):
    r=np.random.default_rng(5);an={};wp=paper();wd=wood('#3a160e','#100403',axis='y',rough=.35,coat=.4);ga=metal('#a8803a',.4,.3,'#2a1a0c');y0,y1=-L_/2,L_/2
    box((0,0,-.05),(W_,L_,.1),wood('#2a140c','#0c0402',axis='y'));box((0,0,.004),(2.1,L_,.012),carpet('#6a0c10','#1a0406',5,.9));
    for s in (-1,1):box((s*1.0,0,.0115),(.05,L_,.004),carpet('#a87a2a','#4a3010',20,.6))
    box((0,0,H_+.05),(W_,L_,.1),wall_('#4a1c18','#160605',dirt=.7))
    for s in (-1,1):
        x=s*(W_/2);box((x+s*.05,0,H_/2),(.1,L_,H_),wp);box((x-s*.02,0,.10),(.05,L_,.20),wd,.01);box((x-s*.02,0,.94),(.045,L_,.07),wd,.01);box((x-s*.035,0,H_-.06),(.08,L_,.12),wd,.02)
        for i in range(9):
            y=y0+1.9+i*2.9
            if y<y1-1.2:door(x,y,-s)
        for i in range(8):
            y=y0+3.35+i*2.9;on=[1,0,1,1,0,1,0,1][(i+(s>0)*3)%8]*lamps
            if y<y1-.8:sconce(x,y,-s,on,70 if abs(y)<9 else 90)
    box((0,y0-.05,H_/2),(W_,.1,H_),wp)
    # the far end: lift with brass doors
    al=metal('#7a5a2c',.55,.25,'#200c06',brush=1)
    if not open_:
        box((0,y1+.05,H_/2),(W_,.1,H_),wp);box((0,y1-.03,1.2),(1.9,.12,2.5),metal('#8a6428',.5,.3,'#1e0e08'),.02)
        for s in (-1,1):box((s*.385,y1-.09,1.10),(.755,.03,2.18),al,.006)
        box((0,y1-.108,1.1),(.012,.012,2.18),paint('#020101',.9,0,0))
    else:cabin(y1,wp,al)
    for i in range(9):a=(i/8-.5)*2.4;rod([(math.sin(a)*.10,y1-.10,2.28+math.cos(a)*.10-.1+.1),(math.sin(a)*.27,y1-.10,2.28+math.cos(a)*.27)],.007,ga)
    text('32',.16,glow('#ff2410',10),(0,y1-.10,2.40),(0,-1,0),ext=.004);lamp((0,y1-.6,2.42),'#ff2a14',160,.1)
    # pictures, chandeliers broken, chairs, pages on the floor
    def port(k):
        def d(im,dr):
            w,h=im.size;dr.rectangle((0,0,w,h),fill=(24,16,12,255));q=np.random.default_rng(k);dr.ellipse((w*.28,h*.16,w*.72,h*.60),fill=(120,96,74,255));dr.pieslice((w*.10,h*.58,w*.90,h*1.5),180,360,fill=(30,22,30,255));dr.pieslice((w*.25,h*.10,w*.75,h*.5),180,360,fill=(20,12,10,255))
            for s in (-1,1):dr.line([(w*.5+s*w*.10-16,h*.34-16),(w*.5+s*w*.10+16,h*.34+16)],fill=(10,4,4,255),width=7);dr.line([(w*.5+s*w*.10+16,h*.34-16),(w*.5+s*w*.10-16,h*.34+16)],fill=(10,4,4,255),width=7)
            im.paste(old(im,k,.8),(0,0))
        return sheet(f'port{k}',360,460,d)
    for k,(s,y) in enumerate(((-1,-9.7),(1,-6.8),(-1,-3.9),(1,1.9),(-1,4.8))):
        x=s*(W_/2-.02);box((x,y,1.62),(.05,.50,.62),ga,.02);o=card((x-s*.028,y,1.62),.42,.54,(-s,0,0),pic(port(k+2),.3,coat=.4));o.rotation_euler.rotate_axis('Z',[.08,-.05,.0,.12,-.1][k])
    for i in range(30):o=card((r.uniform(-1.4,1.4),r.uniform(y0+.5,y1-1),.014+.001*i),.12,.16,(r.normal()*.08,r.normal()*.08,1),paint('#b8a888',.8,0,.4));o.rotation_euler.rotate_axis('Z',r.uniform(0,6))
    for y in (-8.5,0.,8.5):
        cyl((0,y,H_-.02),.14,.04,ga,'z',32);rod([(0,y,H_),(0,y,H_-.28)],.008,ga)
        for a in range(6):q=a/6*6.28;rod([(0,y,H_-.26),(math.cos(q)*.14,y+math.sin(q)*.14,H_-.33),(math.cos(q)*.24,y+math.sin(q)*.24,H_-.26)],.006,ga,14);cyl((math.cos(q)*.24,y+math.sin(q)*.24,H_-.22),.010,.07,paint('#c8b898',.6,0,.3),'z',12)
    alight((0,-4,H_-.06),(0,-4,0),'#ff7a5a',110,1.4);alight((0,5,H_-.06),(0,5,0),'#ff5a4a',80,1.4)
    an['lift']=(0,y1);return an
MOOD=dict(key='#ffc8a8',ke=26,rim='#ff2414',re=34,rim2='#4a6aa0',re2=22,fill='#a05a5a',fe=7,g='red')
EX=.3
VIEWS=dict(a=((.1,-9.5,1.7),(0,6,1.45),26),b=((-.9,2.,1.5),(.9,-6,1.2),30))
