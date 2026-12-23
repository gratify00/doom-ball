# HD arena geometry. Game units: x right, y up, z toward the camera. All shapes are collected as triangles.
import numpy as np, math
class Mesh:
    def __init__(s): s.v=[];s.t=[];s.m=[];s.sm=[];s.n=0
    def add(s,v,t,mat,smooth=False):
        v=np.asarray(v,float).reshape(-1,3);t=np.asarray(t,int).reshape(-1,3); s.v.append(v);s.t.append(t+s.n);s.m+= [mat]*len(t);s.sm+=[smooth]*len(t);s.n+=len(v)
    def quad(s,a,b,c,d,mat): s.add([a,b,c,d],[[0,1,2],[0,2,3]],mat)
    def done(s): return np.concatenate(s.v),np.concatenate(s.t),np.array(s.m),np.array(s.sm)
# ---- the U-shaped line the stands follow. d = distance back from the front wall
X0,X1,ZN,ZS,R=-53.,1013.,29.,640.,95.
Lw=ZS-(ZN+R); La=math.pi/2*R; Ln=(X1-X0)-2*R; TOTAL=2*Lw+2*La+Ln
def path(s,d=0.):
    """s along the front line -> (x,z, outward normal nx,nz)"""
    if s<=Lw: return X0-d,ZS-s,-1.,0.
    s-=Lw
    if s<=La: a=s/R; return X0+R-(R+d)*math.cos(a),ZN+R-(R+d)*math.sin(a),-math.cos(a),-math.sin(a)
    s-=La
    if s<=Ln: return X0+R+s,ZN-d,0.,-1.
    s-=Ln
    if s<=La: a=s/R; return X1-R+(R+d)*math.sin(a),ZN+R-(R+d)*math.cos(a),math.sin(a),-math.cos(a)
    s-=La; return X1+d,ZN+R+s,1.,0.
def sweep(M,prof,mat,s0=0.,s1=TOTAL,seg=150.,smooth=False):
    """prof: list of (d,y). Chopped into pieces so each can get its own patch of light picture"""
    cuts=[s0]
    marks=sorted({Lw,Lw+La,Lw+La+Ln,Lw+2*La+Ln}|{s0+seg*i for i in range(1,int((s1-s0)/seg)+1)})
    cuts+=[c for c in marks if s0+1<c<s1-1]+[s1]
    for a,b in zip(cuts,cuts[1:]):
        curved=(Lw-1<a and b<Lw+La+1) or (Lw+La+Ln-1<a and b<TOTAL-Lw+1); n=max(1,int(math.ceil((b-a)/(11 if curved else 75))))
        ss=np.linspace(a,b,n+1)
        for (d0,y0),(d1,y1) in zip(prof,prof[1:]):
            v=[];
            for q in ss:
                x,z,_,_=path(q,d0);v.append((x,y0,z)); x,z,_,_=path(q,d1);v.append((x,y1,z))
            t=[]
            for i in range(n): k=2*i; t+=[[k,k+3,k+1],[k,k+2,k+3]]
            M.add(v,t,mat,smooth)
def frame(s,d): x,z,nx,nz=path(s,d); return np.array([x,0,z]),np.array([-nz,0,nx]),np.array([nx,0,nz])   # position, along, outward
def obox(M,c,ax,ay,az,size,mat,bev=0.):
    """a box with (chamfered) edges, turned to the axes ax, ay, az"""
    h=np.array(size)/2; b=min(bev,h.min()*.49); B=np.stack([ax,ay,az])
    from itertools import product
    V=[];T=[]
    def poly(pts,n):
        pts=np.array(pts,float);nn=np.cross(pts[1]-pts[0],pts[2]-pts[0])
        if nn@np.array(n)<0: pts=pts[::-1]
        k=len(V);V.extend(pts);T.extend([[k,k+i,k+i+1] for i in range(1,len(pts)-1)])
    for a in range(3):
        u,w=(a+1)%3,(a+2)%3
        for s_ in(-1,1):
            q=[]
            for su,sw in((-1,-1),(1,-1),(1,1),(-1,1)): p=[0,0,0];p[a]=s_*h[a];p[u]=su*(h[u]-b);p[w]=sw*(h[w]-b);q.append(p)
            n=[0,0,0];n[a]=s_;poly(q,n)
        if b<=0: continue
        for su,sw in product((-1,1),(-1,1)):
            q=[]
            for sa,o in((-1,0),(1,0),(1,1),(-1,1)): p=[0,0,0];p[a]=sa*(h[a]-b);p[u]=su*(h[u]-(b if o else 0));p[w]=sw*(h[w]-(0 if o else b));q.append(p)
            n=[0,0,0];n[u]=su;n[w]=sw;poly(q,n)
    for sg in (product((-1,1),repeat=3) if b>0 else ()):
        q=[[sg[i]*(h[i]-(0 if i==j else b)) for i in range(3)] for j in range(3)];poly(q,sg)
    if np.linalg.det(B)<0: T=[q[::-1] for q in T]
    M.add(np.array(V)@B+c,T,mat)
EX,EY,EZ=np.eye(3)
def box(M,x,y,z,w,h,d,mat,bev=0.,ry=0.): c,s=math.cos(ry),math.sin(ry); obox(M,np.array([x,y,z],float),np.array([c,0,-s]),EY,np.array([s,0,c]),(w,h,d),mat,bev)
def tube(M,pts,r,mat,side=8,caps=True):
    P=np.array(pts,float);n=len(P);r=np.broadcast_to(r,(n,));V=[];T=[];U=None
    for i in range(n):
        t=P[min(i+1,n-1)]-P[max(i-1,0)];t/=np.linalg.norm(t)
        if U is None: U=np.cross(t,EY if abs(t[1])<.9 else EX)
        U=U-t*(U@t);U/=np.linalg.norm(U);W=np.cross(t,U)
        V+=[P[i]+r[i]*(math.cos(a)*U+math.sin(a)*W) for a in np.arange(side)*2*math.pi/side]
    for i in range(n-1):
        for j in range(side): a,b=i*side+j,i*side+(j+1)%side; T+=[[a,b,b+side],[a,b+side,a+side]]
    if caps:
        k=len(V);V+=[P[0],P[-1]]
        for j in range(side): T+=[[k,(j+1)%side,j],[k+1,(n-1)*side+j,(n-1)*side+(j+1)%side]]
    V=np.array(V);T=np.array(T);side_=T[:(n-1)*side*2]; nn=np.cross(V[side_[:,1]]-V[side_[:,0]],V[side_[:,2]]-V[side_[:,0]]); ax=P[side_[:,0]//side]; 
    if ((V[side_[:,0]]-ax)*nn).sum()<0: T=T[:,::-1]
    M.add(V,T,mat,True)
def cyl(M,x,y0,y1,z,r0,r1,mat,side=16): tube(M,[(x,y0,z),(x,y1,z)],[r0,r1],mat,side)
def truss(M,a,b,w,mat,n,r=1.6,up=EY):
    a,b=np.array(a,float),np.array(b,float);t=(b-a)/np.linalg.norm(b-a);s=np.cross(t,up);s/=np.linalg.norm(s);u=np.cross(s,t)
    C=[a*0+w/2*(i*s+j*u) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]
    for c in C: tube(M,[a+c,b+c],r,mat,6,False)
    for i in range(n):
        p,q=a+(b-a)*i/n,a+(b-a)*(i+1)/n
        for j in range(4):
            c0,c1=C[j],C[(j+1)%4]; tube(M,[p+c0,p+c1],r*.6,mat,4,False); tube(M,[p+(c0 if i%2 else c1),q+(c1 if i%2 else c0)],r*.6,mat,4,False)
