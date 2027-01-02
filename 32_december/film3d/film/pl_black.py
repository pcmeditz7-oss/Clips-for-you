# nothing but darkness, one light from above and a wet floor
from kit import *
WORLD=('#020204',.6)
def build(floor=1,c='#dfe6ff',e=420):
    if floor:box((0,0,-.05),(30,30,.1),concrete('#1c1c20',wet=.8,crack=.3,rough=.35))
    if e:spot((0,-.3,5.2),(0,0,0),c,e*3,46,.8,.15)
    return {}
MOOD=dict(key='#e8ecff',ke=26,rim='#ff3418',re=34,rim2='#4a6aff',re2=26,fill='#4a5a8a',fe=6,g='cold')
EX=0.
