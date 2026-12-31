# 13 Instagram parts: first shot of each part, question on the card at its end -> parts/w/plan.json
import json
T=json.load(open('data/t0.json'))+[947.2];C=[0,52,85,118,140,169,196,230,261,282,316,342,366,402]
Q=['शोर क्यों नहीं आया?','लिफ़्ट में वो कौन था?','होटल से बाहर कैसे निकलें?','कार्तिक कहाँ गया?','अँधेरे में क्या है?','डिकॉस्टा क्या छुपा रहे हैं?','मुर्दाघर में क्या है?','दराज़ से कौन निकला?','26 साल पहले क्या हुआ था?','क्या वो बच पाएँगे?','असली वीर कौन है?','पीहू ने गले क्यों नहीं लगाया?',None]
f=lambda i:round(T[i]*24)
P=[dict(p=k+1,a=C[k],b=C[k+1]-1,s=f(C[k])/24,d=(f(C[k+1])-f(C[k]))/24,q=Q[k]) for k in range(13)]
json.dump(P,open('parts/w/plan.json','w'),ensure_ascii=False)
for p in P: print(p['p'],p['a'],p['b'],round(p['s'],2),round(p['d'],1),p['q'])
print(sum(p['d'] for p in P))
