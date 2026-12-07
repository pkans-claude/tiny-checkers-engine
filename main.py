import json,os
from urllib.request import Request,urlopen
E=os.environ["MAKEFUN_ENV_URL"]
C=[(i//4,(i%4)*2+(i//4)%2) for i in range(32)];I={c:i for i,c in enumerate(C)};N=[];J=[]
for r,f in C:
 n=[];j=[]
 for dr,df in((-1,-1),(-1,1),(1,-1),(1,1)):
  a=I.get((r+dr,f+df),-1);b=I.get((r+2*dr,f+2*df),-1);n.append(a);j.append((a,b) if a>=0 and b>=0 else None)
 N.append(n);J.append(j)
A=[0,5,9,15,24,36,55,0];P=[A[r]+6-abs(2*f-7)for r,f in C]
R=[sum(1<<i for i,(r,f) in enumerate(C) if r==k) for k in range(8)]
T={};n=B=0
class Stop(Exception):pass
def bits(x):
 while x:b=x&-x;yield b.bit_length()-1;x-=b
def caps(s,d):
 out=[];own=s[d*2]|s[d*2+1]
 def dfs(s,i,p,k):
  found=False;occ=sum(s)
  for z in(J[i]if k else[J[i][x]for x in((2,3)if d==0 else(0,1))]):
   if z:
    m,l=z
    if occ>>m&1 and not occ>>l&1 and(s[(1-d)*2]|s[(1-d)*2+1])>>m&1:
     found=True;t=[x&~(1<<i)&~(1<<m)for x in s];cr=not k and C[l][0]==(7 if d==0 else 0);t[d*2+(k or cr)]|=1<<l
     if cr:out.append(p+(l,))
     else:dfs(tuple(t),l,p+(l,),k)
  if not found and len(p)>1:out.append(p)
 for i in bits(own):dfs(s,i,(i,),bool(s[d*2+1]>>i&1))
 return out
def moves(s,d):
 c=caps(s,d)
 if c:return c
 out=[];occ=sum(s)
 for i in bits(s[d*2]|s[d*2+1]):
  for x in(range(4)if s[d*2+1]>>i&1 else((2,3)if d==0 else(0,1))):
   j=N[i][x]
   if j>=0 and not occ>>j&1:out.append((i,j))
 return out
def apply(s,d,p):
 k=bool(s[d*2+1]>>p[0]&1);t=list(s);t[d*2+k]&=~(1<<p[0])
 for a,b in zip(p,p[1:]):
  if abs(C[a][0]-C[b][0])==2:
   m=I[((C[a][0]+C[b][0])//2,(C[a][1]+C[b][1])//2)];t[(1-d)*2]&=~(1<<m);t[(1-d)*2+1]&=~(1<<m)
 cr=not k and C[p[-1]][0]==(7 if d==0 else 0);t[d*2+(k or cr)]|=1<<p[-1];return tuple(t)
def ev(s,d):
 v=100*(s[0].bit_count()-s[2].bit_count())+315*(s[1].bit_count()-s[3].bit_count())
 for r in range(8):v+=A[r]*((s[0]&R[r]).bit_count()-(s[2]&R[7-r]).bit_count())
 x=(s[0]|s[1]).bit_count()-(s[2]|s[3]).bit_count();v+=x*abs(x);return v if d==0 else-v
def order(s,d,ms,best=None):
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
  if abs(C[ms[0][0]][0]-C[ms[0][1]][0])<2 or ply>40:return stand
  best=stand;al=max(al,stand)
  for p in order(s,d,ms):
   v=-search(apply(s,d,p),1-d,0,-be,-al,ply+1);best=max(best,v);al=max(al,v)
   if al>=be:break
  return best
 key=s[0]|s[1]<<32|s[2]<<64|s[3]<<96|d<<128|dep<<129;hit=T.get(key);tm=None
 if hit:
  val,flag,tm=hit
  if flag==0 or(flag==1 and val>=be)or(flag==2 and val<=al):return val
 a0=al;best=-10**9;bp=None
 for q,p in enumerate(order(s,d,ms,tm)):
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
def parse(pos):
 s=[0,0,0,0]
 for i,ch in enumerate(pos[:32]):
  if ch in"bBwW":s["bBwW".index(ch)]|=1<<i
 return tuple(s)
def sq(p):return"".join("abcdefgh"[C[i][1]]+str(C[i][0]+1)for i in p)
def unsq(m):return tuple(I[(int(m[i+1])-1,"abcdefgh".index(m[i]))]for i in range(0,len(m),2))
def choose(pos,legal):
 global n,B;s=parse(pos);ps=[unsq(m)for m in legal];d=0 if(s[0]|s[1])>>ps[0][0]&1 else 1
 if len(ps)==1:return legal[0]
 pc=sum(x.bit_count()for x in s);B=13000 if pc>=20 else 20000 if pc>=12 else 32000;best=ps[0];T.clear();n=0
 for dep in range(5,20):
  al=-10**9;cur=best
  try:
   for p in order(s,d,ps,best):
    v=-search(apply(s,d,p),1-d,dep-1,-10**9,-al,1)
    if v>al:al=v;cur=p
  except Stop:break
  best=cur
  if n>B//2:break
 return sq(best)
def post(p,b):return json.load(urlopen(Request(E+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})))
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})
