from gear import *
import sys
S=int(sys.argv[1]) if len(sys.argv)>1 else 2048
G1,G2,G3,CR,HORN,OR=[hexc(h) for h in(0x3fae3a,0x1f7a35,0x8fdc4a,0xf3e6a6,0xf6ead0,0xff8a1f)]
# ---- body: one continuous muscular shape, tail included ----
pel=U(.1,ell((0,.02,.98),(.29,.23,.2)),ell((0,.0,1.08),(.30,.24,.2)))
tailp=[(0,.12,.98),(0,.40,.84),(0,.68,.66),(.03,.94,.56),(.12,1.16,.60),(.24,1.30,.74)]; tail=chain(tailp,[.20,.165,.125,.088,.055,.022],.05)
pec=mir(ell((.145,-.165,1.46),(.165,.10,.115),(0,.15,0))); lat=mir(ell((.27,.03,1.36),(.13,.17,.22))); trap=mir(cap((.06,.05,1.72),(.33,.02,1.585),.115,.105))
torso=U(.10,pel,ell((0,-.03,1.17),(.295,.25,.2)),ell((0,-.0,1.40),(.33,.235,.25)),lat,trap,mir(sph((.375,.0,1.545),.135))); torso=U(.05,torso,pec)
neck=U(.08,cap((0,.03,1.55),(0,-.0,1.98),.215,.215),mir(cap((.12,-.12,1.60),(.17,.0,1.95),.05,.06)))
bodyf=U(.09,torso,neck,tail)
# ---- head ----
cran=ell((0,.05,2.28),(.345,.335,.285)); sn=ell((0,-.40,2.155),(.265,.33,.175)); nose=ell((0,-.655,2.205),(.185,.115,.105)); bridge=cap((0,-.18,2.36),(0,-.62,2.275),.13,.09)
brow=mir(U(.05,cap((.105,-.335,2.525),(.225,-.280,2.565),.044,.056),cap((.225,-.275,2.572),(.335,-.10,2.475),.056,.036))); chk=mir(ell((.235,-.09,2.085),(.13,.19,.135))); jaw=U(.1,ell((0,-.33,1.965),(.225,.325,.105)),ell((0,-.0,2.0),(.25,.2,.14)))
chin=ell((0,-.60,1.935),(.11,.07,.06)); nost=mir(U(.03,sph((.105,-.715,2.275),.052)))
H0=U(.09,cran,sn,bridge,jaw,chk); H0=U(.05,H0,nose,brow,chin); H0=U(.035,H0,nost)
zm=lambda P: 2.012+.20*ss(-.36,-.02,P[:,1])**1.3*1.0+.018*np.cos(P[:,0]*9)-.02
def cav(P):
    y=P[:,1]; g=.050*ss(-.005,-.20,y)+.018*ss(-.3,-.6,y); return smax(np.abs(P[:,2]-zm(P)+.012)-g,y+.015,.02)
lipr=lambda P: -.022*np.exp(-((np.abs(P[:,2]-zm(P)+.012)-(.050*ss(-.005,-.20,P[:,1])+.018*ss(-.3,-.6,P[:,1]))-.022)/.020)**2)*ss(.03,-.08,P[:,1])     # rounded lips
eyeC=(.178,-.262,2.385); eyeR=.142; E=sph(eyeC,eyeR)
lidS=sph(eyeC,eyeR+.024); d=A(.30,-1,.05); d/=np.linalg.norm(d)
def opening(P):        # the almond between the lids
    Q=P-A(*eyeC); up=Q[:,2]-.098+.10*Q[:,0]+3.2*Q[:,0]**2; lo=-Q[:,2]-.088+2.0*Q[:,0]**2; return smax(smax(up,lo,.05),-(Q@d)+.0,.02)
sock=mir(sph(eyeC,eyeR+.006)); nh=mir(ell((.112,-.765,2.285),(.026,.04,.020),(0,0,.5)))
wr=lambda P:.007*np.sin((P[:,1]*46+np.abs(P[:,0])*9))*ss(-.18,-.30,P[:,1])*ss(-.60,-.50,P[:,1])*ss(2.24,2.31,P[:,2])*ss(.17,.08,np.abs(P[:,0]))   # snout wrinkles
def headf(P):
    h=H0(P)+lipr(P)+wr(P); lids=mir(lambda Q:smax(lidS(Q),-opening(Q),.012))(P); h=smin(h,lids,.03); h=smax(h,-smax(cav(P),-(H0(P)+.10),.01),.012)
    h=smax(h,-np.maximum(mir(E)(P)-.004,mir(opening)(P)-.0),.006); return smax(h,-nh(P),.02)
def paintskin(P,N):
    n=fbm(P,3.2,4,3); C=np.tile(G1,(len(P),1)); up=ss(.1,.9,N[:,2])*.6+ss(.0,.9,N[:,1])*.7
    C=mix(C,G2,np.clip(up+.5*n,0,1)*.85); st=ss(.35,.62,np.sin(P[:,2]*21+P[:,1]*13+3.2*fbm(P,2.2,2,9))+.35*n)*ss(-.15,.25,N[:,1]+.35*np.abs(N[:,0])+.25*N[:,2]); C=mix(C,G2*.62,st*.8)
    C=mix(C,G3,ss(.15,.6,noise(P,7,5))*.28); return C,n
def headpaint(P,N):
    C,n=paintskin(P,N); ax=np.abs(P[:,0]); m=zm(P)-.012
    cream=ss(m-.0,m-.05,P[:,2])*ss(.05,-.10,P[:,1])+ss(1.95,1.88,P[:,2])*ss(.0,-.12,P[:,1]); C=mix(C,CR,np.clip(cream+.2*n*cream,0,1))
    C=mix(C,G3,.75*ss(-.42,-.66,P[:,1])*ss(m,m+.03,P[:,2])*(1-.3*n)); C=mix(C,G3*A(1.05,1.02,.8),ss(.075,.02,np.abs(lidS(P*A(1,1,1)*np.where(P[:,:1]<0,A(-1,1,1),A(1,1,1)))))*.55)
    C=mix(C,hexc(0xff7a5a),.22*np.exp(-((ax-.25)**2+(P[:,1]+.16)**2+(P[:,2]-2.16)**2)/.006))
    ins=ss(-.018,-.030,H0(P)+lipr(P))*(cav(P)<.02); C=mix(C,hexc(0x7a1022),ins); C=mix(C,hexc(0x2a0610),ss(-.06,-.10,H0(P))*(cav(P)<.03)); C=mix(C,hexc(0x123a18),ss(.012,-.004,nh(P)))
    r=.52-.10*ss(.2,.8,n); r=r*(1-ins)+.25*ins; return C,r
# ---- arms & hands ----
sh,el,wrp=A(.405,.0,1.535),A(.575,.045,1.235),A(.665,-.075,.985); hd=A(.695,-.125,.865)
def armf0():
    fs=[ell((.425,.0,1.505),(.115,.12,.145),(0,-.45,0)),cap(sh,el,.095,.074),ell((.475,-.035,1.40),(.080,.082,.125),(0,-.5,0)),ell((.515,.055,1.385),(.07,.07,.12),(0,-.5,0)),cap(el,wrp,.080,.060),ell((.605,.0,1.165),(.083,.080,.115),(-.3,-.35,0))]
    return U(.05,*fs)
arm0=armf0(); band=lambda P:smax(cap(wrp-(wrp-el)*.42,wrp-(wrp-el)*.08,.086,.078)(P)-.004*np.sin(P[:,2]*150),-(P-(wrp-(wrp-el)*.42))@((wrp-el)/np.linalg.norm(wrp-el)),.02); band2=lambda P:smax(band(P),(P-(wrp-(wrp-el)*.08))@((wrp-el)/np.linalg.norm(wrp-el)),.02)
palm=ell(hd,(.082,.062,.095),(.35,-.15,0)); FN=[]; TIPS=[]
for k,(oy,ln) in enumerate(((-.056,.092),(-.004,.102),(.046,.088))):
    b=hd+A(.012,oy*.95-.012,-.062);m=b+A(.012,oy*.25-.022,-ln*.62);e=m+A(-.018,-.030,-ln*.50); FN+=[cap(b,m,.034,.031),cap(m,e,.031,.027),sph(m,.034)]; TIPS.append((e,A(-.014,-.026,-.050)))
b=hd+A(-.030,-.052,.012);m=b+A(-.030,-.058,-.032);e=m+A(-.004,-.030,-.048); FN+=[cap(b,m,.040,.033),cap(m,e,.033,.028)]; TIPS.append((e,A(.0,-.018,-.048)))
hand=U(.022,palm,U(.012,*FN)); claws=U(.004,*[cap(a+d_*.2,a+d_*1.25,.021,.004) for a,d_ in TIPS]); arm=U(.004,U(.045,arm0,cap(wrp,hd,.06,.06),hand),band2); armall=U(.002,arm,claws)
def armpaint(P,N):
    Q=np.where(P[:,:1]<0,P*A(-1,1,1),P); C,n=paintskin(P,N); C=mix(C,CR,ss(.2,.8,-N[:,1]-.5*np.sign(P[:,0])*N[:,0])*ss(1.0,.9,P[:,2])*.0+.0); C=mix(C,G3,ss(.98,.84,Q[:,2])*.5); r=np.full(len(P),.5,F)
    c=claws(Q)<.004; c&=(hand(Q)>-.003); C[c]=HORN*(.75+.25*ss(-.01,.004,claws(Q[c])))[:,None]; r[c]=.28
    w=ss(.005,.002,band2(Q)); C=mix(C,hexc(0xe0242c),w); t=((P-(wrp*A(1,1,1)))*0); u=(Q-el)@((wrp-el)/np.linalg.norm(wrp-el))/np.linalg.norm(wrp-el); C=mix(C,hexc(0xffd23d),w*ss(.05,.03,np.abs(u-.75))); return C,r*(1-w)+.9*w
# ---- parts ----
parts=[]
def scat(f,lo,hi,h,size,seed):
    v,t,_,_=marching_cubes(grid(f,lo,hi,h),0,spacing=(h,)*3); return poisson((v+np.array(lo)).astype(F),size,seed)
BB=((-.56,-.42,.44),(.56,1.42,2.12)); hb=((-.42,-.84,1.80),(.42,.44,2.66))
hs=scat(headf,*hb,.011,lambda P:.016+.030*ss(-.35,.25,P[:,1])*ss(2.2,2.4,P[:,2])+.014*ss(-.2,.2,P[:,1])+.012*ss(-.25,-.6,P[:,1])*ss(2.28,2.36,P[:,2]),2)
bs=scat(bodyf,*BB,.016,lambda P:.026+.020*ss(.0,.3,P[:,1]),3); as_=scat(armall,(.22,-.32,.60),(.86,.24,1.72),.011,lambda P:.017+.014*ss(1.2,1.5,P[:,2]),4); ls=np.concatenate([scat(cap((s*.18,0,1.1),(s*.2,.04,.4),.13,.09),(s*.2-.2,-.25,.3),(s*.2+.2,.3,1.2),.02,lambda P:np.full(len(P),.026,F),5) for s in(1,-1)])
Hs,Bs,As,Ls=[scales(x,.30,.62) for x in(hs,bs,as_,ls)]
def hdet(P,N):
    m=(cav(P)<.012); Q=np.where(P[:,:1]<0,P*A(-1,1,1),P); lid=ss(.0,.02,np.abs(lidS(Q))) ; return .0080*Hs(P)*(~m)*(.35+.65*lid)+.0012*fbm(P,60,2)+m*.004*np.sin(P[:,1]*120)*.4
def bdet(P,N):
    fr=ss(-.25,-.6,N[:,1])*ss(.16,.10,np.abs(P[:,0]))*(P[:,2]>1.5); pl=np.abs(np.sin(P[:,2]*46)); return .0095*Bs(P)*(1-fr)+fr*.010*ss(0,.35,pl)
def bpaint(P,N): C,n=paintskin(P,N); fr=ss(-.15,-.6,N[:,1])*ss(.18,.11,np.abs(P[:,0])); C=mix(C,CR,fr); return C,.5-.08*n
adet=lambda P,N:(.0070*As(np.where(P[:,:1]<0,P*A(-1,1,1),P))*(claws(np.where(P[:,:1]<0,P*A(-1,1,1),P))>.004)*(band2(np.where(P[:,:1]<0,P*A(-1,1,1),P))>.006)+.003*np.abs(np.sin(np.arctan2(P[:,1],np.abs(P[:,0])-.63)*24))*(band2(np.where(P[:,:1]<0,P*A(-1,1,1),P))<.004))
ldet=lambda P,N:.0085*Ls(P)
pal=dict(jersey=0xe0242c,jersey2=0x8f0f1c,trim=0xffd23d,num=0xffffff,numline=0x2a0508,shorts=0xe0242c,shorts2=0x8f0f1c,sock=0xf6f3ec,shoe=dict(base=0xf4f0e6,acc=0xe0242c,dark=0x20242e,trim=0xffd23d,sole=0xfaf7ee,lace=0xffd23d))
neckcut=U(.05,cap((0,-.36,1.66),(0,.0,1.80),.115,.17),cap((0,.0,1.80),(0,.42,1.86),.19,.15),cap((0,.03,1.76),(0,.0,2.3),.268,.36)); armcut=mir(U(.06,cap((.43,-.4,1.50),(.43,.4,1.50),.115,.115),cap((.56,-.4,1.44),(.56,.4,1.44),.16,.16),cap((.47,-.4,1.60),(.47,.4,1.60),.10)))
jer,jf=tank(pal,lambda P:U(.09,torso,neck)(P),'99',neckcut,armcut)
tailhole=lambda P: cap((0,.1,.98),(0,.6,.76),.19,.15)(P)
hidden=lambda c:(jf(c.astype(F))<-.012)|((c[:,2]<1.12)&(pel(c.astype(F))<.02)&(tail(c.astype(F))>-.03))
parts.append(Part('Head',headf,*hb,.0095,8000,headpaint,hdet,'skin',1.75))
parts.append(Part('Torso',bodyf,*BB,.0135,3000,bpaint,bdet,'skin',.9,hidden)); parts.append(jer)
for tag,s in(('L',-1),('R',1)):
    m=(lambda f:f) if s>0 else flipx; lo,hi=((.24,-.34,.60),(.86,.24,1.72)) if s>0 else((-.86,-.34,.60),(-.24,.24,1.72))
    parts.append(Part('Arm_'+tag,m(armall),lo,hi,.0095,2600,armpaint,adet,'skin',1.1))
    c=A(eyeC[0]*s,*eyeC[1:]); look=A(.10*s-.0,-1,-.02);look/=np.linalg.norm(look)
    def ep(P,N,c=c,look=look):
        q=(P-c);q/=np.linalg.norm(q,axis=1,keepdims=True);a=np.arccos(np.clip(q@look,-1,1)); u=np.cross(look,A(0,0,1));u/=np.linalg.norm(u);w=np.cross(u,look);x,y=q@u,q@w;th=np.arctan2(y,x)
        fib=.5+.5*np.sin(th*38+4*np.sin(th*7))*np.sin(th*23+1); C=np.tile(hexc(0xfbf8f0),(len(P),1)); C=mix(C,hexc(0xffb9a0),.35*ss(.75,1.25,a)); I=mix(np.tile(hexc(0xffb01f),(len(P),1)),hexc(0xd94a06),ss(.25,.52,a)*.8+.25*fib*ss(.2,.4,a)); I=mix(I,hexc(0xffe66b),.6*np.exp(-((a-.27)/.05)**2))
        I=mix(I,hexc(0x4a1402),ss(.50,.56,a)); C=mix(C,I,ss(.585,.565,a)); C=mix(C,hexc(0x07060a),ss(.235,.220,np.sqrt((x/.80)**2+(y/1.15)**2)))
        g=ss(.115,.095,np.sqrt((x+.20)**2+(y-.24)**2))+.7*ss(.05,.035,np.sqrt((x-.17)**2+(y+.17)**2)); return mix(C,A(1,1,1),np.clip(g,0,1)),np.full(len(P),.08,F)
    parts.append(Part('Eye_'+tag,sph(c,eyeR),c-.17,c+.17,.011,700,ep,None,'eye',1.7))
# teeth along the lips
def outline(side,y,z):   # find the lip surface moving outward
    x=np.linspace(0,.42,420,dtype=F);d_=H0(np.stack([x,np.full(420,y,F),np.full(420,z,F)],1));i=np.argmax(d_>0);return x[i]
T1=[];T2=[];ys=[-.13,-.20,-.27,-.34,-.41,-.48,-.55,-.61]
zmf=lambda x,y:float(zm(A(x,y,0)[None])[0])
for i,y in enumerate(ys):
    gp=.050*float(ss(-.005,-.20,np.float32(y)))+.018*float(ss(-.3,-.6,np.float32(y)))
    for s in(-1,1):
        z=zmf(.2,y)-.012; x=outline(s,y,z+gp)-.040; L=(.052,.046,.056,.050,.066,.056,.060,.048)[i]
        T1.append(cap((s*x,y,z+gp+.012),(s*(x+.002),y-.006,z+gp-L),.0215,.0045))
        if i%2==0 and i>0: x=outline(s,y+.035,z-gp)-.044; T2.append(cap((s*x,y+.035,z-gp-.012),(s*x,y+.033,z-gp+.036),.018,.004))
for x in(-.105,-.036,.036,.105):
    yy=np.linspace(-.5,-.85,350,dtype=F);z=zmf(x,-.68)-.012;d_=H0(np.stack([np.full(350,x,F),yy,np.full(350,z+.06,F)],1));y=float(yy[np.argmax(d_>0)])+.042; T1.append(cap((x,y,z+.075),(x,y-.004,z+.022),.020,.005))
tb=((-.32,-.80,1.88),(.32,-.02,2.24)); parts.append(Part('Teeth',U(.002,*T1,*T2),*tb,.0065,2200,lambda P,N:(mix(np.tile(hexc(0xfffbee),(len(P),1)),hexc(0xe8cf9a),.55*ss(.02,.05,np.abs(P[:,2]-zm(P)+.012))),np.full(len(P),.22,F)),None,'misc',.9))
ton=both(ell((0,-.32,1.965),(.125,.26,.045),(.05,0,0)),lambda P:-(P[:,2]-1.90)); tong=cut(ton,cap((0,-.7,2.025),(0,0,2.03),.022),.03)
parts.append(Part('Tongue',tong,(-.16,-.62,1.88),(.16,-.02,2.05),.009,500,const(0xff6d80,.3),lambda P,N:.003*noise(P,70),'misc',.9))
# back plates + brow horns
SP=[];path=[(-.02,2.565,.075),(.13,2.60,.10),(.27,2.51,.105),(.35,2.36,.10)]
for y,z,h_ in path:
    n=A(0,y-.05,z-2.28);n/=np.linalg.norm(n);c0=A(0,y,z)-n*.045; tip=c0+n*(h_+.05)+A(0,.035,0); SP.append(both(cap(c0,tip,.060,.012),lambda P:np.abs(P[:,0])-.030,.02))
parts.append(Part('Spikes',U(.004,*SP),(-.08,-.14,2.22),(.08,.60,2.82),.009,1000,lambda P,N:(mix(np.tile(OR,(len(P),1)),hexc(0xffd86a),ss(.02,.12,np.sqrt(P[:,1]**2+(P[:,2]-2.28)**2)-.33)),np.full(len(P),.4,F)),lambda P,N:.004*fbm(P*A(1,3,.6),26,3),'misc',1.))
TS=[]
for i in range(7):
    t=.5+i*.5; j=min(int(t),4);f_=t-j; p0,p1=A(*tailp[j]),A(*tailp[j+1]); q=p0+(p1-p0)*f_; r_=[.20,.165,.125,.088,.055,.022]; rr=r_[j]+(r_[j+1]-r_[j])*f_; dn=(p1-p0)/np.linalg.norm(p1-p0); n=A(0,0,1)-dn*dn[2];n/=np.linalg.norm(n); hh=.100-.0125*i; TS.append(both(cap(q+n*(rr-.03),q+n*(rr+hh)+dn*.03,.050-.003*i,.010),(lambda x0:lambda P:np.abs(P[:,0]-x0)-.024)(q[0]),.02))
parts.append(Part('TailSpikes',U(.004,*TS),(-.1,.18,.5),(.34,1.42,1.16),.0105,1300,lambda P,N:(mix(np.tile(OR,(len(P),1)),hexc(0xffd86a),ss(.3,1.0,N[:,2])),np.full(len(P),.4,F)),lambda P,N:.004*fbm(P,26,3),'misc',.8))
parts+=gear(pal,dict(pelvis=pel),dict(num='99',skin=lambda P,N:(paintskin(P,N)[0],np.full(len(P),.5,F)),skin_det=ldet))
sh_=next(p for p in parts if p.name=='Shorts'); f0=sh_.f; sh_.f=cut(f0,lambda P:tail(P)-.004,.012)
# bigger head, set lower, to match the rest of the cast
k_,piv,mv=1.18,A(0,0,1.93),A(0,0,1.93-.115); inv=lambda P:(P-mv)/k_+piv
for p in parts:
    if p.name in('Head','Teeth','Tongue','Spikes') or p.name.startswith('Eye_'):
        p.f=(lambda f:lambda P:f(inv(P))*k_)(p.f);p.lo=(A(*p.lo)-piv)*k_+mv;p.hi=(A(*p.hi)-piv)*k_+mv;p.h*=1.1
        p.paint=(lambda g:lambda P,N:g(inv(P),N))(p.paint)
        if p.detail: p.detail=(lambda g:lambda P,N:g(inv(P),N)*k_)(p.detail)
if __name__=='__main__': build(parts,'dino.glb','Din_',S,mats={'misc':{},'eye':{}},debug='dino')
