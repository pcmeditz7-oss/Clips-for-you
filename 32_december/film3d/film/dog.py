# a street dog stopped in the middle of its jump (looks to -Y), and a glass of tea whose steam turned to stone
from kit import *
def meta(E,mat,res=.035,name='dog'):
    mb=bpy.data.metaballs.new(name);mb.resolution=mb.render_resolution=res;mb.threshold=.35;o=bpy.data.objects.new(name,mb);C().objects.link(o)
    for a,b,r0,r1 in E:
        a,b=np.array(a,float),np.array(b,float);n=max(2,int(np.linalg.norm(b-a)/.03))
        for i in range(n+1):u=i/n;e=mb.elements.new();e.co=tuple(a+(b-a)*u);e.radius=(r0+(r1-r0)*u)*1.45
    bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o);q=bpy.data.objects.new(name,me);C().objects.link(q);me.materials.clear();me.materials.append(mat);[setattr(p,'use_smooth',True) for p in me.polygons];return q
def dog():
    sk=cloth('dogs','#7a4a20',rough=.8,sheen=.4,worn=.3)
    E=[((0,.30,.62),(0,-.18,.70),.135,.150),((0,.42,.58),(0,.30,.62),.10,.13),((0,-.18,.72),(0,-.44,.92),.10,.082),((0,-.46,.97),(0,-.54,.97),.092,.085),((0,-.58,.94),(0,-.72,.905),.050,.036)]
    for s in (-1,1):
        E+=[((s*.085,-.22,.64),(s*.09,-.42,.52),.062,.045),((s*.09,-.42,.52),(s*.09,-.60,.60),.036,.028),((s*.09,-.60,.60),(s*.09,-.68,.585),.030,.028)]
        E+=[((s*.085,.38,.56),(s*.095,.50,.40),.080,.055),((s*.095,.50,.40),(s*.095,.70,.38),.042,.030),((s*.095,.70,.38),(s*.095,.80,.24),.028,.024),((s*.095,.80,.24),(s*.095,.86,.22),.028,.024)]
    E+=[((0,.48,.64),(0,.66,.80),.036,.028),((0,.66,.80),(0,.72,.98),.028,.020)]
    o=meta(E,sk,.022);me=o.data;n=len(me.vertices);v=np.zeros(n*3);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);nr=np.zeros(n*3);me.vertices.foreach_get('normal',nr);nr=nr.reshape(-1,3);r=np.random.default_rng(2);S=[[],[]]
    for i in range(52000):
        k=r.integers(n);p=v[k]+r.normal(size=3)*.006;d=nr[k]*.35+np.array([0,.8,-.45])+r.normal(size=3)*.18;d/=np.linalg.norm(d);L_=r.uniform(.014,.032)*(.55 if p[1]<-.5 else 1);S[int(p[2]<.60 and r.random()<.55 or (p[1]<-.56))].append(np.array([p-nr[k]*.003,p+nr[k]*.004+d*L_*.5,p+d*L_]))
    strands('furA',S[0],.0006,cloth('fa','#8a5222',rough=.7,sheen=0),C());strands('furB',S[1],.0006,cloth('fb','#d8b88a',rough=.7,sheen=0),C())
    bk=paint('#0a0808',.15,1,0);ball('nose',(0,-.752,.915),.019,bk,(1,.8,.8),14,C())
    for s in (-1,1):
        ball('eye',(s*.046,-.598,1.005),.0155,bk,(1,1,1),16,C());V=[(s*.035,-.47,1.04),(s*.10,-.45,1.03),(s*.095,-.42,1.15)];e=mesh('ear',[*V,(s*.06,-.415,1.05)],[(0,1,2),(1,3,2),(3,0,2),(0,3,1)],None,None,sk,C(),2,True)
    rod([(0,-.70,.885),(.006,-.76,.84),(.012,-.765,.80)],.011,paint('#c8505a',.3,.6,0),12);rod([(math.sin(a)*.085,-.36+math.cos(a)*.055,.845+math.cos(a)*.06) for a in np.linspace(0,6.28,24,endpoint=False)],.010,paint('#a01820',.5,.2,.3),0,True)
def steam(x,y,z,k=1.,seed=1,n=5):
    """smoke that became glass and stone"""
    r=np.random.default_rng(seed);m=paint('#cfd8dc',.35,.5,.25);g=glassy('#e8f4ff',.15,.30)
    for i in range(n):
        q=[];a=r.uniform(0,6.28);R=.012*k
        for t in np.linspace(0,1,26):q.append((x+math.cos(a+t*7+i)*R*(1+t*4),y+math.sin(a+t*6+i)*R*(1+t*3.4),z+t*.24*k*(1-.1*i)))
        o=rod(q,.0075*k,m if i%2 else g,60);c=o.data
        try:
            for s in c.splines:
                L_=len(s.points) or len(s.bezier_points);P=s.points if len(s.points) else s.bezier_points
                for j,p in enumerate(P):u=j/max(1,L_-1);p.radius=(.35+1.5*math.sin(u*3.1416)**.7)*(1-.75*u)+.05
        except Exception:pass
def tea():
    wd=wood('#5a3820','#180a04',axis='x');box((0,0,-.03),(1.6,.7,.06),wd,.006);gl=glassy('#e8f4f0',.02,.35);t=paint('#9a5222',.08,1,0)
    for i,(x,y) in enumerate(((0,-.05),(-.16,.10),(.17,.13),(.34,-.02),(-.36,.02))):turn([(0,0),(.026,0),(.030,.004),(.036,.088),(.0345,.088),(.0285,.008),(0,.006)],gl,(x,y,0),n=36);turn([(0,.007),(.028,.007),(.0325,.066),(0,.066)],t,(x,y,0),n=36);steam(x,y,.07,1.,i+2)
    al=metal('#a8acb0',.15,.3);turn([(0,0),(.10,0),(.11,.02),(.10,.16),(.06,.20),(.055,.23),(0,.24)],al,(.30,.24,0),n=40);rod([(.40,.24,.08),(.48,.24,.13),(.50,.24,.19)],.013,al,20);rod([(.20,.24,.16),(.14,.24,.26),(.30,.24,.34),(.44,.24,.26),(.40,.24,.17)],.006,al,30);steam(.505,.24,.19,1.6,9)
    for i in range(6):cyl((-.55+.0*i,.18,.01+i*.012),.035,.010,paint('#c89850',.7,0,.2),'z',20)
    turn([(0,0),(.05,0),(.05,.13),(.045,.15),(.0,.15)],glassy('#d8e8e0',.03,.3),(-.55,.0,0),n=24);[ball('bi',(-.55+.022*math.cos(j*2.1),.022*math.sin(j*2.1),.02+.018*(j%6)),.018,paint('#c88a40',.6,0,.2),(1,1,.5),10,C()) for j in range(14)]
if __name__=='__main__':
    from hum2 import reset,setup,world,area
    from view import *
    import props
    reset();s=setup(1000,420,8,2);s.render.threads_mode='FIXED';s.render.threads=2;world('#2a3038',1.)
    e=props.make(dog);e.location=(-.1,0,0);e.rotation_euler=(0,0,-1.15);e=props.make(tea);e.location=(1.75,-.6,.55);cam((.6,-3.0,1.05),(.62,0,.66),44);area((-1,-2.5,3),(0,0,.6),'#ffffff',160,1.);area((2.5,-1,1),(0,0,.6),'#90b0ff',60,.6);shoot('o/dog.png')
