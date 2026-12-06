import json,os,sys,urllib.request
# 32 dark squares, a1..h8 rank by rank. Pieces: 1/2 black man/king,
# -1/-2 white man/king. Search is negamax alpha-beta with capture
# quiescence, iterative deepening to a fixed node budget (no clock).
SQ=[];STEP=[];JUMP=[];VAL=[]
ADV=(0,3,6,11,18,28,44,0)
for i in range(32):
 y,x=i//4,(i%4)*2+(i//4)%2
 SQ.append("abcdefgh"[x]+str(y+1))
 def idx(x,y):
  return y*4+(x-y%2)//2 if 0<=x<8 and 0<=y<8 else -1
 STEP.append([idx(x+dx,y+dy) for dx,dy in ((-1,1),(1,1),(-1,-1),(1,-1))])
 JUMP.append([(idx(x+dx,y+dy),idx(x+2*dx,y+2*dy))
              for dx,dy in ((-1,1),(1,1),(-1,-1),(1,-1))])
 cen=(3-abs(2*x-7)//2)*2+(3-abs(2*y-7)//2)
 VAL.append((-(300+cen),-(100+ADV[7-y]+cen),0,100+ADV[y]+cen,300+cen))
DIRS={1:(0,1),-1:(2,3),2:(0,1,2,3),-2:(0,1,2,3)}
LIMIT=28000
nodes=0
TT={};HIST={}

def dfs(b,s,p,pos,path,taken,caps):
 found=False
 for d in DIRS[p]:
  mid,land=JUMP[pos][d]
  if land>=0 and not b[land] and b[mid]*s<0:
   found=True
   cap=b[mid];b[pos]=0;b[mid]=0
   crown=abs(p)==1 and land//4==(7 if s>0 else 0)
   b[land]=2*s if crown else p
   if crown or not dfs(b,s,p,land,path+(land,),taken+((mid,cap),),caps):
    caps.append((path+(land,),taken+((mid,cap),),crown))
   b[pos]=p;b[mid]=cap;b[land]=0
 return found

def gen(b,s):
 caps=[]
 for i,p in enumerate(b):
  if p*s>0:dfs(b,s,p,i,(i,),(),caps)
 if caps:
  caps.sort(key=lambda m:-len(m[1]));return caps
 quiet=[]
 for i,p in enumerate(b):
  if p*s>0:
   for d in DIRS[p]:
    j=STEP[i][d]
    if j>=0 and not b[j]:quiet.append(((i,j),(),False))
 return quiet

def make(b,m,s):
 path,taken,crown=m
 p=b[path[0]];b[path[0]]=0
 for sq,_ in taken:b[sq]=0
 b[path[-1]]=2*s if crown else p
 return p

def unmake(b,m,p):
 path,taken,crown=m
 b[path[-1]]=0;b[path[0]]=p
 for sq,cap in taken:b[sq]=cap

def ev(b,s):
 t=0
 for i,p in enumerate(b):t+=VAL[i][p+2]
 return s*(t+t//24)

def order(ms,ttm):
 if ttm in ms:ms.remove(ttm);ms.insert(0,ttm)
 elif len(ms)>1:ms.sort(key=lambda m:-HIST.get((m[0][0],m[0][-1]),0))
 return ms

def search(b,s,depth,alpha,beta,nc,ply):
 global nodes;nodes+=1
 if nodes>LIMIT:raise TimeoutError
 if nc>=40:return 0
 ms=gen(b,s)
 if not ms:return ply-100000
 if depth<=0 and not ms[0][1]:return ev(b,s)
 key=(bytes(x+2 for x in b),s,nc if nc>24 else 0)
 ent=TT.get(key);ttm=None
 if ent and ent[0]>=depth:
  _,val,flag,ttm=ent
  if flag==0:return val
  if flag<0:beta=min(beta,val)
  else:alpha=max(alpha,val)
  if alpha>=beta:return val
 elif ent:ttm=ent[3]
 best=-10**9;bm=None;a0=alpha
 for m in order(ms,ttm):
  p=make(b,m,s)
  v=-search(b,-s,depth-1,-beta,-alpha,0 if m[1] else nc+1,ply+1)
  unmake(b,m,p)
  if v>best:best,bm=v,m
  if v>alpha:alpha=v
  if alpha>=beta:
   k=(m[0][0],m[0][-1]);HIST[k]=HIST.get(k,0)+depth*depth
   break
 flag=0 if a0<best<beta else -1 if best<=a0 else 1
 TT[key]=(depth,best,flag,bm)
 return best

def choose(pos,legal):
 f=pos.split();b=[{'.':0,'b':1,'B':2,'w':-1,'W':-2}[c] for c in f[0]]
 s=1 if f[1]=='b' else -1;nc=int(f[2])
 global nodes;nodes=0;TT.clear();HIST.clear()
 best=None
 for depth in range(2,20):
  try:
   ms=order(gen(b,s),best);alpha=-10**9;cur=None
   for m in ms:
    p=make(b,m,s)
    v=-search(b,-s,depth-1,-10**9,-alpha,0 if m[1] else nc+1,1)
    unmake(b,m,p)
    if v>alpha:alpha,cur=v,m
   best=cur
  except TimeoutError:break
 move=''.join(SQ[i] for i in best[0]) if best else legal[0]
 return move if move in legal else legal[0]

def post(path,body):
 req=urllib.request.Request(os.environ['MAKEFUN_ENV_URL']+path,
  data=json.dumps(body).encode(),headers={'content-type':'application/json'})
 with urllib.request.urlopen(req) as r:return json.load(r)

if __name__=='__main__':
 g=post('/game',{})
 while g['status']!='done':
  while g['status']=='your_move':
   mv=g['legal_moves'][0] if len(g['legal_moves'])==1 else choose(g['position'],g['legal_moves'])
   g=post('/move',{'game':g['game'],'move':mv})
  print(g['game'],g.get('outcome'),g.get('reason'),file=sys.stderr)
  g=post('/game',{})
