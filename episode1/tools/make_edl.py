import json
S='/tmp/claude-0/s/489504999880/scratchpad'
segs=json.load(open(S+'/script_segments.json'))
lead={'s01':4,'s02':5,'s03':12,'s04':6,'s05':10,'s06':6,'s07':14,'s08':14,'s09':20,'s10':16,
 's11':8,'s12':8,'s13':6,'s14':14,'s15':8,'s16':18,'s17':16,'s18':8,'s19':10,'s20':12,
 's21':18,'s22':10,'s23':18,'s24':12}
chap={'s02':'ch1','s07':'ch2','s11':'ch3','s14':'ch4','s18':'ch5','s21':'ch6'}
out=[]
for s in segs:
    i=s['id']
    e={'id':i,'shots':s['windows']}
    if i=='title':
        e.update(pad=7.0,fade_in=True,cards=[{'png':S+'/ep1cards/title.png','at':0.2,'dur':6.6}])
    elif i=='end':
        e.update(pad=6.0,fade_in=True,cards=[{'png':S+'/ep1cards/end.png','at':0.3,'dur':5.7}])
    else:
        e.update(audio=f'{S}/vo/{i}.mp3',pad=1.2,lead=lead[i])
        if i in chap:
            e['fade_in']=True
            e['cards']=[{'png':f'{S}/ep1cards/{chap[i]}.png','at':0.6,'dur':5.0}]
        if i=='s01':
            e['cards']=[{'png':S+'/ep1cards/credit.png','at':0.5,'dur':8.0}]
    out.append(e)
# credit again on the title segment and at the very end segment
out[1]['cards'].append({'png':S+'/ep1cards/credit.png','at':0.2,'dur':6.6})
out[-1]['cards'].append({'png':S+'/ep1cards/credit.png','at':0.3,'dur':5.7})
json.dump({'segments':out,'music':S+'/music/bed.wav','music_db':-7,
 'out':S+'/final/GTA6_Episode1_Aakhiri_Mauka.mp4'},open(S+'/edl_ep1.json','w'),ensure_ascii=False,indent=1)
