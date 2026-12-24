# The hero factory: shared body, hands, face and clothes. Each character in cast.py brings its own shapes and surface.
from gear import *
sys_=__import__('sys')
MX=lambda P:np.where(P[:,:1]<0,P*A(-1,1,1),P)            # fold onto the +x side
def surf(f,x,z,y0=-1.3,y1=.5):
    y=np.linspace(y0,y1,1400,dtype=F);d=f(np.stack([np.full(1400,x,F),y,np.full(1400,z,F)],1));i=np.argmax(d<0); return float(y[i]) if d[i]<0 else 0.
def scat(f,lo,hi,h,size,seed=1):
    v,t,_,_=marching_cubes(grid(f,lo,hi,h),0,spacing=(h,)*3); return poisson((v+np.array(lo)).astype(F),size,seed)
def shell(f,t): return lambda P:np.abs(f(P))-t
# ---------- surfaces: each returns (paint, detail) ----------
def smooth_skin(base,dark,light,rough=.42,spots=None,pores=.0009,seed=3):
    B,D,L=[hexc(c) for c in(base,dark,light)]
    def paint(P,N):
        n=fbm(P,3.1,4,seed); C=np.tile(B,(len(P),1)); C=mix(C,D,np.clip(.55*ss(.1,1.,N[:,1])+.25*ss(.3,1,N[:,2])+.5*n,0,1)*.7); C=mix(C,L,ss(.1,.55,noise(P,5,seed+2))*.30)
        if spots: C=mix(C,hexc(spots),ss(.40,.52,noise(P,6.5,seed+5))*ss(-.2,.35,N[:,1]+.5*N[:,2])*.75)
        return C,rough-.10*n
    return paint,lambda P,N:pores*fbm(P,70,2)+.0025*noise(P,16)
def fur(base,dark,light,center=(0,-.3,2.2),amp=.0075,tip=None):
    B,D,L=[hexc(c) for c in(base,dark,light)]; cx,cy,cz=center
    def co(P,K,R):
        hd=ss(1.72,1.86,P[:,2]); a=np.arctan2(P[:,2]-cz,P[:,0]-cx); rad=np.arccos(np.clip(-(P[:,1]-.1)/np.maximum(np.linalg.norm(P-A(cx,.1,cz),axis=1),1e-4),-1,1))
        q1=np.stack([np.cos(a)*K*.30*(.35+np.sin(rad)),np.sin(a)*K*.30*(.35+np.sin(rad)),rad*R*.33+a*0],1); q2=np.stack([P[:,0]*K,P[:,1]*K,P[:,2]*R],1); return q1,q2,hd
    def strands(P,K,R,s):
        q1,q2,hd=co(P,K,R); w=fbm(P,4,2,8)*1.4; q1=q1+w[:,None]*A(.9,.9,0); q2=q2+w[:,None]*A(1.2,1.2,0); return noise(q1,1.,s)*hd+noise(q2,1.,s)*(1-hd)
    def h(P,N=None): a=strands(P,95,9,1);b=strands(P,42,5,2); return amp*(.55*a+.75*b)
    def clump(P): return .010*strands(P,15,3.2,3)
    def paint(P,N):
        a=strands(P,95,9,1);b=strands(P,42,5,2);n=fbm(P,2.6,3,4); C=np.tile(B,(len(P),1)); C=mix(C,D,np.clip(.45-.75*b-.45*a+.5*n+.35*ss(.2,1,N[:,1]),0,1)*.72); C=mix(C,L,np.clip(.5*a+.8*b-.12,0,1)*.65); return C,np.full(len(P),.82,F)
    paint.clump=clump; return paint,h
def feathers(base,dark,light,pts,barb=.0012):
    B,D,L=[hexc(c) for c in(base,dark,light)]; T=scales(pts,.22,.55)
    def det(P,N): return .0085*T(P+A(0,0,.012))+barb*np.sin((P[:,0]+P[:,1])*330+P[:,2]*120)
    def paint(P,N):
        s=T(P+A(0,0,.012));n=fbm(P,3,3,4); C=np.tile(B,(len(P),1)); C=mix(C,D,np.clip(.75-1.1*s+.4*n,0,1)*.75); C=mix(C,L,ss(.7,1.,s)*.55); return C,np.full(len(P),.72,F)
    return paint,det
def cape_noise(P,a,f): return a*np.sin(P[:,0]*f+2*np.sin(P[:,2]*3))
# ---------- eyes ----------
def eye_paint(c,look,iris,ring,pupil=.225,slit=None,sclera=0xfbf8f0,size=.57,dark=0x07060a,glint=1.,inner=None):
    c=A(*c);look=A(*look);look=look/np.linalg.norm(look);u=np.cross(look,A(0,0,1));u/=np.linalg.norm(u);w=np.cross(u,look); I0,R0=hexc(iris),hexc(ring); IN=hexc(inner) if inner else np.clip(I0*1.5+.12,0,1)
    def ep(P,N):
        q=P-c;q/=np.linalg.norm(q,axis=1,keepdims=True);a=np.arccos(np.clip(q@look,-1,1));x,y=q@u,q@w;th=np.arctan2(y,x); k=size/.57
        fib=.5+.5*np.sin(th*38+4*np.sin(th*7))*np.sin(th*23+1);C=np.tile(hexc(sclera),(len(P),1));C=mix(C,hexc(sclera)*A(.92,.74,.70),.45*ss(.75,1.25,a)); I=mix(np.tile(I0,(len(P),1)),R0,np.clip(ss(.25*k,.54*k,a)*.75+.25*fib*ss(.2,.4,a),0,1)); I=mix(I,IN,.65*np.exp(-((a-.29*k)/(.07*k))**2)+.35*ss(.0,-.4,y/k)*ss(.2,.4,a)); I=mix(I,R0*.30,ss(.50*k,.56*k,a)); C=mix(C,I,ss(size+.015,size-.005,a))
        d=np.sqrt((x/(slit if slit else 1.))**2+y**2) ; C=mix(C,hexc(dark),ss(pupil+.012,pupil-.006,d)); g=ss(.125,.10,np.sqrt((x+.20)**2+(y-.24)**2))+.75*ss(.06,.04,np.sqrt((x-.18)**2+(y+.18)**2)); return mix(C,A(1,1,1),np.clip(g,0,1)*glint),np.full(len(P),.07,F)
    return ep
class Hero:
    def __init__(s,id,pfx,pal,num,paint,det,w=1.,belly=0.,muscle=.6,nr=.17,arm=1.,shorts=True,numc=None):
        s.id,s.pfx,s.pal,s.num,s.paint,s.det=id,pfx,pal,num,paint,det; s.w,s.arm=w,arm; s.parts=[]; s.over=[]; s.hands=None; s.claw=None; s.band=pal['jersey']; s.legs=True; s.tail=None; s.fitk=(1.22,-.165,1.93); s.bodyparts=set(); s.jz=1.31; s.nohead=False
        s.pel=U(.1,ell((0,.02,.98),(.29*w,.23*w,.2)),ell((0,.0,1.08),(.30*w,.24*w,.2)))
        mk=[s.pel,ell((0,-.03-.05*belly,1.17),((.295+.05*belly)*w,(.25+.10*belly)*w,.22)),ell((0,0,1.40),(.325*w,.235*w,.25)),mir(cap((.05,.04,1.66),(.31*w,.02,1.575),.095,.095)),mir(sph((.365*w,0,1.54),.125))]
        t=U(.10,*mk)
        if muscle>0: t=U(.06,t,mir(ell((.14*w,-.165*w,1.46),(.155*w,.09*muscle+.03,.11),(0,.15,0))),mir(ell((.26*w,.03,1.36),(.13*w,.16,.21))))
        s.torso=t; s.neckr=nr; s.neck=cap((0,.02,1.52),(0,-.01,1.95),nr*1.08,nr); s.body=U(.09,t,s.neck)
    # ----- head: H0 is the plain shape; eyes, lids and mouth are carved into it -----
    def face(s,H0,eyes=(.17,2.28,.15),iris=0x3a7bd9,ring=0x14306a,lid=(.64,.72,.0),look=(.08,-.03),lidc=None,inset=.48,mouth=None,slit=None,pupil=.33,isize=.68,cheeks=None,brow=None,yaw=.28,lidt=.022,sclera=0xfbf8f0,lids=True,inner=None,eyeglow=False,clump=None,extra=None):
        ex,ez,er=eyes; y=surf(H0,ex,ez); c=(ex,y+er*inset,ez); s.eyeC=c;s.eyeR=er; d=A(yaw,-1,.04);d/=np.linalg.norm(d); lidS=sph(c,er+lidt); E=mir(sph(c,er)); up,lo,sl=lid
        def opening(P): Q=(P-A(*c))/er; a=Q[:,2]-up+sl*Q[:,0]+.42*Q[:,0]**2;b=-Q[:,2]-lo+.30*Q[:,0]**2; return smax(smax(a,b,.3)*er,-((P-A(*c))@d),.02)
        op=mir(opening); lidf=mir(lambda Q:smax(lidS(Q),-opening(Q),.012)); cl=clump
        m=mouth
        if m:
            mx,mz,mw,mh,curve=m.get('x',0.),m['z'],m['w'],m['h'],m.get('curve',.9); tilt=m.get('tilt',0.); dep=m.get('depth',.11)
            zt=lambda P:mz+curve*(P[:,0]-mx)**2+tilt*(P[:,0]-mx); D2=lambda P:smax(P[:,2]-zt(P),zt(P)-mh*np.clip(1-((P[:,0]-mx)/mw)**2,-1,1)-P[:,2],.012); yb=surf(H0,mx,mz)+.30; cavm=lambda P:np.maximum(smax(D2(P),np.abs(P[:,0]-mx)-mw,.02),P[:,1]-yb)
            s.D2,s.cavm=D2,cavm
        def hf(P):
            h=H0(P)
            if cl: h=h-cl(P)*ss(.02,.05,np.abs(cavm(P)) if m else np.full(len(P),1.))*ss(.0,.03,lidS(MX(P)))
            if lids: h=smin(h,lidf(P),.028)
            if m: h=h-.013*np.exp(-((cavm(P)-.018)/.016)**2)*(P[:,1]<yb); h=smax(h,-smax(cavm(P),-(H0(P)+dep),.01),.010)
            h=smax(h,-np.maximum(E(P)-.004,op(P)) if lids else -(E(P)-.002),.006); return h
        s.H0,s.headf=H0,hf; LC=hexc(lidc) if lidc is not None else None
        def hp(P,N):
            r_=s.paint(P,N); C,r=r_[:2]; Me=r_[2] if len(r_)>2 else None
            if extra: C,r=extra(P,N,C,r)
            Q=MX(P)
            if LC is not None and lids: C=mix(C,LC,ss(.012,.0,np.abs(lidS(Q)))*ss(.004,.0,H0(P)*0+lidS(Q)-.006)*.75)
            if cheeks: 
                k,cz,cxx=cheeks; C=mix(C,hexc(k),.45*np.exp(-((np.abs(P[:,0])-cxx)**2+(P[:,2]-cz)**2)/.0045)*(N[:,1]<.1))
            if m: ins=ss(-.014,-.026,H0(P))*(cavm(P)<.02); C=mix(C,hexc(m.get('in',0x7a1022)),ins);C=mix(C,hexc(0x2a0610),ss(-dep*.55,-dep*.9,H0(P))*(cavm(P)<.03)); r=r*(1-ins)+.25*ins
            return (C,r) if Me is None else (C,r,Me*(1-(ins if m else 0)))
        def hd(P,N):
            k=ss(.0,.022,np.abs(lidS(MX(P)))) if lids else 1.
            k=k*(ss(.0,.02,cavm(P)) if m else 1.); return s.det(P,N)*(.25+.75*k)
        s.hp,s.hd=hp,hd
        for tag,q in(('L',-1),('R',1)):
            cc=A(c[0]*q,c[1],c[2]); s.parts.append(Part('Eye_'+tag,sph(cc,er),cc-er-.03,cc+er+.03,.011,650,eye_paint(cc,(q*look[0],-1,look[1]),iris,ring,pupil,slit,sclera,isize,inner=inner),None,'glow' if eyeglow else 'eye',1.6))
        if m and m.get('teeth',True):
            th=m.get('th',.05); up_=lambda P:smax(smax(H0(P)+.022,-(H0(P)+.085),.01),smax(smax(zt(P)-th-P[:,2],P[:,2]-zt(P)-.03,.012),np.abs(P[:,0]-mx)-mw*.86,.02),.008)
            fn=[up_]
            if m.get('fangs'):
                for q in(-1,1): xx=mx+q*mw*m['fangs']; zz=mz+curve*(xx-mx)**2+tilt*(xx-mx); yy=surf(H0,xx,zz)+.035; fn.append(cap((xx,yy,zz+.01),(xx,yy-.004,zz-th-.05),.022,.005))
            s.add('Teeth',U(.002,*fn) if len(fn)>1 else up_,(mx-mw-.03,surf(H0,mx,mz)-.05,mz-th-.10),(mx+mw+.03,yb+.02,mz+curve*mw*mw+abs(tilt)*mw+.06),.007,900,lambda P,N:(np.tile(hexc(0xfffbf0),(len(P),1))*(1-.35*np.exp(-(np.abs(((P[:,0]-mx)/.052)%1-.5)/.05)**2)*(m.get('gaps',1)))[:,None],np.full(len(P),.2,F)),None,'misc',.8)
        if m and m.get('tongue',True):
            ty=surf(H0,mx,mz-mh*.7)+.085; s.add('Tongue',smax2(ell((mx,ty+.03,mz-mh*.92),(mw*.55,.10,mh*.36),(-.25,0,0)),lambda P:H0(P)+.022),(mx-mw,ty-.14,mz-mh*1.5),(mx+mw,ty+.18,mz),.009,300,const(0xff6d80,.28),lambda P,N:.003*noise(P,60),'misc',.7)
        if brow:
            k,dz,th,a,b=brow['c'],brow.get('dz',.2),brow.get('t',.030),brow.get('in',.0),brow.get('len',.12); pts=[]
            for t in(-1,-.33,.33,1): x=ex+t*b; z=ez+dz+a*t-.035*t*t; pts.append((x,min(surf(H0,x,z),c[1]+.05)-.018 if surf(H0,x,z) else c[1],z))
            f=mir(chain(pts,[th*.75,th,th*.9,th*.45],.02)); s.add('Brows',f,(-ex-b-.08,min(p[1] for p in pts)-.08,ez+dz-.14),(ex+b+.08,max(p[1] for p in pts)+.1,ez+dz+.14),.009,420,lambda P,N:(np.tile(hexc(k),(len(P),1))*(1+.25*noise(P*A(1,1,.25),70))[:,None],np.full(len(P),.7,F)),lambda P,N:.004*noise(P*A(1,1,.2),75),'misc',.8)
        return s
    def add(s,name,f,lo,hi,h=.011,tris=800,paint=None,det=None,mat='misc',weight=.9,cull=None): s.parts.append(Part(name,f,A(*lo),A(*hi),h,tris,paint,det,mat,weight,cull)); return s
    def badd(s,name,*a,**k): s.bodyparts.add(name); return s.add(name,*a,**k)
    def fit(s,name,f,center,rad,h=.02,**k):       # find the box around a shape by itself
        c=A(*center); lo,hi=c-rad,c+rad; g=grid(f,lo,hi,h); i=np.argwhere(g<h); a,b=lo+i.min(0)*h-.03,lo+i.max(0)*h+.03; return s.add(name,f,a,b,**k)
    def build(s,S=2048,headbox=((-.62,-.85,1.70),(.62,.6,2.85)),headtris=6500,headw=1.55,extrabody=None,bodytris=2400,dress=True):
        w,ab=s.w,s.arm; dx=.33*(w-1)
        if not s.nohead: 
            lo,hi=A(*headbox[0]),A(*headbox[1]); g=grid(s.headf,lo,hi,.03); i=np.argwhere(g<.02); lo,hi=np.maximum(lo,lo+i.min(0)*.03-.05),np.minimum(hi,lo+i.max(0)*.03+.05); s.parts.insert(0,Part('Head',s.headf,lo,hi,.0100,headtris,s.hp,s.hd,'skin',headw)); s.headbb=(lo,hi)
        bodyf=s.body if s.tail is None else U(.08,s.body,s.tail[0])
        blo,bhi=((-.55*w-.06,-.50*w-.05,.72),(.55*w+.06,.42*w+.05,2.02)) if s.tail is None else s.tail[1]
        if dress:
            nr=s.neckr; nc=U(.05,cap((0,-.36*w,1.68),(0,.0,1.80),.10,nr+.0),cap((0,0,1.80),(0,.42*w,1.86),nr+.01,.14),cap((0,.02,1.72),(0,0,2.4),nr+.075,nr+.2)); ac=mir(U(.06,cap((.43*w,-.5,1.50),(.43*w,.5,1.50),.118,.118),cap((.56*w,-.5,1.44),(.56*w,.5,1.44),.16+.05*(ab-1),.16),cap((.47*w,-.5,1.60),(.47*w,.5,1.60),.10)))
            jer,jf=tank(s.pal,s.body,s.num,nc,ac,box=((-.62*w,-.62*w,.9),(.62*w,.5*w,1.85)),numz=s.jz); s.parts.append(jer)
            hid=lambda c:(jf(c.astype(F))<-.012)|((c[:,2]<1.10)&(s.pel(c.astype(F))<.02)&((s.tail[0](c.astype(F))>-.03) if s.tail else True))
        else: hid=None
        s.parts.append(Part('Torso',bodyf,blo,bhi,.0135,bodytris,s.bodypaint if hasattr(s,'bodypaint') else s.paint,s.det,'skin',.9,hid))
        # bigger, lower heads: everything made so far except the body gets scaled up and set down on the shoulders
        k_,dz_,pz=s.fitk; piv=A(0,0,pz); mv=A(0,0,pz+dz_); inv=lambda P:(P-mv)/k_+piv
        for p in s.parts:
            if p.name in('Jersey','Torso') or p.name in s.bodyparts: continue
            p.f=(lambda f:lambda P:f(inv(P))*k_)(p.f); p.lo=(A(*p.lo)-piv)*k_+mv; p.hi=(A(*p.hi)-piv)*k_+mv; p.h=p.h*min(k_,1.12)
            if p.paint: p.paint=(lambda g:lambda P,N:g(inv(P),N))(p.paint)
            if p.detail: p.detail=(lambda g:lambda P,N:g(inv(P),N)*k_)(p.detail)
        # arms with real muscles and four-finger hands
        o=A(dx,0,0); sh,el,wr=A(.395,.0,1.53)+o,A(.565,.045,1.235)+o,A(.655,-.075,.985)+o; hd=A(.685,-.125,.865)+o; k=ab
        a0=U(.05,ell(A(.42,0,1.50)+o,(.108*k,.115*k,.14*k),(0,-.45,0)),cap(sh,el,.092*k,.070*k),ell(A(.47,-.03,1.40)+o,(.074*k,.076*k,.12),(0,-.5,0)),cap(el,wr,.074*k,.058*k),ell(A(.60,0,1.165)+o,(.076*k,.074*k,.11),(-.3,-.35,0)))
        ax=(wr-el)/np.linalg.norm(wr-el); ln=np.linalg.norm(wr-el); cuff=lambda P:smax(smax(cap(el,wr,.090*k,.080*k)(P)-.004*np.sin(P[:,2]*150),.60*ln-(P-el)@ax,.018),(P-el)@ax-.93*ln,.018)
        hs=.5+.5*k; pr=lambda v:hd+(A(*v))*hs; FN=[];TIP=[]
        for oy,l in((-.056,.090),(-.004,.100),(.046,.086)): b=pr((.012,oy*.95-.012,-.062));m=b+A(.012,oy*.25-.022,-l*.62)*hs;e=m+A(-.018,-.030,-l*.5)*hs; FN+=[cap(b,m,.035*hs,.032*hs),cap(m,e,.032*hs,.028*hs),sph(m,.0345*hs)];TIP.append((e,A(-.014,-.026,-.050)*hs))
        b=pr((-.030,-.052,.012));m=b+A(-.030,-.058,-.032)*hs;e=m+A(-.004,-.030,-.048)*hs;FN+=[cap(b,m,.040*hs,.034*hs),cap(m,e,.034*hs,.029*hs)];TIP.append((e,A(0,-.018,-.048)*hs))
        hand=U(.022,ell(hd,A(.082,.062,.095)*hs,(.35,-.15,0)),U(.012,*FN)); arm=U(.004,U(.045,a0,cap(wr,hd,.058*k,.058*hs),hand),cuff); cl=U(.004,*[cap(a_+d_*.2,a_+d_*(1.25*s.claw[1]),.021*hs,.004) for a_,d_ in TIP]) if s.claw else None; full=U(.002,arm,cl) if cl else arm
        if hasattr(s,'armclump'): cb=s.armclump; f1=full; full=lambda P:f1(P)-cb(P)*ss(.0,.03,cuff(P))*.7
        HC=hexc(s.hands) if s.hands is not None else None; bc,tc=hexc(s.band),hexc(s.pal['trim'])
        def ap(P,N):
            Q=MX(P); r_=s.paint(P,N); C,r=r_[0],np.array(r_[1]); Me=r_[2] if len(r_)>2 else np.zeros(len(P),F); u=((Q-el)@ax)/ln
            if HC is not None: g=ss(.86,.90,u); C=mix(C,HC,g); r=r*(1-g)+.6*g; Me=Me*(1-g)
            if cl: c=(cl(Q)<.004)&(hand(Q)>-.003); C[c]=hexc(s.claw[0]);r[c]=.28
            q=ss(.005,.002,cuff(Q)); C=mix(C,bc,q);C=mix(C,tc,q*ss(.05,.03,np.abs(u-.765))); return C,r*(1-q)+.9*q,Me*(1-q)
        def ad(P,N):
            Q=MX(P); u=((Q-el)@ax)/ln; q=ss(.006,.003,cuff(Q)); g=ss(.86,.90,u) if HC is not None else 0.; lines=.0035*(np.exp(-(np.abs(Q[:,1]-hd[1]+.02)/.004)**2)+np.exp(-(np.abs(Q[:,1]-hd[1]-.028)/.004)**2))*(u<1.45)*(N[:,0]*np.sign(P[:,0])>.3)
            return s.det(P,N)*(1-q)*(1-g)+q*.003*np.abs(np.sin(np.arctan2(P[:,1],np.abs(P[:,0])-.63)*24))-g*lines+g*.0008*noise(P,120)
        if s.arm>0:
            for tag,q in(('L',-1),('R',1)):
                lo,hi=(A(.21+dx,-.36,.56),A(.90+dx+.1*(k-1),.26,1.74)); s.parts.append(Part('Arm_'+tag,full if q>0 else flipx(full),lo if q>0 else A(-hi[0],lo[1],lo[2]),hi if q>0 else A(-lo[0],hi[1],hi[2]),.0098,2100,ap,ad,'skin',1.05))
        if s.legs:
            g=gear(s.pal,dict(pelvis=s.pel),dict(num=s.num,skin=lambda P,N:s.paint(P,N)[:2],skin_det=s.det,legr=.92+.08*k))
            if s.tail:
                q=next(p for p in g if p.name=='Shorts');f0,tl=q.f,s.tail[0];q.f=cut(f0,lambda P:np.where(P[:,1]>.1,tl(P)-.004,1.),.012)
            if w>1.02:
                for p in g:
                    if p.name=='Shorts': p.lo=A(*p.lo)*A(w,w,1);p.hi=A(*p.hi)*A(w,w,1)
            s.parts+=g
        build(s.parts,s.id+'.glb',s.pfx,S,debug=s.id); return s
def smax2(f,g): return lambda P:smax(f(P),g(P),.008)
def pal(j,j2,tr,num=0xffffff,nl=0x14101c,sh=None,sh2=None,sock=0xf6f3ec,shoe=None,acc=None,sole=0xfaf7ee,lace=None,dark=0x20242e):
    return dict(jersey=j,jersey2=j2,trim=tr,num=num,numline=nl,shorts=sh or j,shorts2=sh2 or j2,sock=sock,shoe=dict(base=shoe or 0xf4f0e6,acc=acc or j,dark=dark,trim=tr,sole=sole,lace=lace or tr))
