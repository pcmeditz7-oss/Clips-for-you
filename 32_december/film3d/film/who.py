# who.py module ids : source line of each shot number
import sys,importlib,traceback
import film
o=film.SH;R=[]
def SH(*a,**k):
    st=[f for f in traceback.extract_stack() if f.filename.endswith(sys.argv[1]+'.py')];R.append(st[0].lineno);return o(*a,**k)
film.SH=SH;m=importlib.import_module(sys.argv[1]);src=open(sys.argv[1]+'.py').read().split('\n')
for i in map(int,sys.argv[2].split(',')):print(i,'L%d'%R[i],src[R[i]-1][:900]);print()
