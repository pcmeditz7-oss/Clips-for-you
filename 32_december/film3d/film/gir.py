# the golden button eye of Girdhari: the number 1 on it, and the moment it is pulled out
from props import *
from film import *
import kit
def gold(c):
    b=[p for p in c.parts if p['n']=='button'];return max(b,key=lambda p:p['M'][0,3])
def num1():
    o=kit.text('1',.0168,kit.paint('#140404',.5,0,0),(0,0,0),(0,0,1),ext=.0004);o.matrix_world=Matrix.Identity(4);bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o);me.materials.clear();me.materials.append(kit.paint('#140404',.5,0,0));return me
def one(an=None,sh=None,n='girdhari'):
    c=actor(n)
    if getattr(c,'one',0):return
    c.one=1;b=gold(c);r=.0196;o=bpy.data.objects.new('one',num1());c.coll.objects.link(o);m=Matrix(b['M'].tolist())@Matrix.Translation((0,r*.50,.0068));c.parts.append(dict(m=dict(k='rigid',bone='head'),o=o,n='one',M=np.array(m)))
G2='girdhari:pull'
def pull(out,t0=.3,t1=1.8,hand=None,threads=9,fly=None):
    """the button leaves the eye: out = how far (m) along its own axis; red threads stretch"""
    def pre(an,sh):
        c=actor(G2);b=gold(c)
        if not getattr(c,'holed',0):
            c.holed=1;c.me=b['o'].data.copy();b['M']=np.array(Matrix(b['M'].tolist())@Matrix.Scale(1e-4,4))
        bo=b['o'];red=kit.paint('#8a0a12',.5,.2,.1);blk=kit.paint('#060203',.25,.8,0);wet=kit.paint('#5a060c',.12,1.,.3)
        def g():o=bpy.data.objects.new('btn',c.me);kit.C().objects.link(o);q=bpy.data.objects.new('one',num1());kit.C().objects.link(q);q.location=(0,.0196*.50,.0068)
        B=make(g);S_=make(lambda:(kit.ball('hole',(0,0,-.004),.0175,blk,(1,1,.45),24,kit.C()),kit.rod([(math.sin(a)*.0178,math.cos(a)*.0172,-.001) for a in np.linspace(0,6.283,20,endpoint=False)],.0022,wet,0,True)))
        TH=[make(lambda:kit.cyl((0,0,.5),.0009,1.,red,'z',8)) for _ in range(threads)]
        base=lambda:bo.matrix_world@Matrix.Scale(1e4,4)
        def bm(t,d):
            u=sst(t0,t1,t);m=base();tr=math.sin(t*23)*.0016*(u>0)*(1 if t<t1 else 0);p=Matrix.Translation((out[0]*u+tr,out[1]*u+tr,out[2]*u))@Matrix.Rotation(.5*u+.1*math.sin(t*9)*u,4,'X')
            if fly and t>t1:v=t-t1;p=Matrix.Translation((fly[0]*v,fly[1]*v-1.6*v*v,fly[2]*v))@p@Matrix.Rotation(v*12,4,'Y')
            return m@p
        sh.setdefault('props',[]).append(dict(fn=lambda t,d:(setattr(B,'matrix_world',bm(t,d)),setattr(S_,'matrix_world',base()))))
        def th(t,d):
            M1,M0=bm(t,d),base();cut=fly and t>t1
            for i,e in enumerate(TH):
                a=i/threads*6.283;p=M0@Vector((math.cos(a)*.014,math.sin(a)*.014,-.002));q=M1@Vector((math.cos(a)*.008,math.sin(a)*.008,-.002));v=q-p
                if cut:q=p+v*max(.02,.35-(t-t1)*.25)+Vector((0,0,-.03*(t-t1)));v=q-p
                L_=max(v.length,1e-4);e.matrix_world=Matrix.Translation(p)@v.to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Diagonal((1,1,L_,1))
        sh['props'].append(dict(fn=th));o_=sh.get('pv');sh['pv']=lambda t,d:(o_(t,d) if o_ else ())+(sst(t0,t1,t)*.12+(max(0,t-t1)*1. if fly else 0),)
        sh['btn']=(B,base)
    return pre
def btn(an=None,sh=None,sc=1.):
    """the button alone (for the throw)"""
    c=actor('girdhari');one();b=gold(c);me=b['o'].data
    def g():o=bpy.data.objects.new('btn',me);kit.C().objects.link(o);q=bpy.data.objects.new('one',num1());kit.C().objects.link(q);q.location=(0,.0196*.50,.0068)
    return make(g)
