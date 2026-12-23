from sculpt import *
def plane(n,d):
    n=A(*n); n=n/np.linalg.norm(n); return lambda P: P@n-d
# ---------- sneaker (made for the +x foot, mirrored for the other) ----------
def shoe(cx,s=1.0,turn=.16):
    R=rotm(0,0,turn).T.astype(F)
    def loc(P): return ((P-A(cx,-.02,0))/s)@R.T
    toe=ell((0,-.235,.10),(.150,.165,.118)); mid=ell((0,-.03,.15),(.128,.23,.135)); heel=ell((0,.125,.16),(.122,.125,.17))
    ank=cap((0,.10,.2),(0,.115,.375),.118,.112); up0=U(.09,toe,mid,heel,ank)
    hole=cap((0,.085,.34),(0,.075,.6),.088,.11); tongue=both(ell((0,-.045,.33),(.075,.045,.15),(-.42,0,0)),lambda P:.2-P[:,2])
    collar=lambda P: np.sqrt((np.sqrt((P[:,0]/1.0)**2+(P[:,1]-.105)**2)-.108)**2+(P[:,2]-.375-.12*(P[:,1]-.1))**2)-.024
    upper=both(cut(U(.02,up0,collar),hole,.015),lambda P:.062-P[:,2],.01); upper=U(.012,upper,cut(tongue,cap((0,.1,.3),(0,.09,.7),.075),.01))
    def d2(P):
        t=np.clip((P[:,1]+.235)/.37,0,1); w=.158-.030*ss(0,.55,t)+.004*t
        return np.sqrt(P[:,0]**2+(P[:,1]+.235-.37*t)**2)-w
    def sole(P):
        up=.05*ss(-.22,-.42,P[:,1])**2; z=P[:,2]-up; top=.092+.022*ss(.0,.2,P[:,1])
        d=smax(smax(d2(P),z-top,.03),-z,.018); return d+.006*np.exp(-((z-.058)/.007)**2)
    laceY=np.linspace(-.20,-.075,5)
    def topz(x,y):
        zz=np.linspace(.6,.08,260,dtype=F); q=np.stack([np.full(260,x),np.full(260,y),zz],1).astype(F); d=up0(q); i=np.argmax(d<0); return float(zz[i])
    lz=[]
    for i,y in enumerate(laceY):
        a=.052+.004*i; pts=[(x*a,y+.012*(x if i%2 else -x),topz(x*a,y)+.010) for x in (-1,-.5,0,.5,1)]; lz.append(chain(pts,[.0115]*5,.004))
    kz=topz(0,-.05)+.03; ky=-.065
    bow=[chain([(0,ky,kz),(sx*.05,ky-.02,kz+.022),(sx*.095,ky-.02,kz+.005),(sx*.06,ky-.03,kz-.012),(0,ky-.005,kz)],[.010]*5,.004) for sx in(-1,1)]
    tails=[chain([(0,ky,kz),(sx*.035,ky-.045,kz-.0),(sx*.055,ky-.085,kz-.03)],[.009,.009,.011],.004) for sx in(-1,1)]
    laces=U(.004,*lz,sph((0,ky,kz),.017),*bow,*tails)
    g=lambda f:(lambda P: f(loc(P))*s)
    return dict(loc=loc,upper=g(upper),sole=g(sole),laces=g(laces))
def shoe_paint(sh,c):
    base,acc,dark,trim=[hexc(c[k]) for k in('base','acc','dark','trim')]
    def zones(p):
        x,y,z=p.T; ax=np.abs(x)
        toe=smin(y+.255+.35*(z-.1),.20-z,.02)*0+ (y+.265+.25*(z-.1))                     # <0 : toe cap
        eye=ax-(.066+.05*ss(-.1,.0,y)); eye=np.maximum(eye,-(y+.235)); eye=np.maximum(eye,.13-z)   # <0 : lace opening
        heel=.135-y+.45*(z-.22)*0-.10*ss(.2,.34,z)                                     # <0 : heel counter
        q=(y-.02); bolt=np.maximum(np.abs((z-.165)-.55*np.abs(((y+.10)/.10)%2-1)*.10+.02)-.021,np.abs(y+.015)-.135)   # zig-zag flash
        coll=.345-z
        return toe,eye,heel,bolt,coll
    seam=lambda d,w=.006: np.exp(-(d/w)**2)
    def det(P,N):
        p=sh['loc'](P);t,e,h,b,c_=zones(p); H=np.zeros(len(P),F)
        for d in(t,h,c_): H+=.004*ss(.004,-.004,d)-.003*seam(d,.004)
        H+=.005*ss(.004,-.004,b); H-=.007*ss(.004,-.006,e)*(p[:,1]<0)
        for d,o in((t,.014),(h,.014),(c_,.014)):                                        # stitches
            H+=.0022*seam(d-o,.003)*(np.sin((p[:,0]+p[:,1]*1.0+p[:,2]*1.4)*420)>-.3)
        H+=.0011*(t<-.02)*np.sin(p[:,0]*420)*np.sin(p[:,1]*420)*0
        per=(np.cos(p[:,1]*330)*np.cos(p[:,2]*330)); mesh=(t>.02)&(h>.02)&(b>.012)&(e>.012)&(c_>.02); H-=.0022*mesh*ss(.5,.9,per)
        return H+.0006*noise(P,160)
    def paint(P,N):
        p=sh['loc'](P);t,e,h,b,c_=zones(p); C=np.tile(base,(len(P),1)); r=np.full(len(P),.5,F)
        k=lambda d:ss(.0015,-.0015,d)
        C=mix(C,acc,k(t));C=mix(C,acc,k(h));C=mix(C,dark,k(c_));C=mix(C,dark,k(e)*(p[:,1]<.02));C=mix(C,trim,k(np.abs(b)-.005));C=mix(C,acc,k(b+.005))
        r=r-.18*k(t)-.18*k(b); inside=(np.sqrt(p[:,0]**2+(p[:,1]-.09)**2)<.088)&(p[:,2]>.3)&(p[:,1]>-.0); C[inside]=dark*.6
        C*=(1-.10*np.clip(fbm(P,14),0,1))[:,None]; return C,r
    def sdet(P,N):
        p=sh['loc'](P);x,y,z=p.T; a=np.arctan2(x,-(y+.05)); H=.004*(ss(.0,.5,np.cos(a*46)))*(z<.05)*(z>.012); H-=.003*seam(z-.083,.003); return H+.003*(z<.004)*np.sign(np.sin(y*120+np.abs(x)*90))
    def spaint(P,N):
        p=sh['loc'](P);x,y,z=p.T; C=np.tile(hexc(c['sole']),(len(P),1)); C=mix(C,acc,ss(.024,.021,z)); w=ss(-.02,.02,y)*ss(.18,.14,y)*ss(.028,.034,z)*ss(.08,.074,z)*ss(.05,.1,np.abs(x)); C=mix(C,acc,w*.9)
        C*=(1-.16*np.clip(fbm(P,20,3,4)+.1,0,1)*ss(.09,.02,z))[:,None]; return C,np.full(len(P),.55,F)
    return paint,det,spaint,sdet
def gear(pal,torso,opts={}):
    """sneakers, socks+legs, shorts, tank top. torso = the body's distance function."""
    parts=[];o=dict(foot=.205,num='1',skin=None,skin_det=None,legr=1.,z_hem=.60); o.update(opts); fx=o['foot']
    for tag,sx in(('L',-1),('R',1)):
        S=shoe(fx); m=(lambda f:f) if sx>0 else flipx
        pp=shoe_paint(S,pal['shoe']); w=[(lambda g:(lambda P,N:g(P*A(sx,1,1),N)))(g) for g in pp] if sx<0 else pp
        x0,x1=(fx-.24,fx+.26) if sx>0 else(-fx-.26,-fx+.24)
        parts+=[Part('Shoe_'+tag,m(S['upper']),(x0,-.47,.03),(x1,.32,.50),.0085,1900,w[0],w[1],'cloth',1.15),
                Part('Sole_'+tag,m(S['sole']),(x0,-.50,-.02),(x1,.32,.20),.0085,900,w[2],w[3],'cloth',1.),
                Part('Lace0_'+tag,m(S['laces']),(x0,-.33,.12),(x1,.10,.48),.006,1100,const(pal['shoe']['lace'],.7),lambda P,N:.0012*np.sin((P[:,0]+P[:,1]*.6)*900),'cloth',.8)]
        lr=o['legr']; ribs=lambda P:.010*np.sin((P[:,2]+.12*P[:,0])*88)*ss(.40,.37,P[:,2])*ss(.30,.33,P[:,2])
        leg0=U(.07,cap((.165,.0,1.08),(.185,-.02,.63),.135*lr,.112*lr),ell((.186,-.045,.60),(.098*lr,.085*lr,.10)),cap((.185,.0,.60),(fx,.05,.33),.098*lr,.070*lr),ell((.19,.055,.50),(.090*lr,.088*lr,.14)))
        sock0=U(.03,cap((.198,.035,.49),(fx,.055,.25),.108*lr,.084*lr))
        sock=lambda P,s0=sock0: smax(s0(P)-ribs(P),P[:,2]-(.50+.05*P[:,1]),.012)
        roll=lambda P: np.sqrt((np.sqrt((P[:,0]-.197)**2+(P[:,1]-.037)**2)-.098*lr)**2+(P[:,2]-.485-.05*P[:,1])**2)-.019
        sk=U(.012,sock,roll); full=U(.004,leg0,sk)
        def lp(P,N,sk=sk,sx=sx):
            Q=P*A(sx,1,1); d=sk(Q); C,r=o['skin'](P,N); k=ss(.006,.003,d); sc=np.tile(hexc(pal['sock']),(len(P),1)); z=Q[:,2]
            sc=mix(sc,hexc(pal['trim']),(ss(.004,.0,np.abs(z-.432)-.012)+ss(.004,.0,np.abs(z-.398)-.006)).clip(0,1)); return mix(C,sc,k),r*(1-k)+.85*k
        def ld(P,N,sk=sk,sx=sx):
            Q=P*A(sx,1,1);k=ss(.006,.003,sk(Q)); a=np.arctan2(Q[:,0]-.2,Q[:,1]-.045); return k*.0022*np.abs(np.sin(a*34))+(1-k)*(o['skin_det'](P,N) if o['skin_det'] else 0)
        parts.append(Part('Leg_'+tag,m(full),((-.02,-.18,.24) if sx>0 else(-.36,-.18,.24)),((.36,.22,1.10) if sx>0 else(.02,.22,1.10)),.0105,1500,lp,ld,'skin',.85))
    # shorts: two baggy legs, open at the bottom, with real folds
    zh=o['z_hem']; T=torso['pelvis']
    def fold(P):
        ax=np.abs(P[:,0]); a=np.arctan2(P[:,1],ax-.2); z=P[:,2]; k=ss(1.0,.68,z)
        return k*(.013*np.sin(a*5+z*9+1.5*np.sin(z*7+P[:,0]*3))+.006*np.sin(a*9-z*14))+.010*np.exp(-((z-.90-.25*ax)/.03)**2)*np.sin(ax*26)*(P[:,1]<0)
    legs=mir(U(.05,cap((.155,.0,1.0),(.205,-.01,zh-.05),.185,.232)))
    outer=U(.06,lambda P:T(P)-.022,legs); inner=mir(cap((.175,.0,.86),(.215,-.01,zh-.1),.13,.215))
    def shf(P): return smax(smax(cut(lambda Q:outer(Q)-fold(Q),inner,.012)(P),zh+.02*np.sin(np.arctan2(P[:,1],np.abs(P[:,0])-.2)*3)-P[:,2],.012),P[:,2]-1.07,.03)
    hem=lambda P:P[:,2]-zh-.02*np.sin(np.arctan2(P[:,1],np.abs(P[:,0])-.2)*3)
    stitch=lambda d,s:np.exp(-(d/.0028)**2)*(np.sin(s*260)>-.2)
    def shp(P,N):
        C=np.tile(hexc(pal['shorts']),(len(P),1));h=hem(P);k=lambda d:ss(.002,-.002,d); side=np.maximum(np.abs(P[:,1]-.01+.25*(P[:,2]-.9)*0)-.050,.0-(np.abs(P[:,0])-.24))
        C=mix(C,hexc(pal['shorts2']),k(side));C=mix(C,hexc(pal['trim']),k(np.abs(np.maximum(np.abs(P[:,1]-.01)-.056,.24-np.abs(P[:,0])))-.006)*(np.abs(P[:,0])>.23));C=mix(C,hexc(pal['trim']),k(h-.034)*k(.012-h)); 
        C*=(1-.10*np.clip(fbm(P,9),0,1))[:,None]; inn=inner(P)<.010; C[inn]*=.45; return C,np.full(len(P),.62,F)
    def shd(P,N):
        h=hem(P); return .003*ss(.004,-.004,h-.045)-.0025*np.exp(-((h-.046)/.004)**2)+.0015*stitch(h-.055,P[:,0]+P[:,1])+.0012*stitch(h-.007,P[:,0]+P[:,1])-.004*np.exp(-(P[:,0]/.004)**2)*(P[:,1]<0)+.0010*fbm(P,110,2)
    parts.append(Part('Shorts',shf,(-.50,-.36,zh-.05),(.50,.36,1.18),.0115,3000,shp,shd,'cloth',1.))
    return parts
def tank(pal,f,num,neck,arm,off=.028,zlo=.965,fold=None,tris=2800,box=((-.62,-.55,.9),(.62,.5,1.85)),numh=.27,numz=1.31,back=True):
    """tank top: f=body field, neck & arm = shapes that cut the openings"""
    fold=fold or (lambda P:.011*np.sin(P[:,2]*30+3*np.sin(P[:,0]*7)+np.abs(P[:,0])*10)*ss(1.30,1.02,P[:,2])+.006*np.sin(np.abs(P[:,0])*36-P[:,2]*22)*ss(.16,.34,np.abs(P[:,0]))*ss(1.6,1.3,P[:,2]))
    openg=lambda P:np.minimum(neck(P),arm(P)); low=lambda P:P[:,2]-(zlo+.018*np.sin(P[:,0]*9+P[:,1]*5))
    g=lambda P: smax(smax(f(P)-off-fold(P)-.040*ss(.16,.0,low(P)),-openg(P),.014),-low(P),.016)
    M=np.clip(gaussian_filter(np.pad(textmask(num),12),5)*2.6-.8,0,1)
    def nm(P): return np.where(P[:,1]<0,decal(P,M,0,numz,numh),decal(P,M,0,numz+.03,numh,True) if back else 0)
    MB=gaussian_filter(np.pad(M,60),22); MB=np.clip(MB*4.2,0,1); hb=numh*MB.shape[0]/M.shape[0]
    def nb(P): return np.where(P[:,1]<0,decal(P,MB,0,numz,hb),decal(P,MB,0,numz+.03,hb,True) if back else 0)
    def paint(P,N):
        C=np.tile(hexc(pal['jersey']),(len(P),1));e=openg(P);l=low(P);k=lambda d:ss(.002,-.002,d)
        side=np.maximum(np.abs(P[:,1]+.0)-.075,.22-np.abs(P[:,0])); C=mix(C,hexc(pal['jersey2']),k(side)); C=mix(C,hexc(pal['trim']),k(np.abs(side+.0)-.006))
        C=mix(C,hexc(pal['trim']),k(e-.036));C=mix(C,hexc(pal['jersey2']),k(np.abs(e-.018)-.006));C=mix(C,hexc(pal['trim']),k(l-.045)*k(.022-l))
        C=mix(C,hexc(pal['numline']),ss(.35,.65,nb(P)));C=mix(C,hexc(pal['num']),ss(.4,.6,nm(P))); C*=(1-.10*np.clip(fbm(P,8),0,1))[:,None]; return C,np.full(len(P),.60,F)
    def det(P,N):
        e=openg(P);l=low(P);n=ss(.2,.8,nb(P)); u=np.arctan2(P[:,0],-P[:,1])*.34; per=ss(.55,.95,np.cos(u*250)*np.cos(P[:,2]*250))
        H=.0035*ss(.004,-.004,e-.037)-.0022*np.exp(-((e-.040)/.004)**2)+.0015*(np.exp(-((e-.047)/.0026)**2)+np.exp(-((l-.058)/.0026)**2))*(np.sin((P[:,0]+P[:,2]+P[:,1])*240)>-.2)
        return H+.0045*n+.002*ss(.3,.7,nm(P))-.0022*per*(1-n)*(e>.05)*(l>.06)
    return Part('Jersey',g,*box,.0115,tris,paint,det,'cloth',1.1),g
