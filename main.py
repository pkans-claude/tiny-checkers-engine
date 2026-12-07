import json,os
from urllib.request import Request,urlopen
U=os.environ["MAKEFUN_ENV_URL"]
Q=[(r,2*c+(r&1)) for r in range(8) for c in range(4)];A={p:i for i,p in enumerate(Q)}
D=(-1,-1),(-1,1),(1,-1),(1,1)
S=[[A.get((r+dr,f+df),-1)for dr,df in D]for r,f in Q]
J=[[(A.get((r+dr,f+df),-1),A.get((r+2*dr,f+2*df),-1))for dr,df in D]for r,f in Q]
V=0,4,8,14,22,34,52,0;P=[V[r]+5-abs(2*f-7)for r,f in Q]
K=[10-abs(2*r-7)-abs(2*f-7)for r,f in Q]
R=[sum(1<<i for i,(r,f)in enumerate(Q)if r==k)for k in range(8)]
T={};n=B=0
class Stop(Exception):pass
def bits(x):
 while x:b=x&-x;yield b.bit_length()-1;x-=b
def caps(s,d):
 out=[]
 def walk(s,i,p,k):
  ext=False
  for z in(J[i]if k else[J[i][x]for x in((2,3)if d==0 else(0,1))]):
   m,l=z
   if m>=0 and l>=0 and not sum(s)>>l&1 and(s[(1-d)*2]|s[(1-d)*2+1])>>m&1:
    ext=True;t=[x&~(1<<i)&~(1<<m)for x in s];cr=not k and Q[l][0]==(7 if d==0 else 0)
    t[d*2+(k or cr)]|=1<<l
    if cr:out.append(p+(l,))
    else:walk(tuple(t),l,p+(l,),k)
  if not ext and len(p)>1:out.append(p)
 for i in bits(s[d*2]|s[d*2+1]):walk(s,i,(i,),bool(s[d*2+1]>>i&1))
 return out
def moves(s,d):
 c=caps(s,d)
 if c:return c
 out=[];occ=sum(s)
 for i in bits(s[d*2]|s[d*2+1]):
  for x in(range(4)if s[d*2+1]>>i&1 else((2,3)if d==0 else(0,1))):
   j=S[i][x]
   if j>=0 and not occ>>j&1:out.append((i,j))
 return out
def apply(s,d,p):
 k=bool(s[d*2+1]>>p[0]&1);t=list(s);t[d*2+k]&=~(1<<p[0])
 for a,b in zip(p,p[1:]):
  if abs(Q[a][0]-Q[b][0])==2:
   m=A[((Q[a][0]+Q[b][0])//2,(Q[a][1]+Q[b][1])//2)];t[(1-d)*2]&=~(1<<m);t[(1-d)*2+1]&=~(1<<m)
 cr=not k and Q[p[-1]][0]==(7 if d==0 else 0);t[d*2+(k or cr)]|=1<<p[-1];return tuple(t)
def ev(s,d):
 bm,bk,wm,wk=s;v=100*(bm.bit_count()-wm.bit_count())+320*(bk.bit_count()-wk.bit_count())
 v+=sum(V[r]*((bm&R[r]).bit_count()-(wm&R[7-r]).bit_count())for r in range(8))
 v+=sum(P[i]//3 for i in bits(bm))-sum(P[31-i]//3 for i in bits(wm))
 v+=sum(K[i]for i in bits(bk))-sum(K[i]for i in bits(wk))
 x=(bm|bk).bit_count()-(wm|wk).bit_count()
 v+=6*((bm&R[0]).bit_count()-(wm&R[7]).bit_count())+2*x*abs(x)
 return v*(1-2*d)
def order(d,ms,best=None):
 ms=sorted(ms,key=lambda p:(len(p),P[p[-1]if d==0 else 31-p[-1]]),reverse=True)
 if best in ms:ms.remove(best);ms.insert(0,best)
 return ms
def search(s,d,dep,al,be,ply):
 global n;n+=1
 if n>B:raise Stop
 ms=moves(s,d)
 if not ms:return-100000+ply
 if dep<=0:
  stand=ev(s,d)
  if abs(Q[ms[0][0]][0]-Q[ms[0][1]][0])<2 or ply>44:return stand
  best=stand;al=max(al,stand)
  for p in order(d,ms):
   v=-search(apply(s,d,p),1-d,0,-be,-al,ply+1);best=max(best,v);al=max(al,v)
   if al>=be:break
  return best
 key=(s,d,dep);hit=T.get(key);tm=None
 if hit:
  val,flag,tm=hit
  if flag==0 or(flag==1 and val>=be)or(flag==2 and val<=al):return val
 a0=al;best=-9**9;bp=None
 for q,p in enumerate(order(d,ms,tm)):
  ch=apply(s,d,p)
  if q==0:v=-search(ch,1-d,dep-1,-be,-al,ply+1)
  else:
   v=-search(ch,1-d,dep-1,-al-1,-al,ply+1)
   if al<v<be:v=-search(ch,1-d,dep-1,-be,-al,ply+1)
  if v>best:best=v;bp=p
  al=max(al,v)
  if al>=be:break
 T[key]=(best,0 if a0<best<be else 1 if best>=be else 2,bp)
 return best
def unsq(m):return tuple(A[(int(m[i+1])-1,"abcdefgh".index(m[i]))]for i in range(0,len(m),2))
def choose(pos,legal):
 global n,B;s=[0,0,0,0]
 for i,ch in enumerate(pos[:32]):
  if ch in"bBwW":s["bBwW".index(ch)]|=1<<i
 s=tuple(s);ps=[unsq(m)for m in legal]
 if len(ps)==1:return legal[0]
 d=0 if(s[0]|s[1])>>ps[0][0]&1 else 1
 pc=sum(x.bit_count()for x in s);B=(15000,23000,36000)[(pc<20)+(pc<12)]
 T.clear();n=0;best=ps[0]
 for dep in range(5,22):
  al=-9**9;cur=best
  try:
   for p in order(d,ps,best):
    v=-search(apply(s,d,p),1-d,dep-1,-9**9,-al,1)
    if v>al:al=v;cur=p
  except Stop:break
  best=cur
  if n>B//2:break
 return"".join("abcdefgh"[Q[i][1]]+str(Q[i][0]+1)for i in best)
def post(p,b):return json.load(urlopen(Request(U+p,json.dumps(b).encode(),{"content-type":"application/json"})))
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})
