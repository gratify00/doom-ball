import sys,json; sys.path.insert(0,'..')
from geo import *
# ---------- layout ----------
STEP,RISE,ROWS=34.,20.,6; UD,UY,USTEP,URISE,UROWS=176.,194.,30.,27.,5
S=Mesh(); Rf=Mesh(); H=Mesh(); J=Mesh(); G=Mesh()   # static, roof, hoop, jumbotron, glowing strips
AISLE=[]; a=70.
while a<TOTAL-40: AISLE.append(a); a+=150.
W=8.5
near=lambda s: min(abs(s-q) for q in AISLE)
# lower bowl: front wall, then rows with a rounded nose
sweep(S,[(3,0),(0,1.5),(0,2.5)],'metal'); sweep(S,[(0,17.8),(-1.6,18.4),(-1.6,21.4),(-.6,22.4),(2.5,22.4),(2.5,20)],'trim')
for k in range(ROWS):
    d,y=k*STEP,RISE*(k+1); sweep(S,[(d+(2.5 if k==0 else -1.2),y),(d+STEP,y)],'tread')
    if k<ROWS-1: sweep(S,[(d+STEP,y),(d+STEP,y+RISE-4),(d+STEP-1.2,y+RISE-3.4),(d+STEP-1.2,y+RISE)],'riser')
top=RISE*ROWS; d6=ROWS*STEP
# concourse wall, lit doorways, and the upper deck hanging over it
sweep(S,[(d6,top),(d6,top+8)],'metal'); sweep(S,[(d6,top+8),(d6+3,top+10),(d6+3,UY-22)],'panel')
sweep(S,[(d6+3,UY-22),(UD+4,UY-20)],'panel'); sweep(S,[(UD+4,UY-20),(UD,UY-18),(UD,UY-17)],'trim'); sweep(S,[(UD,UY+1),(UD-1.6,UY+1.6),(UD-1.6,UY+4),(UD+3,UY+4),(UD+3,UY)],'trim')
for k in range(UROWS):
    d,y=UD+k*USTEP,UY+URISE*k; sweep(S,[(d+(3 if k==0 else -1),y),(d+USTEP,y)],'tread'); sweep(S,[(d+USTEP,y),(d+USTEP,y+URISE-4),(d+USTEP-1,y+URISE-3.4),(d+USTEP-1,y+URISE)],'riser')
dT=UD+UROWS*USTEP; yT=UY+URISE*UROWS
sweep(S,[(dT-1,yT),(dT+26,yT),(dT+26,yT+14),(dT+30,yT+16),(dT+34,yT+14)],'metal')
# end walls of the stands, facing the open side
def endcap(sv,flip):
    P=[(0,0),(0,20)]
    for k in range(ROWS): P+=[(k*STEP,RISE*(k+1)),((k+1)*STEP,RISE*(k+1))]
    P+=[(d6,top),(d6+3,UY-20),(UD+4,UY-20),(UD,UY-18)]
    q=[]
    for k in range(ROWS): q.append([(k*STEP,0),((k+1)*STEP,0),((k+1)*STEP,RISE*(k+1)+1),(k*STEP,RISE*(k+1)+1)])
    q.append([(d6,0),(dT+34,0),(dT+34,UY-20),(d6,UY-20)])
    q.append([(UD,UY-20),(dT+34,UY-20),(dT+34,UY+1),(UD,UY+1)])
    for k in range(UROWS): q.append([(UD+k*USTEP,UY),(dT+34,UY),(dT+34,UY+URISE*k+1),(UD+k*USTEP,UY+URISE*k+1)] if k else [(UD,UY-1),(dT+34,UY-1),(dT+34,UY+1),(UD,UY+1)])
    for pts in q:
        v=[(path(sv,d)[0],y,path(sv,d)[1]) for d,y in pts]; S.quad(*(v if flip else v[::-1]),'panel')
endcap(0.,False);endcap(TOTAL,True)
# aisles: half steps, glowing edges, handrails
for sa in AISLE:
    for k in range(ROWS):
        p,al,out=frame(sa,k*STEP+STEP-7); obox(S,p+EY*(RISE*(k+1)+RISE/4),al,EY,out,(W*2,RISE/2,14),'step',.6)
        if k<ROWS: obox(G,p+EY*(RISE*(k+1)+RISE/2+.1)-out*6.6,al,EY,out,(W*2-1,.5,.7),'warm')
        for sg in(-1,1): pp,al,out=frame(sa+sg*W*(1+k*0),k*STEP+3); 
    P=[frame(sa,k*STEP+10)[0]+EY*(RISE*(k+1)+17) for k in range(1,ROWS)]; tube(S,P,.9,'chrome',8)
    for p in P[::2]: tube(S,[p-EY*17,p],.8,'chrome',6)
    for k in range(UROWS):
        p,al,out=frame(sa,UD+k*USTEP+USTEP-6); obox(S,p+EY*(UY+URISE*k+URISE/4),al,EY,out,(W*2,URISE/2,12),'step',.6); obox(G,p+EY*(UY+URISE*k+URISE/2+.1)-out*5.6,al,EY,out,(W*2-1,.5,.7),'warm')
# doorways in the concourse wall and wall fins between them
for i,sa in enumerate(AISLE):
    p,al,out=frame(sa,d6+2.4)
    obox(G,p+EY*(top+20)-out*.2,al,EY,out,(30,32,1.),'door'); obox(S,p+EY*(top+38)-out*1.,al,EY,out,(40,4,6),'trim',.8)
    for sg in(-1,1): obox(S,p+al*sg*18+EY*(top+20)-out*1,al,EY,out,(4,38,6),'trim',.8)
    for q in(50,75,100):
        if sa+q<TOTAL-10: p2,al2,o2=frame(sa+q,d6+2); obox(S,p2+EY*(top+23),al2,EY,o2,(3,30,5),'metal',.6); 
# glass balustrades: rails and posts (the glass itself is made in the game)
for d,y,h in((-0.2,22.4,8),(UD+.4,UY+4,9)):
    n=int(TOTAL/38)
    for i in range(n+1): p,al,out=frame(min(i*TOTAL/n,TOTAL),d); obox(S,p+EY*(y+h/2),al,EY,out,(1.2,h,1.6),'chrome')
    for c in range(0,1):
        pts=[]
        for s_ in np.concatenate([np.linspace(0,Lw,4),np.linspace(Lw,Lw+La,14)[1:],np.linspace(Lw+La,Lw+La+Ln,5)[1:],np.linspace(Lw+La+Ln,TOTAL-Lw,14)[1:],np.linspace(TOTAL-Lw,TOTAL,4)[1:]]): pts.append(frame(s_,d)[0]+EY*(y+h))
        for a_,b_ in zip(pts,pts[1:]): tube(S,[a_,b_],.9,'chrome',7,False)
# neon: under every nose, and trims
cols=['cyan','pink','violet']
for k in range(1,ROWS): sweep(G,[(k*STEP-.6,RISE*(k+1)-4.6),(k*STEP-.6,RISE*(k+1)-3.7)],cols[k%3])
sweep(G,[(-1.7,17.2),(-1.7,18.2)],'cyan'); sweep(G,[(UD-1.7,UY+.4),(UD-1.7,UY+1.4)],'pink'); sweep(G,[(UD-.1,UY-18),(UD-.1,UY-17)],'cyan')
sweep(G,[(d6+2.6,UY-24),(d6+2.6,UY-22.6)],'violet')
for k in range(1,UROWS): sweep(G,[(UD+k*USTEP-.6,UY+URISE*k-4.4),(UD+k*USTEP-.6,UY+URISE*k-3.7)],cols[(k+1)%3])
# ---------- the deck around the court ----------
def floorq(x0,x1,z0,z1,mat='deck',y=-.6,n=170):
    nx,nz=max(1,int((x1-x0)/n)),max(1,int((z1-z0)/n)); X=np.linspace(x0,x1,nx+1);Z=np.linspace(z0,z1,nz+1)
    for i in range(nx):
        for j in range(nz): S.quad((X[i],y,Z[j]),(X[i],y,Z[j+1]),(X[i+1],y,Z[j+1]),(X[i+1],y,Z[j]),mat)
floorq(-400,0,20,760);floorq(960,1360,20,760);floorq(0,960,-20,6);floorq(0,960,534,760)
# front lip of the platform: stepped edge with trim
for y0,y1,z0,m in((-.6,-7,760,'trim'),(-7,-10,756,'metal'),(-10,-46,750,'panel')):
    for x in range(-400,1360,160): S.quad((x,y0,z0),(x,y1,z0),(x+160,y1,z0),(x+160,y0,z0),m)
box(G,480,-8.4,757.5,1760,1.6,1.4,'pink')
for x in(-330,-130,1090,1290): box(S,x,-4,735,26,9,30,'metal',2.)
# ---------- sideline gear ----------
def table(x0,x1,z):
    c=(x0+x1)/2;w=x1-x0; box(S,c,21,z,w+4,2.4,22,'gloss',.7); box(S,c,10.5,z-8.5,w,19,2.5,'panel',.5); box(S,c,1.2,z,w+6,2.4,24,'metal',.6)
    box(G,c,2.9,z+6,w,.7,.7,'cyan')
    for x in np.arange(x0+22,x1-10,44.):
        box(S,x,28,z-2,20,11.5,1.2,'gloss',.5); box(G,x,28,z-1.0,18.4,9.8,.3,'screen'); box(S,x,22.8,z-1,8,1.2,6,'metal',.3); cyl(S,x+15,22,31,z+2,.35,.35,'chrome',6); S_=(x+15,31.6,z+2); tube(S,[(x+15,31,z+2),(x+14,33.4,z-.5)],[.9,1.1],'metal',8)
table(318,642,566)
def chair(x,z,mat):
    box(S,x,10,z,13,2.6,12,mat,1.1); box(S,x,19,z+6.4,13,14,2.4,mat,1.1); 
    for sx in(-5.4,5.4): tube(S,[(x+sx,0,z-5),(x+sx,9,z-4)],.6,'chrome',6); tube(S,[(x+sx,0,z+7),(x+sx,12,z+6)],.6,'chrome',6)
for x in np.arange(112,280,18.): chair(x,574,'seatA')
for x in np.arange(684,852,18.): chair(x,574,'seatB')
for x0,x1,c in((104,284,'pink'),(676,856,'cyan')): box(S,(x0+x1)/2,.6,574,x1-x0,1.2,34,'metal',.4); box(G,(x0+x1)/2,1.4,558,x1-x0,.6,.8,c)
for x in(76,884):       # coolers and ball racks
    cyl(S,x,0,17,580,7,7.6,'seatA' if x<480 else 'seatB',18);cyl(S,x,17,20,580,8.2,8.2,'white',18);cyl(S,x,20,22,580,2.2,2.2,'metal',10)
for x in(20,940):
    for sx in(-16,16):
        for zz in(572,588): tube(S,[(x+sx,0,zz),(x+sx,30,zz)],.9,'chrome',6)
    for y in(8,21):
        for zz in(574,586): tube(S,[(x-16,y,zz),(x+16,y,zz)],.7,'chrome',6)
for sx,x in((-1,-150),(1,1110)):     # speaker towers and light boxes near the camera corners
    for i,(y,h) in enumerate(((17,32),(48,28),(75,24))): box(S,x,y+1,655,44-i*4,h,30-i*2,'metal',2.2); 
    for y,r in((17,11),(48,9.5),(75,8)):
        for q in(-1,1)if y>17 else(0,): 
            tube(S,[(x+q*10,y+1,670-(0 if y<20 else 1)),(x+q*10,y+1,671.2)],[r,r],'chrome',18); tube(S,[(x+q*10,y+1,671),(x+q*10,y+1,670.0)],[r*.86,r*.3],'rubber',18)
VIP=[]
for sx,mt in((-1,'seatA'),(1,'seatB')):
    cx=480+sx*395
    box(S,cx,2,652,150,4,92,'metal',1.); box(G,cx,3.2,605.4,150,.7,.7,'pink' if sx<0 else 'cyan')
    for r_ in range(3):
        for i in range(7): x=cx-60+i*20; z=622+r_*28; chair(x,z,mt); VIP.append((x,z))
    for q in(-1,1): 
        for z in(608,650,692): cyl(S,cx+q*82,0,17,z,1.3,1.1,'chrome',8); cyl(S,cx+q*82,0,1.4,z,4.5,3.5,'metal',12)
        tube(S,[(cx+q*82,15.5-3*math.sin(t*math.pi*2)**2,608+84*t) for t in np.linspace(0,1,17)],1.1,'seatA' if sx<0 else 'seatB',7)
for x in np.arange(362,620,44.): chair(x-10,589,'gloss'); VIP.append((x-10,588))
# hover-crane camera on the sideline
box(S,250,5,640,40,8,28,'metal',2);cyl(S,250,8,46,640,5,3.4,'chrome',14);tube(S,[(250,46,640),(300,66,610),(338,70,590)],[2.4,2,1.6],'trim',10);box(S,346,68,586,14,9,10,'gloss',1.6);tube(S,[(350,68,582),(355,67,575)],[3.4,4],'metal',14)
# ---------- roof: ribs, trusses, lights ----------
ribs=[]
for s_ in np.linspace(60,TOTAL-60,17):
    p,al,out=frame(s_,dT+30); c=np.array([480,0,250.]); inn=c-p;inn[1]=0;inn/=np.linalg.norm(inn); Lh=np.linalg.norm((c-p)[[0,2]])
    P=[p+EY*y+inn*q for q,y in((0,yT),(-6,yT+70),(20,yT+150),(90,yT+215),(200,yT+250),(Lh-230,yT+262))]
    from numpy import interp
    tt=np.linspace(0,5,16);P=np.array([[np.interp(t,range(6),[q[i] for q in P]) for i in range(3)] for t in tt])
    P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4; tube(Rf,P,np.linspace(9,4.5,16),'metal',8); tube(G,P+inn*0-EY*0+inn*[9.3],.9,'violetR',4,False)
ring=[(480+240*math.cos(a),yT+262,250+215*math.sin(a)) for a in np.linspace(0,2*math.pi,49)]; tube(Rf,ring,7,'metal',10,False); tube(G,[(x,y-8,z) for x,y,z in ring],1.6,'cyanR',6,False)
LX=[]
for z in(70,430): truss(Rf,(-120,430,z),(1080,430,z),22,'chrome',30)
for x in(60,340,620,900): truss(Rf,(x,430,70),(x,430,430),18,'chrome',10)
for x in(-120,1080):
    for z in(70,430): tube(Rf,[(x,430,z),(x,yT+240,z)],1.2,'chrome',5)
for z in(70,430):
    for x in np.arange(-80,1081,96.7): LX.append((float(x),412.,float(z)))
for x,y,z in LX: box(Rf,x,420,z,9,6,13,'metal',1.2); tube(Rf,[(x,417,z),(x,409,z)],[5.5,7.5],'metal',12); tube(G,[(x,409.2,z),(x,408.8,z)],[6.6,6.6],'lampR',12)
# ---------- hoop (built for the left basket, ring center at 0,0) ----------
def hoop():
    RH=95.   # lifted by 5 afterwards, so the ring ends up at 100
    box(H,-96,5,0,52,10,60,'metal',2.4); box(H,-100,14,0,40,10,44,'pad',3.4); box(H,-71,17,0,7,26,50,'pad',3.)
    for z in(-24,24):
        for x in(-116,-78): tube(H,[(x,2.4,z-3.4),(x,2.4,z+3.4)],2.6,'rubber',14)
    def bez(P,n=26):
        P=np.array(P,float); out=[]
        for t in np.linspace(0,len(P)-1,n):
            i=min(int(t),len(P)-2);f=t-i;p0,p1,p2,p3=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,len(P)-1)]; out.append(.5*(2*p1+(p2-p0)*f+(2*p0-5*p1+4*p2-p3)*f*f+(3*p1-p0-3*p2+p3)*f**3))
        return np.array(out)
    for z in(-9,9):
        C=bez([(-98,18,z),(-103,58,z),(-95,104,z),(-72,131,z*.9),(-44,133,z*.8),(-29,124,z*.8)]); tube(H,C,np.linspace(4.6,2.8,26),'paint',12)
        tube(G,C+np.array([0,0,4.3*np.sign(z)]),.75,'pinkH',5,False)
        for t in(4,8,12,16,20): pass
    for i in(4,8,12,16,20,24): tube(H,[(C[i][0],C[i][1],-9),(C[i][0],C[i][1],9)],1.5,'chrome',8)
    for z in(-9,9): tube(H,[(-82,24,z*.4),(-92,92,z*.4)],[2.8,2.2],'chrome',10); tube(H,[(-84,40,z*.4),(-88,70,z*.4)],3.4,'metal',10)
    # board frame with rounded padding along the bottom, brackets and bolts
    X=-24.5
    for y in(140,88): box(H,X,y,0,4.2,3.4,80,'chrome',1)
    for z in(-39,39): box(H,X,114,z,4.2,55,3.4,'chrome',1)
    box(H,X,86.6,0,6.4,5,83,'pad',2); 
    for z in(-40.2,40.2): box(H,X,96,z,6.4,20,4.4,'pad',1.9)
    for y in(100,128):
        for z in(-14,14): tube(H,[(X-3,y,z),(-36,122,z*.5)],1.5,'chrome',8); box(H,X-2.6,y,z,2,6,6,'chrome',.7)
    box(H,-19.4,RH-1,0,8,5,13,'paint',1.); box(H,-23,RH-2,0,3,13,17,'chrome',.9)
    for z in(-6,6):
        tube(H,[(-20,RH-3,z),(-9,RH-1.6,z*1.6)],1.,'paint',8)
        for y in(RH-6,RH+3): tube(H,[(-21.6,y,z),(-20.6,y,z)],1.,'chrome',6)
    tor=[(15.4*math.cos(a),RH,15.4*math.sin(a)) for a in np.linspace(0,2*math.pi,41)]; tube(H,tor,1.35,'rim',10,False)
    for a in np.arange(12)*math.pi/6: tube(H,[(15.4*math.cos(a+q),RH-1.6-1.2*math.sin(math.pi*(q+.08)/.16),15.4*math.sin(a+q)) for q in(-.08,-.03,.03,.08)],.35,'rim',5,False)
    # shot clock on top
    box(H,-25,154,0,9,18,30,'gloss',1.6); 
    for z in(-9,9): tube(H,[(-25,140,z),(-25,146,z)],1.1,'chrome',6)
hoop()
for v_ in H.v: v_[:,1]+=5
box(H,-96,3.5,0,60,7,68,'metal',2.)
MATS=dict(metal=(.085,.085,.13,.55),panel=(.10,.085,.17,.45),trim=(.17,.16,.25,.7),tread=(.075,.07,.11,.15),riser=(.12,.10,.19,.2),step=(.14,.13,.2,.2),chrome=(.45,.46,.52,1.),deck=(.055,.055,.085,.6),gloss=(.03,.03,.045,1.),rubber=(.03,.03,.035,.2),seatA=(.5,.05,.22,.45),seatB=(.03,.28,.45,.45),white=(.7,.7,.75,.5),pad=(.30,.03,.16,.4),paint=(.55,.03,.12,.9),rim=(.95,.22,.03,.7))
GL=dict(cyan=(.10,.85,1.),pink=(1.,.12,.55),violet=(.45,.2,1.),warm=(1.,.62,.28),door=(.55,.42,1.),screen=(.25,.6,1.),violetR=(.45,.2,1.),cyanR=(.1,.85,1.),lampR=(1.,.93,.85),pinkH=(1.,.10,.32))
POWER=dict(cyan=9,pink=9,violet=9,warm=5,door=2.2,screen=2.,violetR=9,cyanR=14,lampR=30,pinkH=8)
# ---------- where fans stand ----------
fans=[]; rng=np.random.default_rng(5)
for lvl,(rows,d0,st,y0,ri) in enumerate(((ROWS,0,STEP,RISE,RISE),(UROWS,UD,USTEP,UY,URISE))):
    for k in range(rows):
        s_=9+(k%2)*8
        scale_=1.
        while s_<TOTAL-6:
            d=d0+k*st+st*.46; _,_,nx,nz=path(s_,0); pitch=17.5
            if (Lw<s_<Lw+La) or (TOTAL-Lw-La<s_<TOTAL-Lw): pitch=17.5*R/(R+d)
            if near(s_)>W+7 and rng.random()<(.965 if lvl==0 else .90):
                x,z,nx,nz=path(s_,d+rng.uniform(-2,2)); fans.append([round(x,1),round(y0+k*ri,1),round(z,1),round(math.atan2(-nx,-nz),3),lvl*6+k])
            s_+=pitch+rng.uniform(-1.2,1.2)
for x,z in VIP:
    if rng.random()<.93: fans.append([round(float(x),1),7. if z>600 else 5.,round(float(z),1),3.1416,20])
if __name__=='__main__': print({n:len(m.done()[1]) for n,m in dict(S=S,Rf=Rf,H=H,G=G).items()},'fans',len(fans),'TOTAL',TOTAL)
