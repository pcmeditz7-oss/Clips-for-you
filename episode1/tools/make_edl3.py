import json
S='/tmp/claude-0/s/489504999880/scratchpad'
segs=json.load(open(S+'/script_segments.json'))
chap={'s02':'ch1','s07':'ch2','s11':'ch3','s14':'ch4','s18':'ch5','s21':'ch6'}
W=lambda: {'f':'whoosh','at':0.0,'db':-24}
HIT=lambda: [{'f':'impact','at':0.0,'db':-21},{'f':'whoosh','at':0.0,'db':-24}]
sfx={
 's01':[{'f':'car_rev','at':0.4,'db':-30}],
 's02':[{'f':'car_rev','at':'8%','db':-32}],
 's03':[{'f':'cell_door','at':'12%','db':-24}],
 's05':[{'f':'sirens','at':'62%','db':-31,'loop':9}],
 's07':[{'f':'boat','at':'30%','db':-34,'loop':30},{'f':'plane','at':'45%','db':-29}],
 's08':[{'f':'swamp','at':0.2,'db':-34,'loop':40}],
 's09':[{'f':'swamp','at':0.2,'db':-35,'loop':40},{'f':'gunfight','at':'62%','db':-30}],
 's10':[{'f':'gunfight','at':0.2,'db':-28},{'f':'plane','at':'40%','db':-28}],
 's11':[{'f':'waves','at':0.3,'db':-34,'loop':40}],
 's12':[{'f':'car_rev','at':0.3,'db':-32}],
 's13':[{'f':'phone_ring','at':0.0,'db':-26}],
 's14':[{'f':'garage','at':'55%','db':-34,'loop':10}],
 's15':[{'f':'shotgun_pump','at':'53%','db':-23}],
 's16':[{'f':'punches','at':0.3,'db':-26}],
 's17':[{'f':'garage','at':'40%','db':-32,'loop':10},{'f':'car_rev','at':'72%','db':-30}],
 's19':[{'f':'waves','at':0.3,'db':-35,'loop':30}],
 's20':[{'f':'waves','at':'55%','db':-37,'loop':10}],
 's21':[{'f':'swamp','at':0.2,'db':-36,'loop':12},{'f':'fire','at':'47%','db':-29,'loop':14},{'f':'sirens','at':'73%','db':-31,'loop':7}],
 's22':[{'f':'bar','at':0.2,'db':-31,'loop':8}],
 's23':[{'f':'punches','at':'38%','db':-29},{'f':'sirens','at':'55%','db':-31,'loop':6},{'f':'car_rev','at':'74%','db':-31}],
 's24':[{'f':'waves','at':0.3,'db':-34,'loop':40}],
}
import ast
spans=[(float(a)-1.5,float(b)+1.5) for a,b in ast.literal_eval(open(S+'/credit_spans.txt').read().replace('np.float64',''))]
def clean(wins):
    out=[]
    for a,b in wins:
        segs_=[(a,b)]
        for x,y in spans:
            nxt=[]
            for c,d in segs_:
                if y<=c or x>=d: nxt.append((c,d)); continue
                if x>c: nxt.append((c,x))
                if y<d: nxt.append((y,d))
            segs_=nxt
        out+= [(c,d) for c,d in segs_ if d-c>=1.2]
    return out
out=[]
for s in segs:
    i=s['id']; e={'id':i,'shots':clean(s['windows'])}
    if i=='title': e['shots']=[(1556,1562)]
    if i=='title':
        e.update(len=3.5,flash=True,sfx=HIT(),cards=[{'png':S+'/ep1cards/title.png','at':0.1,'dur':3.4}])
    elif i=='end':
        e.update(len=4.0,flash=True,sfx=HIT(),cards=[{'png':S+'/ep1cards/end.png','at':0.1,'dur':3.9}])
    else:
        e.update(audio=f'{S}/vo_tight/{i}.wav',pad=0.3)
        fx=list(sfx.get(i,[]))
        if i in chap:
            e['flash']=True; fx+=HIT()
            e['cards']=[{'png':f'{S}/ep1cards/{chap[i]}.png','at':0.2,'dur':3.5}]
        elif i!='s01':
            fx.append(W())
        e['sfx']=fx
    out.append(e)
json.dump({'segments':out,'sfx_dir':S+'/sfx','shot_len':2.0,
 'out':S+'/final/GTA6_EP1_Aakhiri_Mauka_v2.mp4'},open(S+'/edl_ep1_v2.json','w'),ensure_ascii=False,indent=1)
