from hero import *
C_={}
def char(f): C_[f.__name__]=f; return f
def poly2(pts,sm=.02):          # signed distance to a flat outline (x,z)
    V=np.array(pts,F)
    def f(P):
        p=P[:,[0,2]];d=np.full(len(P),9.,F);s=np.ones(len(P),F);j=len(V)-1
        for i in range(len(V)):
            e=V[j]-V[i];w=p-V[i];b=w-e*np.clip((w@e)/(e@e),0,1)[:,None];d=np.minimum(d,(b*b).sum(1)); c1=p[:,1]>=V[i][1];c2=p[:,1]<V[j][1];c3=e[0]*w[:,1]>e[1]*w[:,0]; k=(c1&c2&c3)|(~c1&~c2&~c3); s=np.where(k,-s,s);j=i
        return s*np.sqrt(d)
    return f
def slab(o2,t,y0=0.,r=.03,puff=0.):       # a flat outline with thickness, rounded edges
    def f(P):
        d=o2(P)+r; y=np.abs(P[:,1]-y0)-t+r-puff*np.clip(-d/.2,0,1); return np.minimum(np.maximum(d,y),0)+np.sqrt(np.maximum(d,0)**2+np.maximum(y,0)**2)-r
    return f
def whisk(pts,r=.006): return chain(pts,[r]*(len(pts)-1)+[r*.4],.002)
def spl(P,n=3):
    P=np.array(P,float);Q=[]
    for i in range(len(P)-1):
        a,b,c_,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,len(P)-1)]
        for k in range(n): t=k/n; Q.append(.5*(2*b+(c_-a)*t+(2*a-5*b+4*c_-d)*t*t+(3*b-a-3*c_+d)*t**3))
    return np.array(Q+[P[-1]])
def cone3(a,b,ra,rb):
    return cap(a,b,ra,rb)
def flame(b,hh,r,lean,ph):
    b=A(*b); pts=[b+A(lean*t*t*.6+.045*math.sin(ph+t*5)*t,.10*t*t+.03*math.cos(ph+t*4)*t,hh*t) for t in np.linspace(0,1,7)]; return chain(pts,[r*(1-t)**.75*(1+.5*math.sin(math.pi*min(1,t*1.6)))+.006 for t in np.linspace(0,1,7)],.02)
def flamepaint(z0,z1):
    def p(P,N):
        t=np.clip((P[:,2]-z0)/(z1-z0)+.25*fbm(P,7,3),0,1); C=mix(np.tile(hexc(0xffe86a),(len(P),1)),hexc(0xff8a10),ss(.05,.45,t)); return mix(C,hexc(0xe02a08),ss(.5,1.,t)),np.full(len(P),.6,F)
    return p
@char
def bolt():
    Y1,Y2,Y3=hexc(0xffd21a),hexc(0xff9d0a),hexc(0xfff7a8)
    out=poly2([(-.30,2.74),(.36,2.80),(.20,2.46),(.47,2.45),(.10,1.98),(-.06,1.70),(-.10,2.03),(-.44,2.08),(-.33,2.40)]); H0=slab(out,.215,-.02,.075,.075)
    def paint(P,N):
        n=fbm(P,3,4,3); C=np.tile(Y1,(len(P),1)); C=mix(C,Y2,np.clip(.5*ss(.1,1,N[:,1])+.5*n+.25*ss(.2,-.8,N[:,2]),0,1)*.8); v=np.abs(fbm(P,3.4,4,11)); vein=ss(.035,.0,v); C=mix(C,Y3,vein*.9); return C,.34-.12*vein
    det=lambda P,N:.004*ss(.05,.0,np.abs(fbm(P,3.4,4,11)))+.0008*fbm(P,60,2)
    h=Hero('bolt','Blt_',pal(0x16225e,0x0a1030,0x35e0ff,0xffe021,0x35e0ff,shoe=0x1b2a72,acc=0xffd21a,lace=0x35e0ff,sole=0xbdf4ff),'3',paint,det,nr=.12,muscle=.75); h.fitk=(1.16,-.02,1.93)
    def ex(P,N,C,r):
        e=np.abs(out(P)+.02); C=mix(C,Y3,ss(.05,.0,e)*.75); return C,r
    h.face(H0,eyes=(.150,2.36,.135),iris=0x24c8ff,ring=0x0a3fb0,lid=(.80,.62,.38),lidc=0xffb21a,yaw=.12,mouth=dict(x=.02,z=2.115,w=.16,h=.105,curve=1.1,tilt=.12,th=.045),brow=dict(c=0x1a2a78,dz=.185,t=.026,**{'in':.05},len=.10),cheeks=(0xff7a1a,2.20,.24),extra=ex)
    rim=lambda P:np.sqrt(np.maximum(np.abs(out(P)-.0)-.0,0)**2+(np.abs(P[:,1]+.02)-.0)**2)-.024
    h.add('Edge',rim,(-.52,-.09,1.64),(.55,.05,2.88),.011,1500,const(0x8ff4ff,.3),None,'glow',.5)
    zz=lambda pts,r: U(.004,*[cap(pts[i],pts[i+1],r*(1-.10*i),r*(1-.10*(i+1))) for i in range(len(pts)-1)])
    arcs=U(0,zz([(-.40,.02,2.62),(-.53,-.05,2.70),(-.50,.0,2.79),(-.64,.03,2.86)],.016),zz([(.46,.02,2.58),(.59,-.04,2.62),(.56,.02,2.70),(.70,.03,2.74)],.016),zz([(-.50,.05,2.2),(-.62,.0,2.24),(-.60,.04,2.31),(-.72,.02,2.36)],.013),zz([(.36,.02,2.12),(.50,-.03,2.10),(.50,.02,2.02),(.63,.0,1.98)],.013))
    h.add('Arcs',arcs,(-.78,-.12,1.92),(.76,.12,2.92),.010,900,const(0xbdf8ff,.3),None,'glow',.4)
    h.build(headbox=((-.52,-.42,1.66),(.55,.34,2.88)),headtris=5200)
@char
def bear():
    B=(0x8a5530,0x4d2a14,0xb98250); p,d=fur(*B,center=(0,-.3,2.15)); L=hexc(0xe2bd88)
    cr=ell((0,.02,2.24),(.42,.38,.37));mz=ell((0,-.36,2.08),(.215,.20,.155));ch=mir(ell((.24,-.12,2.07),(.17,.2,.16))); H0=U(.09,cr,ch,mz); H0=U(.05,H0,mir(cap((.12,-.33,2.40),(.28,-.24,2.43),.05,.045)))
    h=Hero('bear','Bea_',pal(0x15803d,0x0b4a24,0xffc21a,0xffffff,0x08240f),'34',p,d,w=1.20,belly=1.0,muscle=.9,nr=.24,arm=1.32)
    ear=mir(U(.03,cut(ell((.335,.05,2.565),(.145,.075,.145),(0,.35,0)),ell((.345,-.035,2.575),(.085,.06,.085)),.03)))
    H1=U(.04,H0,ear)
    def ex(P,N,C,r):
        k=ss(.035,-.03,mz(P)+.018*fbm(P,9,2)); C=mix(C,L*(1+.15*noise(P,40))[:,None],k); e=ss(.02,.0,mir(ell((.345,-.03,2.575),(.095,.07,.095)))(P)); C=mix(C,hexc(0xd99a74),e*.9); ln=np.exp(-(P[:,0]/.007)**2)*(P[:,2]<2.10)*(P[:,2]>2.0)*(P[:,1]<-.45); C=mix(C,hexc(0x2a150a),ln); return C,r
    h.claw=(0x2a1a14,.95); h.face(H1,eyes=(.165,2.335,.125),iris=0x8a4a16,ring=0x2e1406,lid=(.62,.74,.05),lidc=0x6b3f22,look=(.06,0),mouth=dict(z=1.975,w=.145,h=.095,curve=2.6,th=.03,depth=.09),brow=dict(c=0x3a1d0c,dz=.175,t=.034,**{'in':.0},len=.11),clump=p.clump,extra=ex)
    nose=U(.03,ell((0,-.565,2.150),(.085,.055,.055)),ell((0,-.545,2.115),(.045,.045,.04))); h.add('Nose',cut(nose,mir(ell((.036,-.61,2.137),(.017,.03,.013))),.01),(-.12,-.66,2.04),(.12,-.46,2.24),.009,500,const(0x1c1210,.22),lambda P,N:.0025*noise(P,90),'misc',1.)
    h.armclump=p.clump; h.build()
@char
def bunny():
    p,d=fur(0xf7f3ee,0xd6c9c6,0xffffff,center=(0,-.3,2.15),amp=.006); PK=hexc(0xff9db0)
    H0=U(.09,ell((0,.02,2.24),(.375,.35,.35)),mir(ell((.115,-.30,2.085),(.13,.11,.095))),mir(ell((.22,-.12,2.07),(.15,.17,.13))),ell((0,-.24,1.97),(.12,.10,.07)))
    e1=[(.15,.04,2.48),(.21,.05,2.78),(.27,.04,3.05),(.30,.0,3.24)]; e2=[(-.15,.04,2.48),(-.22,.05,2.76),(-.31,.0,2.98),(-.47,-.07,2.96),(-.56,-.10,2.80)]
    flat=lambda f:f
    def ear(pts,rs):
        def f(P): return np.min([ (lambda a,b,ra,rb:(lambda t,q:np.sqrt((q[:,0]**2+q[:,2]**2+(q[:,1]*2.1)**2))-(ra+(rb-ra)*t))(np.clip((P-a)@(b-a)/((b-a)@(b-a)),0,1),P-a-np.clip((P-a)@(b-a)/((b-a)@(b-a)),0,1)[:,None]*(b-a)))(A(*pts[i]),A(*pts[i+1]),rs[i],rs[i+1]) for i in range(len(pts)-1)],0)*.75
        return f
    E1,E2=ear(e1,[.09,.115,.10,.03]),ear(e2,[.09,.115,.105,.085,.03]); In=U(.0,ear([(x,y-.045,z) for x,y,z in e1],[.05,.075,.06,.01]),ear([(x,y-.045,z) for x,y,z in e2],[.05,.075,.065,.05,.01])); H1=U(.05,H0,E1,E2); H1=cut(H1,In,.02)
    def ex(P,N,C,r): C=mix(C,PK*(1+.12*noise(P,40))[:,None],ss(.012,-.002,In(P))); C=mix(C,hexc(0xffffff),ss(.02,-.02,mir(ell((.115,-.30,2.085),(.14,.12,.105)))(P))*.8); return C,r
    h=Hero('bunny','Bun_',pal(0xff7a1a,0xc24a06,0xffffff,0xffffff,0x5a1e02,sh=0x1f8f4a,sh2=0x0f5a2c,acc=0xff7a1a,shoe=0xffffff),'3',p,d,w=.92,muscle=.4,nr=.145,arm=.90)
    h.face(H1,eyes=(.160,2.285,.140),iris=0xf06aa8,ring=0x9a2a6a,lid=(.66,.80,-.05),lidc=0xffe3e6,cheeks=(0xff8fa6,2.13,.255),mouth=dict(z=2.015,w=.125,h=.10,curve=2.0,th=.0,teeth=False),brow=dict(c=0xc9b4b0,dz=.205,t=.020,**{'in':-.02},len=.09),clump=p.clump,extra=ex)
    y=surf(H0,0,2.02); h.add('Teeth',both(U(.0,ell((-.030,y+.03,1.965),(.030,.022,.062)),ell((.030,y+.03,1.965),(.030,.022,.062))),lambda P:P[:,2]-2.03,.01),(-.08,y-.05,1.88),(.08,y+.10,2.06),.007,360,const(0xfffdf4,.2),None,'misc',.9)
    h.add('Nose',U(.02,ell((0,-.415,2.150),(.045,.03,.026)),ell((0,-.41,2.13),(.02,.025,.03))),(-.08,-.48,2.08),(.08,-.34,2.21),.007,300,const(0xff6d8e,.25),None,'misc',.9)
    w=U(0,*[mir(whisk([(.16,-.37,2.09+.022*k),(.32,-.36,2.10+.05*k),(.50,-.28,2.09+.075*k)])) for k in(-1,0,1)]); h.add('Whiskers',w,(-.54,-.42,1.96),(.54,-.22,2.22),.0055,700,const(0xffffff,.5),None,'misc',.25)
    h.tail=(U(.03,ell((0,.30,1.02),(.13,.12,.125))),((-.55,-.5,.72),(.55,.50,2.02))); h.armclump=p.clump; h.build(headbox=((-.70,-.6,1.70),(.55,.5,3.34)),headtris=7000)
@char
def penguin():
    body=ell((0,.02,2.24),(.40,.37,.38)); H0=U(.08,body,mir(ell((.2,-.12,2.08),(.17,.19,.14)))); p0,d=fur(0x24408a,0x0e1a40,0x5a86dc,center=(0,-.3,2.2),amp=.0035); WH=hexc(0xf6f7fb)
    mask=lambda P:np.minimum(mir(ell((.135,-.32,2.27),(.17,.3,.20)))(P),ell((0,-.32,2.08),(.27,.34,.17))(P))
    def ex(P,N,C,r): k=ss(.012,-.012,mask(P)); return mix(C,WH*(.92+.08*ss(.3,.8,C[:,2]))[:,None],k),r
    h=Hero('penguin','Pen_',pal(0x1c74e0,0x0d3f8c,0xffffff,0xffffff,0x081c40,acc=0xff9a1a,shoe=0x1b2447,lace=0xffffff),'7',p0,d,w=1.06,belly=1.,muscle=.2,nr=.21,arm=1.)
    def bp(P,N): C,r=p0(P,N); k=ss(-.1,-.5,N[:,1])*ss(.2,.12,np.abs(P[:,0])); return mix(C,WH,k),r
    h.bodypaint=bp; h.face(H0,eyes=(.150,2.31,.125),iris=0x3a8be8,ring=0x0e2a6a,lid=(.72,.75,.0),lidc=0xe9ecf6,cheeks=(0xff9aa6,2.13,.25),brow=dict(c=0x101a38,dz=.185,t=.024,**{'in':.0},len=.09),extra=ex)
    y=surf(H0,0,2.14); up=both(ell((0,y+.02,2.155),(.125,.235,.075),(.10,0,0)),lambda P:2.125-P[:,2]+.10*(P[:,1]-y)*0,.012); lo=both(ell((0,y+.03,2.10),(.10,.165,.055),(.22,0,0)),lambda P:P[:,2]-2.105-.18*(P[:,1]-y),.012); bk=U(.004,up,lo)
    h.add('Beak',cut(bk,mir(ell((.035,y-.10,2.215),(.010,.022,.008))),.006),(-.16,y-.27,1.98),(.16,y+.12,2.28),.009,900,lambda P,N:(mix(np.tile(hexc(0xff9a1a),(len(P),1)),hexc(0xe0560a),np.clip(ss(2.11,2.07,P[:,2])*.8+.4*fbm(P,9),0,1)),np.full(len(P),.28,F)),lambda P,N:.0015*noise(P*A(3,.6,3),30),'misc',1.1)
    tf=U(.02,*[chain([(x*.3,.0,2.58),(x*.6,.03,2.70),(x*1.3,.10,2.76+.02*k)],[.05,.035,.010]) for k,x in enumerate((-.10,.0,.10))]); h.add('Tuft',tf,(-.2,-.08,2.5),(.2,.18,2.86),.010,420,lambda P,N:(np.tile(hexc(0x1a2c5c),(len(P),1)),np.full(len(P),.6,F)),lambda P,N:.004*noise(P*A(1,1,.3),60),'misc',.7); h.hands=0xffffff; h.band=0xff9a1a; h.build()
@char
def chick():
    H0=U(.09,ell((0,.02,2.23),(.40,.37,.37)),mir(ell((.22,-.12,2.06),(.16,.18,.13)))); p,d=fur(0xffd02a,0xf59a00,0xfff3a0,center=(0,-.3,2.15),amp=.0065)
    h=Hero('chick','Chk_',pal(0x2aa9f0,0x0f5fa8,0xffffff,0xffffff,0x0a2c50,sh=0x2aa9f0,acc=0xff5a8a,shoe=0xffffff,lace=0xff5a8a),'5',p,d,w=1.0,belly=.9,muscle=.2,nr=.19,arm=.95)
    h.face(H0,eyes=(.158,2.285,.142),iris=0x3a8be8,ring=0x12306e,lid=(.66,.74,.05),lidc=0xffb21a,cheeks=(0xff7a4a,2.11,.27),brow=dict(c=0xd06a00,dz=.205,t=.024,**{'in':-.015},len=.09),clump=p.clump)
    y=surf(H0,0,2.13); up=both(ell((0,y+.02,2.145),(.105,.20,.085),(.18,0,0)),lambda P:2.115-P[:,2],.012); lo=both(ell((0,y+.03,2.085),(.085,.145,.055),(.28,0,0)),lambda P:P[:,2]-2.092-.22*(P[:,1]-y),.012); h.add('Beak',cut(U(.004,up,lo),mir(ell((.030,y-.09,2.205),(.009,.02,.008))),.006),(-.14,y-.24,1.95),(.14,y+.13,2.28),.009,800,lambda P,N:(mix(np.tile(hexc(0xff8a1a),(len(P),1)),hexc(0xd8480a),np.clip(ss(2.10,2.05,P[:,2])*.8+.3*fbm(P,9),0,1)),np.full(len(P),.28,F)),None,'misc',1.1)
    tf=U(.02,*[chain([(x*.3,.02,2.55),(x*.8,-.02,2.70),(x*1.9,.03,2.80-abs(x)*.6)],[.05,.045,.012]) for x in(-.12,-.05,.03,.11)]); h.add('Tuft',tf,(-.32,-.10,2.46),(.32,.14,2.88),.010,520,lambda P,N:(mix(np.tile(hexc(0xffb800),(len(P),1)),hexc(0xfff08a),ss(2.6,2.82,P[:,2])),np.full(len(P),.6,F)),lambda P,N:.004*noise(P*A(1,1,.3),60),'misc',.7)
    wing=lambda q:U(.03,*[chain([(q*(.50+.02*k),.09,1.30-.10*k),(q*(.62+.03*k),.20,1.18-.13*k),(q*(.66+.05*k),.30,1.02-.13*k)],[.07,.055,.018]) for k in range(3)])
    h.tail=(U(.03,*[chain([(x,.20,1.05),(x*1.8,.36,1.12),(x*2.8,.48,1.26)],[.07,.055,.018]) for x in(-.07,0,.07)]),((-.56,-.5,.72),(.56,.62,2.02))); h.build()
@char
def alien():
    p,d=smooth_skin(0x66dd3a,0x1f8a2e,0xb8ff7a,rough=.32,spots=0x2f9e3a,pores=.0007)
    H0=U(.10,ell((0,.04,2.30),(.44,.40,.37)),ell((0,-.10,2.06),(.23,.22,.20)),mir(ell((.22,-.12,2.14),(.13,.15,.10)))); an=mir(chain([(.13,.02,2.60),(.17,.01,2.76),(.26,-.02,2.88)],[.030,.020,.018])); ears=mir(ell((.44,.03,2.20),(.09,.035,.055),(0,-.5,.3))); H1=U(.03,H0,an,ears)
    h=Hero('alien','Bli_',pal(0x2f6bff,0x163a9e,0xffffff,0xffffff,0x081a4a,acc=0x25d0ff,shoe=0x161a2e,lace=0x25d0ff,sole=0xc8f6ff),'2',p,d,w=.92,muscle=.45,nr=.12,arm=.9)
    def ex(P,N,C,r): g=np.exp(-((np.abs(P[:,0])-.0)/.01)**2)*0; return C,r
    h.face(H1,eyes=(.195,2.275,.185),iris=0x8a4dff,ring=0x160830,inner=0x4de8ff,isize=.95,pupil=.42,sclera=0x0a0614,lid=(.66,.70,.30),lidc=0xb8ff7a,yaw=.34,mouth=dict(x=.0,z=2.035,w=.125,h=.095,curve=1.8,th=.032),brow=None,cheeks=(0x9dff5a,2.08,.24))
    h.add('Bulbs',mir(sph((.275,-.02,2.915),.068)),(-.37,-.12,2.82),(.37,.08,3.02),.010,420,lambda P,N:(mix(np.tile(hexc(0xff5ad8),(len(P),1)),A(1,.85,1),ss(.2,.9,N[:,2])),np.full(len(P),.2,F)),None,'glow',.8); h.band=0x25d0ff; h.build(headbox=((-.64,-.6,1.70),(.64,.55,3.0)))
@char
def imp():
    p,d=smooth_skin(0xe0281c,0x7a0a10,0xff6a3a,rough=.40,pores=.0012); H0=U(.08,ell((0,.02,2.26),(.375,.35,.34)),ell((0,-.20,2.02),(.20,.17,.12)),mir(ell((.21,-.14,2.10),(.13,.15,.10)))); H0=U(.05,H0,ell((0,-.37,2.155),(.06,.06,.045)),mir(cap((.08,-.335,2.40),(.27,-.24,2.475),.045,.05)))
    ear=mir(U(.02,cone3((.34,.04,2.24),(.66,.10,2.36),.10,.012))); H1=U(.04,H0,ear); inn=mir(cone3((.40,-.05,2.26),(.60,.03,2.34),.05,.01)); H1=cut(H1,inn,.02)
    h=Hero('imp','Imp_',pal(0x22202c,0x0f0d16,0xff7a1a,0xffc21a,0x5a1002,acc=0xff3a1a,shoe=0x1c1a24,lace=0xff7a1a,sole=0xff9a3a),'66',p,d,w=.95,muscle=.8,nr=.15); h.claw=(0x1c0e10,1.1)
    def ex(P,N,C,r): return mix(C,hexc(0x8a1424),ss(.012,-.002,inn(P))),r
    h.face(H1,eyes=(.150,2.275,.130),iris=0xffc21a,ring=0xc23a00,lid=(.60,.70,-.32),lidc=0xa8141a,slit=.55,pupil=.36,mouth=dict(x=.02,z=2.045,w=.175,h=.10,curve=1.5,tilt=.12,th=.035,fangs=.62),brow=dict(c=0x2a0608,dz=.175,t=.026,**{'in':.05},len=.10),extra=ex,cheeks=(0xff7a4a,2.12,.24))
    hr=mir(chain([(.20,-.08,2.50),(.29,-.12,2.66),(.27,-.17,2.80),(.21,-.19,2.89)],[.075,.058,.036,.010])); h.add('Horns',hr,(-.42,-.28,2.42),(.42,.06,2.93),.010,800,lambda P,N:(mix(np.tile(hexc(0x2a1a1c),(len(P),1)),hexc(0xe8c9a0),ss(2.55,2.86,P[:,2])),np.full(len(P),.32,F)),lambda P,N:.006*np.abs(np.sin(P[:,2]*62+P[:,0]*10)),'misc',.9)
    rg=np.random.default_rng(3); fl=[flame((x,.10+.05*abs(x)*0+q,2.52-.5*x*x),.30+.10*rg.random()-.35*abs(x),.085,x*.5,rg.random()*6) for x,q in((-.13,0),(-.045,-.06),(.045,.02),(.13,-.03),(0,.12),(-.09,.15),(.09,.16),(0,.24))]
    FL=U(.03,*fl); h.add('Hair',FL,(-.36,-.18,2.36),(.36,.46,3.06),.011,1300,flamepaint(2.45,2.95),None,'glow',.8)
    t=[(0,.12,.98),(0,.36,.84),(.05,.58,.80),(.14,.74,.94),(.18,.80,1.12)]; sp=U(.01,both(ell((.20,.82,1.21),(.10,.03,.12),(0,0,.5)),lambda P:-(P[:,2]-1.12),.01),cone3((.20,.82,1.22),(.22,.84,1.38),.08,.008)); h.tail=(U(.02,chain(t,[.13,.065,.05,.042,.036],.04),sp),((-.56,-.5,.68),(.56,.95,2.02))); h.build(headbox=((-.76,-.6,1.70),(.76,.55,2.8)))
@char
def robot():
    ME,DK=hexc(0xc9d2de),hexc(0x2a3140)
    def rbox(c,s,r): 
        c,s=A(*c),A(*s)-r
        def f(P): q=np.abs(P-c)-s; return np.sqrt((np.maximum(q,0)**2).sum(1))+np.minimum(q.max(1),0)-r
        return f
    def ln(x,s,w=.006): return np.exp(-(((x/s-.5)%1-.5)*s/w)**2)
    def paint(P,N):
        n=fbm(P,5,4,2); C=np.tile(ME,(len(P),1))*(1+.10*n)[:,None]; g=np.maximum(ln(P[:,2],.135),ln(np.arctan2(P[:,0],-P[:,1])*.35,.22)*(P[:,2]<1.8)); C=C*(1-.55*g)[:,None]; sc=ss(.42,.6,fbm(P,14,3,7)); C=mix(C,A(.55,.42,.34),sc*.25); return C,np.clip(.26+.22*n+.3*g,.1,1),np.full(len(P),.85,F)
    det=lambda P,N:-.006*np.maximum(ln(P[:,2],.135,.005),ln(np.arctan2(P[:,0],-P[:,1])*.35,.22,.005)*(P[:,2]<1.8))+.0006*fbm(P*A(1,1,6),40,2)
    H0=rbox((0,-.0,2.24),(.42,.36,.33),.11); vis=rbox((0,-.345,2.27),(.345,.07,.165),.05); H1=cut(U(.01,H0,rbox((0,-.33,2.27),(.385,.055,.205),.05)),vis,.01); H1=U(.012,H1,mir(lambda P:np.maximum(np.sqrt((P[:,1])**2+(P[:,2]-2.24)**2)-.13,np.abs(P[:,0]-.44)-.045)-.012),rbox((0,-.31,1.985),(.23,.09,.06),.03),cap((0,0,2.5),(0,0,2.60),.09,.07))
    h=Hero('robot','Rob_',pal(0xffc21a,0x2a3140,0x1c2230,0x1c2230,0xfff3c4,sh=0x2a3140,sh2=0xffc21a,acc=0x25d0ff,shoe=0x2a3140,lace=0x25d0ff,sole=0xc8f6ff),'8',paint,det,w=1.02,muscle=.35,nr=.13,arm=1.0); h.H0=H0;h.headf=H1;h.hd=lambda P,N:.0006*fbm(P*A(1,1,6),40,2)-.004*np.exp(-((np.abs(P[:,2]-2.42))/.005)**2)+.006*ss(.016,.010,np.sqrt((np.abs(P[:,0])-.33)**2+(P[:,2]-2.49)**2))*(P[:,1]<-.3)
    def hp(P,N):
        C,r,m=paint(P,N); C=np.tile(ME,(len(P),1))*(1+.12*fbm(P,5,4,2))[:,None]*(1-.5*np.exp(-((np.abs(P[:,2]-2.42))/.007)**2))[:,None]; k=(np.abs(P[:,0])>.42)*1.; C=mix(C,hexc(0xff4a5a),k*ss(.105,.095,np.sqrt(P[:,1]**2+(P[:,2]-2.24)**2))); v=ss(.012,.0,vis(P)); C=mix(C,A(.02,.02,.03),v); b=ss(2.06,2.055,P[:,2])*(P[:,1]<-.36); C=mix(C,DK,b*(np.sin(P[:,0]*95)>0)); fr=ss(.21,.20,np.abs(P[:,2]-2.27))*(P[:,1]<-.35)*(1-v); C=mix(C,DK,fr); return C,r*(1-v)+.3*v,m*(1-v)
    h.hp=hp
    h.add('Visor',rbox((0,-.325,2.27),(.345,.05,.165),.045),(-.40,-.42,2.05),(.40,-.24,2.49),.010,500,const(0x05070d,.06),None,'eye',1.0)
    for tag,q in(('L',-1),('R',1)):
        e=both(U(.012,ell((q*.155,-.375,2.29),(.085,.022,.095))),lambda P:-(P[:,2]-2.205-.10*np.exp(-((P[:,0]-q*.155)/.05)**2)*0),.01); h.add('Eye_'+tag,e,(q*.155-.12,-.42,2.16),(q*.155+.12,-.33,2.42),.007,420,(lambda q:lambda P,N:(mix(np.tile(hexc(0x35f0ff),(len(P),1)),A(1,1,1),ss(.030,.020,np.sqrt((P[:,0]-q*.155+.03)**2+(P[:,2]-2.33)**2))),np.full(len(P),.2,F)))(q),None,'glow',.9)
    h.add('Smile',chain([(x,-.385,2.155+1.6*x*x) for x in np.linspace(-.10,.10,7)],[.013]*7,.003),(-.15,-.42,2.12),(.15,-.35,2.21),.006,260,const(0x35f0ff,.2),None,'glow',.6); h.add('Antenna',U(.004,cap((0,0,2.58),(0,0,2.80),.018),*[lambda P,z=z:np.sqrt((np.sqrt(P[:,0]**2+P[:,1]**2)-.035)**2+(P[:,2]-z)**2)-.010 for z in(2.64,2.69,2.74)]),(-.07,-.07,2.56),(.07,.07,2.84),.007,420,lambda P,N:(np.tile(ME,(len(P),1)),np.full(len(P),.25,F),np.full(len(P),.9,F)),None,'misc',.6); h.add('Bulb',sph((0,0,2.85),.062),(-.09,-.09,2.76),(.09,.09,2.94),.010,260,const(0xff4a6a,.2),None,'glow',.6); h.build(headtris=5000)
def leaf(c,L,wd,rot,cup=.0):
    c=A(*c);R=rotm(*rot)
    def f(P):
        q=(P-c)@R; t=np.clip(q[:,2]/L,0,1); w_=wd*np.clip(np.sin(math.pi*t**.75),0,1)**.8+.004; y=q[:,1]+.35*q[:,2]**2/L-cup*q[:,0]**2/wd; d=np.sqrt((np.maximum(np.abs(q[:,0])-w_,0))**2+y**2+(np.maximum(np.maximum(-q[:,2],q[:,2]-L),0))**2)-.013; return d*.7
    return f
@char
def sprout():
    p,d=smooth_skin(0x7ccf3a,0x2f7d1e,0xc8f27a,rough=.45,pores=.0012); H0=U(.09,ell((0,.02,2.23),(.40,.37,.37)),mir(ell((.21,-.13,2.07),(.15,.17,.12)))); H1=U(.03,H0,cap((0,.02,2.55),(0,.02,2.68),.06,.035),mir(leaf((.36,.02,2.22),.30,.075,(0,1.15,.0))))
    vein=lambda P:np.exp(-(np.abs(fbm(P,2.8,3,5))/.022)**2)
    def pt(P,N): C,r=p(P,N); return mix(C,hexc(0xb8ec6a),vein(P)*.6),r
    h=Hero('sprout','Spr_',pal(0xffd23d,0xe0a010,0x2a8a3a,0x1f6a2c,0xfff4c0,sh=0x2a8a3a,sh2=0x185a24,acc=0x5fbf2f,shoe=0x5a3a22,lace=0xc8f27a,sole=0xe6d8b8),'12',pt,lambda P,N:d(P,N)+.003*vein(P),w=.94,muscle=.3,nr=.14,arm=.92)
    h.face(H1,eyes=(.158,2.265,.145),iris=0x9a5a22,ring=0x3c1c08,lid=(.68,.76,-.02),lidc=0xb4e86a,cheeks=(0xff8a5a,2.10,.25),mouth=dict(z=2.045,w=.15,h=.11,curve=1.9,th=.035),brow=dict(c=0x2c6a1c,dz=.205,t=.024,**{'in':-.01},len=.09))
    lv=U(.004,*[leaf((.27*math.cos(a),.02+.24*math.sin(a),2.46),.27+.04*math.sin(a*3),.085,(-.95*math.sin(a),.95*math.cos(a),0) if False else (math.sin(a)*-1.05,math.cos(a)*1.05,0)) for a in np.linspace(0,2*math.pi,11)[:-1]]); LP=lambda P,N:(mix(mix(np.tile(hexc(0x3f9e2a),(len(P),1)),hexc(0x1f6a1c),np.clip(.5+fbm(P,8),0,1)*.6),hexc(0xa8e85a),ss(.4,.9,np.abs(np.sin((P[:,0]*1.+P[:,2]*2.2)*34)))*.25),np.full(len(P),.42,F)); LD=lambda P,N:.004*np.abs(np.sin((P[:,0]+P[:,2]*2.2)*34))
    h.fit('Leaves',lv,(0,0,2.5),(.75,.75,.45),tris=1500,paint=LP,det=LD,weight=.8)
    st=U(.02,chain([(0,.02,2.62),(.02,.01,2.78),(-.01,-.01,2.92)],[.035,.026,.022]),leaf((0,-.01,2.90),.27,.09,(0,1.15,0)),leaf((0,-.01,2.90),.25,.085,(0,-1.2,0))); h.fit('Stem',st,(0,0,2.8),(.5,.3,.35),tris=800,paint=LP,det=LD,weight=.8)
    fl=U(.006,*[ell((-.01+.062*math.cos(a),-.045,2.955+.062*math.sin(a)),(.042,.022,.042)) for a in np.linspace(0,2*math.pi,6)[:-1]],sph((-.01,-.062,2.955),.032)); h.fit('Flower',fl,(0,0,2.95),(.2,.2,.2),tris=600,paint=lambda P,N:(mix(np.tile(hexc(0xff6db0),(len(P),1)),hexc(0xffd23d),ss(.040,.032,np.sqrt((P[:,0]+.01)**2+(P[:,2]-2.955)**2))),np.full(len(P),.4,F)),weight=.8); h.build(headbox=((-.8,-.6,1.7),(.8,.55,2.85)))
@char
def rock():
    rg=np.random.default_rng(12); D=rg.normal(size=(46,3)); D/=np.linalg.norm(D,axis=1,keepdims=True); D=D.astype(F); off=(1+rg.uniform(-.07,.05,46)).astype(F)
    def fac(c,r):
        c,r=A(*c),A(*r); sup=np.sqrt(((D*r)**2).sum(1))*off
        def f(P): v=(P-c)@D.T-sup; m=v.max(1); return m+.012*np.log(np.exp((v-m[:,None])/.012).sum(1))*.9
        return f
    H0=U(.05,fac((0,.02,2.24),(.42,.39,.375)),mir(ell((.17,-.30,2.42),(.13,.07,.05))),ell((0,-.36,2.16),(.075,.06,.055)))
    B,Dk,L=hexc(0x8d8a96),hexc(0x4b4856),hexc(0xc4c0cc); crk=lambda P:np.exp(-(np.abs(fbm(P,2.1,4,21))/.014)**2); T=scales(scat(U(.05,H0,ell((0,0,1.25),(.95,.45,.95))),(-1.,-.6,.2),(1.,.6,2.75),.03,lambda P:np.full(len(P),.12,F)),.05,.25)
    def p(P,N):
        n=fbm(P,4,5,2); C=np.tile(B,(len(P),1)); C=mix(C,Dk,np.clip(.35+.9*n-.4*N[:,2],0,1)*.75); C=mix(C,L,ss(.25,.6,fbm(P,11,3,8))*.6); C=mix(C,Dk*.45,crk(P)*.95); ms=ss(.25,.75,N[:,2]+.9*fbm(P,5,3,14))*ss(1.6,2.2,P[:,2]); C=mix(C,mix(np.tile(hexc(0x4f8a2a),(len(P),1)),hexc(0x9ccf4a),np.clip(.5+fbm(P,24,2),0,1)),ms); return C,.86-.1*n
    det=lambda P,N:.007*fbm(P,18,4)+.006*T(P)-.010*crk(P)+.004*noise(P,55)*ss(.25,.75,N[:,2]+.9*fbm(P,5,3,14))*ss(1.6,2.2,P[:,2])
    h=Hero('rock','Rok_',pal(0xff7a1a,0xb04a06,0x22202a,0x22202a,0xffd8a8,sh=0x2c2a36,sh2=0xff7a1a,acc=0xff7a1a,shoe=0x3a3844),'0',p,det,w=1.12,belly=.5,muscle=1.,nr=.21,arm=1.28)
    h.face(H0,eyes=(.160,2.305,.125),iris=0xffa21a,ring=0x7a3200,lid=(.52,.70,-.05),lidc=0x5c5966,lidt=.03,mouth=dict(x=.01,z=2.045,w=.17,h=.09,curve=1.3,tilt=.08,th=.045),brow=None)
    cr=U(.004,*[both(cap(a,b,r,r*.55),lambda P:P[:,2]-9,.01) for a,b,r in(((.20,.10,2.50),(.31,.10,2.76),.055),((.29,.08,2.46),(.45,.09,2.62),.042),((.12,.16,2.54),(.15,.19,2.74),.038))]); h.fit('Crystals',cr,(.25,.1,2.6),(.35,.25,.3),tris=420,paint=lambda P,N:(mix(np.tile(hexc(0x3af0e0),(len(P),1)),hexc(0xd8fffb),np.clip(np.abs(N[:,0])*.8,0,1)),np.full(len(P),.1,F)),mat='glow',weight=.6); h.build()
@char
def snowman():
    sp=lambda P:(noise(P,190,3)>.72)*1.
    def p(P,N): n=fbm(P,4,4,2); C=np.tile(hexc(0xf4f8ff),(len(P),1)); C=mix(C,hexc(0xa9c4ee),np.clip(.30*ss(.0,1,N[:,1])+.35*ss(.1,-.9,N[:,2])+.45*n,0,1)); return C,.72-.5*sp(P)
    det=lambda P,N:.006*fbm(P,16,4)+.0015*noise(P,120); H0=U(.06,sph((0,.0,2.24),.385),mir(ell((.2,-.18,2.10),(.13,.15,.10)))); 
    h=Hero('snowman','Sno_',pal(0x2fa8e8,0x145a9a,0xffffff,0xffffff,0x0a2c50,sh=0xffffff,sh2=0x2fa8e8,acc=0x2fa8e8,shoe=0xeef6ff,lace=0xff3a4a),'32',p,det,w=1.10,belly=1.5,muscle=0,nr=.19,arm=1.0); h.hands=0xe0303a; h.band=0xe0303a
    h.face(H0,eyes=(.145,2.315,.125),iris=0x2a6ad0,ring=0x0a1c50,lid=(.70,.78,.0),lidc=0xdfeaff,cheeks=(0xff9ab0,2.14,.25),mouth=dict(z=2.075,w=.16,h=.11,curve=1.9,th=.035),brow=dict(c=0x3a2414,dz=.185,t=.018,**{'in':-.01},len=.10))
    y=surf(H0,0,2.215); h.fit('Carrot',cap((0,y+.05,2.215),(.02,y-.30,2.185),.062,.010),(0,y-.1,2.2),(.12,.35,.12),tris=500,paint=lambda P,N:(mix(np.tile(hexc(0xff8a1a),(len(P),1)),hexc(0xd85a08),np.clip(.4+fbm(P,14),0,1)*.6),np.full(len(P),.5,F)),det=lambda P,N:.004*np.sin(P[:,1]*95+4*noise(P,9)),h=.014)
    dm=both(cut(ell((0,.05,2.42),(.425,.42,.345)),lambda P:sph((0,.0,2.24),.375)(P),.01),lambda P:2.475+.10*P[:,1]-P[:,2],.02); cf=lambda P:np.sqrt((np.sqrt(P[:,0]**2+(P[:,1]-.03)**2)-.365)**2*1.6+((P[:,2]-2.475-.10*P[:,1])*.78)**2)-.052; an=lambda P:np.arctan2(P[:,0],-(P[:,1]-.03)); pm=lambda P:sph((0,.06,2.80),.092)(P)-.014*noise(P,42)
    rb=lambda P:np.abs(np.sin(an(P)*22)); h.fit('Beanie',U(.012,dm,cf,pm),(0,.05,2.62),(.5,.5,.32),h=.02,tris=1700,paint=lambda P,N:(np.where((pm(P)<.02)[:,None],hexc(0xffffff),np.where(((cf(P)<.006)|(np.abs(P[:,2]-2.62)<.018))[:,None],hexc(0xffffff),hexc(0x2a6fe0)))*(.80+.2*rb(P))[:,None],np.full(len(P),.9,F)),det=lambda P,N:.008*rb(P)+.004*np.abs(np.sin(P[:,2]*110)),mat='cloth')
    sc=U(.03,lambda P:np.sqrt((np.sqrt((P[:,0]/1.08)**2+(P[:,1]-.0)**2)-.265)**2+((P[:,2]-1.735-.05*P[:,1])*.85)**2)-.088,both(chain([(.17,-.27,1.72),(.23,-.36,1.55),(.25,-.375,1.34)],[.09,.09,.10]),lambda P:np.abs(P[:,1]+.34-.05*(P[:,2]-1.5))-.045,.02))
    stp=lambda P:np.where((P[:,2]>1.62)|(P[:,0]<.1),np.arctan2(P[:,0],-P[:,1])*7,P[:,2]*26); h.bodyparts.add('Scarf'); h.fit('Scarf',sc,(0,0,1.6),(.5,.55,.45),tris=1100,paint=lambda P,N:(mix(np.tile(hexc(0xe0303a),(len(P),1)),hexc(0xfff4ea),ss(-.15,.15,np.sin(stp(P))-.35)),np.full(len(P),.9,F)),det=lambda P,N:.005*np.abs(np.sin(P[:,2]*80+P[:,0]*22))*np.abs(np.sin(P[:,0]*85+P[:,1]*85)),mat='cloth'); h.build()
@char
def octopus():
    p0,d=smooth_skin(0xc246c8,0x5a1a8a,0xff8ae0,rough=.26,spots=0x7a2ab0,pores=.0009); H0=U(.10,ell((0,.08,2.40),(.42,.42,.41)),ell((0,-.05,2.10),(.33,.30,.22)),mir(ell((.2,-.14,2.08),(.13,.15,.11)))); rgs=lambda P:np.clip(np.cos(np.sqrt(((np.abs(P[:,0])-.22)*1.)**2+(P[:,2]-2.62)**2+(P[:,1]+.1)**2)*70),0,1)
    h=Hero('octopus','Oct_',pal(0x12b5a0,0x0a6a62,0xffffff,0xffffff,0x04302c,acc=0x12b5a0,shoe=0xffffff,lace=0xc246c8),'8',p0,d,w=.96,muscle=.3,nr=.15,arm=.95); h.fitk=(1.14,-.165,1.93)
    h.face(H0,eyes=(.165,2.235,.145),iris=0xffc83a,ring=0x9a4a00,lid=(.60,.76,.12),lidc=0xe86ad8,cheeks=(0xff6aa0,2.08,.25),mouth=dict(x=.02,z=2.035,w=.145,h=.095,curve=1.8,tilt=.10,th=.033),brow=dict(c=0x4a1470,dz=.205,t=.024,**{'in':.02},len=.10))
    TT=[];SK=[]
    for a,L in((-.35,1.),(.62,.9),(2.52,.95),(3.5,1.),(1.25,.8),(1.9,.85)):
        ca,sa=math.cos(a),math.sin(a); P_=[(ca*.24,sa*.17+.02,1.05),(ca*.50,sa*.38+.02,.98),(ca*.66*L,sa*.60*L,.68),(ca*.80*L,sa*.76*L,.36),(ca*1.0*L,sa*.94*L,.22),(ca*1.14*L,sa*1.02*L,.36),(ca*1.06*L,sa*.94*L,.46)]; R_=[.105,.10,.085,.068,.052,.036,.018]; sP=[tuple(v) for v in spl(P_)]; TT.append(chain(sP,spl([(r,) for r in R_])[:,0],.02))
        for i in range(1,6):
            for t in(.0,.33,.66): q=A(*P_[i])*(1-t)+A(*P_[min(i+1,6)])*t; r=R_[i]*(1-t)+R_[min(i+1,6)]*t; o=A(-ca*.45,-sa*.45,-.9) if i<4 else A(ca*.2,sa*.2,1.); o/=np.linalg.norm(o); SK.append(sph(q-o*0+o*(r*.86),r*.46))
    T_=U(.03,*TT); S_=U(.0,*SK); full=U(.012,T_,S_); h.badd('Tentacles',full,(-1.35,-.62,.10),(1.35,1.16,1.18),.016,5200,lambda P,N:(lambda C,r:(mix(C,hexc(0xffc4ee),ss(.012,.0,S_(P))),r))(*p0(P,N)),d,'skin',.8); h.build()
@char
def ghost():
    def p(P,N): n=fbm(P,2.4,4,2); C=np.tile(hexc(0xf6f4ff),(len(P),1)); C=mix(C,hexc(0xb6a8f0),np.clip(.30*ss(0,1,N[:,1])+.55*ss(1.2,.4,P[:,2])+.5*n,0,1)*.8); return mix(C,hexc(0x9ff0ff),ss(.55,.40,P[:,2])*.7),np.full(len(P),.55,F)
    det=lambda P,N:.004*noise(P,9)+.0006*noise(P,140); H0=U(.10,ell((0,.02,2.26),(.38,.36,.36)),ell((0,-.02,2.0),(.32,.29,.22)),chain([(0,.04,2.55),(.02,.10,2.70),(.10,.16,2.78),(.17,.15,2.73)],[.14,.085,.05,.02],.05))
    h=Hero('ghost','Gho_',pal(0x7a3dff,0x3f1a9a,0xffffff,0xffffff,0x1c0a4a),'13',p,det,w=1.0,muscle=0,nr=.22,arm=.95); h.legs=False; h.hands=None; h.pel=lambda P:np.full(len(P),9.,F)
    a=lambda P:np.arctan2(P[:,0],-P[:,1])
    def body(P):
        z=P[:,2]; t=np.clip((1.75-z)/1.35,0,1); r=.23+.12*ss(0,.25,t)+.17*t**1.3; fo=.045*ss(.62,1.,t)*np.sin(a(P)*9+2.*np.sin(z*3))+.012*ss(.6,.8,t)*np.sin(a(P)*21+z*4); d_=np.sqrt(P[:,0]**2+(P[:,1]*1.12-.05*t)**2)-r-fo; hem=.42+.085*np.sin(a(P)*9+2.5)+.04*np.sin(a(P)*4); inn=cap((0,.03,.2),(0,.03,.62),.40,.22)(P); return smax(smax(smax(d_,hem-z,.03),z-1.8,.03),-inn,.02)*.8
    h.body=U(.09,body,h.torso,h.neck); h.tail=(lambda P:np.full(len(P),9.,F),((-.68,-.66,.24),(.68,.72,2.02)))
    h.face(H0,eyes=(.155,2.265,.150),iris=0x7a4dff,ring=0x1c0a4a,inner=0x5af0ff,isize=.86,pupil=.40,sclera=0x14082e,lid=(.80,.84,-.05),lidc=0xe8e2ff,cheeks=(0xffa0c8,2.10,.25),mouth=dict(z=2.05,w=.135,h=.15,curve=1.4,th=.0,teeth=False,**{'in':0x5a1c7a}),brow=dict(c=0x8a78c8,dz=.215,t=.020,**{'in':-.025},len=.085)); h.build(bodytris=4200)
@char
def wizcat():
    p,d=fur(0x7a4fc4,0x3a1c78,0xb48cf0,center=(0,-.3,2.13)); MZ=mir(ell((.085,-.33,2.095),(.115,.10,.085))); H0=U(.08,ell((0,.02,2.23),(.40,.36,.345)),MZ,mir(ell((.25,-.10,2.09),(.14,.17,.12))),ell((0,-.27,1.99),(.11,.09,.06)))
    ear=mir(both(cap((.27,.03,2.44),(.40,.04,2.76),.145,.012),lambda P:np.abs(P[:,1]-.03)-.065,.03)); inn=mir(cap((.285,-.05,2.48),(.385,-.03,2.68),.075,.01)); H1=cut(U(.04,H0,ear),inn,.02)
    def ex(P,N,C,r): C=mix(C,hexc(0xffa0c0),ss(.012,-.002,inn(P))); return mix(C,hexc(0xf6eeff)*A(1,1,1),ss(.02,-.02,U(.03,MZ,ell((0,-.27,1.99),(.12,.10,.07)))(P))*.9),r
    h=Hero('wizcat','Wiz_',pal(0x2a2f8f,0x14164e,0xffd23d,0xffd23d,0x0a0a2c,acc=0x7a4fc4,shoe=0x20246e,lace=0xffd23d),'9',p,d,w=.92,muscle=.45,nr=.145,arm=.9); h.claw=(0xf0e8ff,.8); h.armclump=p.clump
    h.face(H1,eyes=(.165,2.265,.140),iris=0x3af07a,ring=0x0a6a3a,slit=.45,pupil=.42,lid=(.62,.70,-.18),lidc=0x5a30a0,mouth=dict(z=2.035,w=.12,h=.075,curve=2.6,th=.028,fangs=.6),brow=None,clump=p.clump,extra=ex)
    h.fit('Nose',U(.02,ell((0,-.425,2.150),(.045,.03,.024)),ell((0,-.42,2.13),(.02,.025,.025))),(0,-.42,2.14),(.1,.1,.1),h=.01,tris=260,paint=const(0xff7aa8,.25)); h.add('Whiskers',U(0,*[mir(whisk([(.14,-.40,2.10+.02*k),(.34,-.38,2.11+.05*k),(.56,-.27,2.08+.085*k)])) for k in(-1,0,1)]),(-.6,-.46,1.94),(.6,-.22,2.24),.0055,700,const(0xffffff,.5),None,'misc',.25)
    hat=U(.03,both(ell((0,.05,2.515),(.47,.46,.05),(-.10,0,0)),lambda P:-P[:,2],.01),chain([(0,.05,2.50),(.0,.07,2.74),(.05,.10,2.95),(.16,.10,3.08),(.27,.06,3.04)],[.285,.19,.11,.06,.018],.05)); st=scat(hat,(-.6,-.6,2.4),(.6,.7,3.2),.03,lambda P:np.full(len(P),.19,F),5); ST=cKDTree(st)
    def hp(P,N):
        C=mix(np.tile(hexc(0x2c2a96),(len(P),1)),hexc(0x14124e),np.clip(.4+fbm(P,4),0,1)); r=np.full(len(P),.75,F); dd,i=ST.query(P,workers=-1); v=P-st[i]; a_=np.arctan2(v[:,2],v[:,0]); s=(.026+.017*np.cos(a_*5))*1.; k=ss(.004,-.004,dd-s); C=mix(C,hexc(0xffd84a),k); b=ss(.006,-.002,np.abs(P[:,2]-2.60-.05*P[:,1])-.030)*(np.sqrt(P[:,0]**2+(P[:,1]-.05)**2)<.36); C=mix(C,hexc(0xffc21a),b); return C,r*(1-.5*np.maximum(k,b))
    h.fit('Hat',hat,(0,.05,2.8),(.6,.6,.45),tris=1700,paint=hp,det=lambda P,N:.0012*np.sin(P[:,0]*420)*np.sin(P[:,2]*420)+.006*fbm(P,7,2),mat='cloth',h=.022); h.tail=(chain([(0,.16,.98),(.02,.40,.88),(.08,.62,.96),(.12,.74,1.20),(.05,.80,1.44),(-.06,.80,1.55)],[.085,.075,.07,.066,.062,.045],.04),((-.56,-.5,.70),(.56,.94,2.02))); h.build(headbox=((-.62,-.6,1.70),(.62,.55,2.86)))
@char
def cloud():
    rg=np.random.default_rng(4); BL=[((0,.02,2.24),.36)]+[((.40*math.cos(a),.10+.28*math.sin(a),2.10+.16*math.sin(a*2.3)),.17+.03*math.sin(a*5)) for a in np.linspace(-.35,math.pi+.35,9)]+[((.30*math.cos(a),.08+.12*math.sin(a),2.50+.09*math.sin(a*1.0)),.165) for a in np.linspace(0,2*math.pi,7)[:-1]]+[((0,.05,2.66),.165),((.13,-.10,2.60),.12),((-.14,-.09,2.61),.12)]; H0=U(.035,*[sph(c_,r_) for c_,r_ in BL])
    def p(P,N): n=fbm(P,3.4,5,2); C=np.tile(hexc(0xf4f7ff),(len(P),1)); C=mix(C,hexc(0x8fa6d8),np.clip(.50*ss(.25,-.8,N[:,2])+.20*ss(0,1,N[:,1])+.55*n,0,1)*.85); return C,np.full(len(P),.88,F)
    det=lambda P,N:.012*fbm(P,9,4,3); h=Hero('cloud','Clo_',pal(0x39426e,0x1c2244,0xffd23d,0xffd23d,0x0c1024,acc=0xffd23d,shoe=0x2c3460,lace=0xffd23d),'4',p,det,w=1.0,belly=.3,muscle=.3,nr=.17,arm=1.0)
    h.face(H0,eyes=(.150,2.275,.138),iris=0x3a7bf0,ring=0x0e2264,lid=(.66,.76,.0),lidc=0xd4e0ff,cheeks=(0xffa0b8,2.12,.235),mouth=dict(x=0,z=2.07,w=.13,h=.10,curve=1.9,th=.033),brow=dict(c=0x4a5890,dz=.20,t=.026,**{'in':.0},len=.09),clump=lambda P:.014*fbm(P,7,3,5))
    zz=lambda x,z,s,q: both(poly2([(x-.02*s*q,z+.12*s),(x+.05*s*q,z+.12*s),(x+.02*s*q,z+.03*s),(x+.065*s*q,z+.03*s),(x-.03*s*q,z-.14*s),(x-.0*s,z-.015*s),(x-.05*s*q,z-.015*s)]),lambda P:np.abs(P[:,1]-.02)-.018,.008); h.fit('Bolts',U(0,zz(.58,2.02,1.15,1),zz(-.58,2.0,1.0,-1)),(0,0,2.),(.8,.15,.3),h=.02,tris=300,paint=const(0xffe03a,.3),mat='glow',weight=.6)
    dr=lambda x,y,z,r: U(.012,sph((x,y,z),r),cap((x,y,z),(x,y,z+r*2.1),r*.7,.003)); h.fit('Drops',U(0,dr(.46,-.10,1.86,.030),dr(-.47,-.06,1.84,.028),dr(.40,.22,1.80,.03),dr(-.36,.24,1.82,.026)),(0,.05,1.86),(.6,.35,.16),h=.015,tris=420,paint=const(0x4ab8ff,.05),mat='eye',weight=.5); h.build(headbox=((-.75,-.62,1.66),(.75,.62,2.95)))
@char
def clock():
    BR,BD,BL=hexc(0xe0a83a),hexc(0x7a4a12),hexc(0xffe6a0)
    def met(P,N): n=fbm(P,5,4,2); C=np.tile(BR,(len(P),1)); C=mix(C,BD,np.clip(.25+.9*n,0,1)*.55); return mix(C,BL,ss(.3,.6,noise(P,9,4))*.25),np.clip(.24+.25*n,.08,1),np.full(len(P),.88,F)
    det=lambda P,N:.0008*fbm(P,60,2)
    cx,cz=0,2.26; rad=lambda P:np.sqrt(P[:,0]**2+(P[:,2]-cz)**2); drum=lambda P:smax(rad(P)-.41,np.abs(P[:,1]-.02)-.20,.06); bez=lambda P:np.sqrt((rad(P)-.40)**2+(P[:,1]+.19)**2)-.048; dial=lambda P:smax(rad(P)-.37,np.abs(P[:,1]+.10)-.095,.02); H0=U(.01,drum,bez,mir(cap((.20,.02,2.64),(.24,.02,2.74),.035,.03)),mir(cap((.22,-.0,1.93),(.32,-.02,1.86),.05,.06)))
    def ex(P,N,C,r):
        q=rad(P);a=np.arctan2(P[:,0],P[:,2]-cz); dl=(q<.355)&(P[:,1]<-.12); W=np.tile(hexc(0xfff6dc),(len(P),1))*(1-.12*ss(.2,.36,q))[:,None]; tk=(np.abs(((a/(2*math.pi)*60+.5)%1)-.5)<.12)&(q>.325)&(q<.345); big=(np.abs(((a/(2*math.pi)*12+.5)%1)-.5)*q*.52<.0085)&(q>.285)&(q<.345); W[tk|big]=hexc(0x2a1a10); W=mix(W,hexc(0xc83a2a),ss(.004,.0,np.abs(q-.272)-.002)); C=np.where(dl[:,None],W,C); return C,np.where(dl,.35,r)
    h=Hero('clock','Clk_',pal(0xb3261e,0x6a100c,0xffd98a,0xffffff,0x2a0806,acc=0xb3261e,shoe=0x5a3418,lace=0xffd98a),'12',met,det,w=1.0,belly=.35,muscle=.0,nr=.12,arm=1.0)
    h.face(U(.004,H0,dial),eyes=(.135,2.315,.115),iris=0x8a5a22,ring=0x331a06,lid=(.72,.76,.0),lidc=0xffe2a0,inset=.30,cheeks=(0xff8a6a,2.17,.22),mouth=dict(z=2.12,w=.125,h=.095,curve=1.9,th=.032,depth=.07),brow=None,extra=ex)
    h.hp=(lambda f:lambda P,N:(lambda o:(o[0],o[1],o[2]*(~((rad(P)<.36)&(P[:,1]<-.12)))*1.))(f(P,N)))(h.hp)
    h.fit('Hands',U(.004,cap((0,-.20,cz+.175),(.255,-.19,cz+.225),.020,.007),cap((0,-.20,cz+.175),(-.215,-.19,cz+.245),.024,.009),sph((0,-.205,cz+.175),.034)),(0,-.22,cz+.1),(.2,.06,.2),h=.01,tris=420,paint=const(0x1c1210,.3),weight=.7)
    bell=mir(U(.01,both(cut(ell((.25,.02,2.79),(.165,.165,.13),(0,.45,0)),ell((.24,.02,2.74),(.14,.14,.10),(0,.45,0)),.01),lambda P:-(P[:,2]-2.735+.42*(P[:,0]-.25)),.01),sph((.315,.02,2.925),.026))); ham=U(.008,cap((0,.02,2.66),(0,.02,2.86),.016),cap((-.05,.02,2.87),(.05,.02,2.87),.034)); h.fit('Bells',U(0,bell,ham),(0,0,2.8),(.5,.25,.22),h=.018,tris=1500,paint=met,det=det,weight=.8)
    key=U(.01,cap((0,.20,2.26),(0,.34,2.26),.022),mir(lambda P:np.sqrt((np.sqrt((P[:,0]-.075)**2+(P[:,2]-2.26)**2)-.055)**2+(P[:,1]-.36)**2)-.018)); h.fit('Key',key,(0,.3,2.26),(.2,.16,.12),h=.015,tris=600,paint=met,weight=.5)
    def gear_(P,c,R,n,ph): x,z=P[:,0]-c[0],P[:,2]-c[1]; q=np.sqrt(x*x+z*z);a=np.arctan2(x,z); return q-R-.016*np.tanh(4*np.sin(a*n+ph)),q
    G_=[((.0,1.33),.115,14,0),((.155,1.46),.075,10,.5),((-.14,1.47),.062,9,.2),((.12,1.18),.06,9,.9)]; win=lambda P:np.maximum(np.sqrt((P[:,0])**2+((P[:,2]-1.34)*.95)**2)-.262,P[:,1])
    def bp(P,N):
        C,r,m=met(P,N); w_=(win(P)<0); C=np.where(w_[:,None],hexc(0x22140c)[None],C)
        for i,(c,R,n,ph) in enumerate(G_): g,q=gear_(P,c,R,n,ph); k=(g<0)&w_&(q>R*.18)&~((q>R*.42)&(q<R*.74)&(np.sin(np.arctan2(P[:,0]-c[0],P[:,2]-c[1])*5)>-.3)); C=np.where(k[:,None],(hexc(0xd8a040) if i%2==0 else hexc(0xb86a3a))[None],C)
        e=np.abs(win(P)-.012)<.012; C=np.where((e&(P[:,1]<0))[:,None],BL[None],C); return C,r,m*(1-.6*w_*(C[:,0]<.2))
    def bd(P,N):
        H=.010*ss(.004,-.004,-win(P)+0)
        for c,R,n,ph in G_: g,q=gear_(P,c,R,n,ph); H=H+.007*ss(.003,-.003,g)*(win(P)<0)
        return H+.0006*fbm(P,60,2)
    h.bodypaint=bp; dd=h.det; h.det=lambda P,N:np.where((P[:,2]>1.0)&(P[:,2]<1.68)&(np.abs(P[:,0])<.36),bd(P,N),dd(P,N)); h.build(dress=False,headbox=((-.52,-.42,1.70),(.52,.42,2.80)),bodytris=2800)
@char
def dragon():
    H0=U(.09,ell((0,.05,2.28),(.375,.345,.325)),ell((0,-.32,2.10),(.235,.26,.155)),mir(ell((.235,-.09,2.09),(.13,.17,.13)))); H0=U(.045,H0,mir(sph((.095,-.535,2.185),.052)),mir(cap((.09,-.345,2.455),(.29,-.22,2.52),.045,.055))); nh=mir(ell((.10,-.585,2.195),(.020,.03,.017))); wd=mir(cone3((.36,.10,2.20),(.60,.26,2.34),.085,.012)); H1=cut(U(.04,H0,wd),nh,.015)
    pts=scat(U(.06,H1,ell((0,0,1.3),(.5,.4,.75))),(-.7,-.7,.3),(.7,.6,2.8),.022,lambda P:.026+.020*ss(-.3,.2,P[:,1])*ss(1.7,1.8,P[:,2])); pa=scat(ell((.6,-.05,1.2),(.35,.3,.65)),(.2,-.4,.5),(1.,.3,1.9),.022,lambda P:np.full(len(P),.032,F)); tl=[(0,.12,.98),(0,.38,.86),(0,.64,.68),(-.04,.88,.58),(-.14,1.08,.62),(-.24,1.18,.78)]; TL=chain(tl,[.18,.145,.11,.078,.05,.025],.05); pt=scat(TL,(-.4,.1,.4),(.3,1.3,1.2),.022,lambda P:np.full(len(P),.036,F)); T=scales(np.concatenate([pts,pa,pa*A(-1,1,1),pt]),.28,.6)
    def p(P,N): n=fbm(P,3,4,3); C=np.tile(hexc(0x12a8a0),(len(P),1)); C=mix(C,hexc(0x0a4a78),np.clip(.6*ss(.0,1,N[:,1])+.4*ss(.3,1,N[:,2])+.6*n,0,1)*.85); C=mix(C,hexc(0x8a4dff),ss(.1,.5,noise(P,3.2,9))*ss(-.2,.5,N[:,1]+.5*N[:,2])*.6); C=mix(C,hexc(0x7cffe0),ss(.75,1,T(P))*.35); s=(noise(P,130,3)>.80)*ss(-.1,.4,N[:,1]+.6*N[:,2]); return mix(C,A(1,1,1),s*.8),.36+.12*n
    det=lambda P,N:.0085*T(P); CRM=hexc(0xffe2a8)
    def ex(P,N,C,r): k=ss(2.055,1.99,P[:,2]+.3*np.abs(P[:,0]))*ss(-.02,-.2,P[:,1]); C=mix(C,CRM,k); return mix(C,hexc(0x07303a),ss(.01,-.004,nh(P))),r
    h=Hero('dragon','Dra_',pal(0x6a2fd8,0x34128a,0xffd23d,0xffffff,0x160640,acc=0x6a2fd8,shoe=0x1a1440,lace=0x7cffe0,sole=0xc8fff4),'1',p,det,w=.98,muscle=.8,nr=.17); h.claw=(0xfff0d0,1.15)
    h.face(H1,eyes=(.175,2.315,.135),iris=0xff5ad0,ring=0x6a0a7a,inner=0xffd23d,slit=.5,pupil=.40,lid=(.62,.72,-.14),lidc=0x0c6a86,mouth=dict(x=.0,z=2.055,w=.165,h=.085,curve=1.6,th=.034,fangs=.72),brow=None,extra=ex)
    HP=lambda P,N:(mix(np.tile(hexc(0xffd98a),(len(P),1)),hexc(0x9a5a2a),np.clip(.3+fbm(P,9),0,1)*.6),np.full(len(P),.32,F)); h.fit('Horns',U(.01,mir(chain([(.20,.08,2.52),(.29,.20,2.70),(.33,.36,2.80),(.31,.50,2.80)],[.075,.058,.036,.010])),*[both(cap((0,y,z),(0,y+.05,z+.13),.045,.008),lambda P:np.abs(P[:,0])-.022,.015) for y,z in((-.04,2.58),(.13,2.58),(.28,2.48))]),(0,.2,2.65),(.45,.4,.25),h=.018,tris=1300,paint=HP,det=lambda P,N:.005*np.abs(np.sin(P[:,1]*46+P[:,2]*30)),weight=.8)
    ribs=[[(.10,.24,1.50),(.42,.46,1.92),(.95,.60,2.12)],[(.42,.46,1.92),(.78,.62,1.72),(1.02,.66,1.46)],[(.42,.46,1.92),(.58,.60,1.52),(.70,.62,1.16)]]; bn=mir(U(.02,*[chain(r_,[.05,.036,.014],.02) for r_ in ribs],cap((.95,.60,2.12),(1.0,.62,2.24),.02,.004))); poly=poly2([(.10,1.50),(.42,1.93),(.95,2.13),(.93,1.78),(1.02,1.46),(.83,1.42),(.70,1.16),(.50,1.30),(.30,1.26)]); sf=lambda P:.24+.62*(np.abs(P[:,0])-.10)-.26*(np.abs(P[:,0])-.1)**2+.06*np.sin(np.abs(P[:,0])*9)*(2.-P[:,2])*.5; mem=lambda P:np.maximum(poly(MX(P)),np.abs(P[:,1]-sf(P))-.016)*.75; h.badd('Wings',U(.015,bn,mem),(-1.12,.10,1.08),(1.12,.80,2.32),.0145,3400,lambda P,N:(mix(np.tile(hexc(0x0f7f9a),(len(P),1)),mix(np.tile(hexc(0x8a3df0),(len(P),1)),hexc(0xff6ad0),ss(1.9,1.2,P[:,2])),ss(.004,.02,bn(P))),np.full(len(P),.45,F)),lambda P,N:.003*np.abs(np.sin(np.arctan2(P[:,2]-1.92,np.abs(P[:,0])-.42)*22))+.001*noise(P,60),'misc',.7)
    h.tail=(TL,((-.56,-.5,.40),(.56,1.30,2.02))); h.build(headbox=((-.7,-.75,1.7),(.7,.55,2.75)),headtris=7500)
@char
def king():
    p,d=smooth_skin(0x5f7df0,0x2a2f9a,0xa8c4ff,rough=.40,spots=0x8a6af8,pores=.001); H0=U(.08,ell((0,.02,2.25),(.36,.345,.36)),mir(ell((.19,-.16,2.09),(.13,.14,.11))),ell((0,-.24,1.96),(.13,.12,.09)),mir(ell((.37,.03,2.20),(.05,.06,.09)))); H0=U(.03,H0,U(.03,cap((0,-.33,2.29),(0,-.41,2.17),.035,.052),mir(sph((.045,-.38,2.155),.036))))
    h=Hero('king','Kng_',pal(0x5a2fc0,0x2a1270,0xffd23d,0xffd23d,0x14063c,acc=0xffc21a,shoe=0x3a1a90,lace=0xffd23d,sole=0xfff0c0),'00',p,d,w=1.05,belly=.5,muscle=.6,nr=.16)
    h.face(H0,eyes=(.145,2.30,.118),iris=0xb07aff,ring=0x3a1290,inner=0xffd23d,lid=(.62,.70,.05),lidc=0x8fa6ff,mouth=dict(z=2.035,w=.105,h=.085,curve=1.8,th=.03),brow=dict(c=0xf4f4ff,dz=.175,t=.034,**{'in':.03},len=.105),cheeks=(0xff9ad0,2.13,.22))
    HR=lambda P,N:(mix(np.tile(hexc(0xf6f7ff),(len(P),1)),hexc(0xa9b4e0),np.clip(.35-.8*noise(P*A(26,26,5),1.,3),0,1)*.8),np.full(len(P),.65,F)); HD=lambda P,N:.008*noise(P*A(26,26,5),1.,3)+.004*noise(P*A(60,60,9),1.,5); wv=lambda P:.012*np.sin(P[:,2]*24+P[:,0]*18)
    bd=U(.04,*[chain([(x,-.27+.6*x*x,1.98+.25*abs(x)),(x*.85,-.36,1.88),(x*.5,-.35,1.80),(x*.25+.02,-.32,1.735+.3*abs(x))],[.075,.085,.065,.012],.03) for x in(-.20,-.10,0,.10,.20)]); ms=mir(chain([(.02,-.405,2.095),(.12,-.40,2.085),(.22,-.32,2.09),(.29,-.27,2.16)],[.042,.045,.032,.008],.03)); h.fit('Beard',lambda P:U(.02,cut(bd,ell((0,-.36,2.03),(.11,.2,.055)),.03),ms)(P)-wv(P),(0,-.3,1.8),(.4,.3,.48),h=.02,tris=2200,paint=HR,det=HD,weight=1.)
    ha=U(.05,*[sph((.335*math.cos(a),.06+.31*math.sin(a),2.16+.05*math.sin(a*3)),.10) for a in np.linspace(-.05,math.pi+.05,8)]); h.fit('Hair',lambda P:ha(P)-wv(P),(0,.15,2.15),(.52,.42,.25),h=.022,tris=1000,paint=HR,det=HD,weight=.7)
    a_=lambda P:np.arctan2(P[:,0],-(P[:,1]-.02)); rr=lambda P:np.sqrt(P[:,0]**2+((P[:,1]-.02)*1.04)**2); tz=lambda P:2.60+.15*np.abs(np.cos(a_(P)*3))**1.6; sl=lambda P:.325+.16*(P[:,2]-2.45); band=lambda P:np.maximum(np.maximum(np.abs(rr(P)-sl(P))-.017,P[:,2]-tz(P)),2.44-P[:,2])*.8; tor=lambda z,r_,t:lambda P:np.sqrt((rr(P)-r_)**2+(P[:,2]-z)**2)-t
    tp=[(math.sin(k*math.pi/3)*.375,-math.cos(k*math.pi/3)*.375+.02,2.775) for k in range(6)]; gm=[(math.sin((k+.5)*math.pi/3)*.348,-math.cos((k+.5)*math.pi/3)*.338+.02,2.53) for k in range(6)]; h.fit('Crown',U(.012,band,tor(2.45,.328,.026),tor(2.575,.345,.012)),(0,.02,2.6),(.46,.46,.25),h=.018,tris=2200,paint=lambda P,N:(mix(np.tile(hexc(0xffc93a),(len(P),1)),hexc(0xa8620a),np.clip(.25+fbm(P,8),0,1)*.5),np.full(len(P),.2,F),np.full(len(P),.9,F)),det=lambda P,N:.002*fbm(P,30,2),weight=.9)
    CL=[hexc(x) for x in(0xff3a6a,0x3af0d0,0xffe03a)]; GP=A(*tp,*[]) if False else np.array(tp+gm,F); GT=cKDTree(GP); h.fit('Gems',U(0,*[sph(q,.040) for q in tp],*[ell(q,(.034,.034,.040)) for q in gm]),(0,.02,2.65),(.5,.5,.26),h=.016,tris=1100,paint=lambda P,N:(np.array(CL)[GT.query(P)[1]%3]*(1+.6*ss(.4,.9,N[:,2]))[:,None],np.full(len(P),.05,F)),mat='glow',weight=.5)
    def cape(P):
        t=np.clip((1.72-P[:,2])/1.38,0,1); wd=.30+.30*t; y=.24+.22*t+.10*t*t-.28*(P[:,0])**2/(wd*wd)*(1-.4*t)*.6+.030*t*np.sin(P[:,0]*24+2*np.sin(P[:,2]*4)); return np.maximum(np.maximum(np.abs(P[:,1]-y)*.8-.017,np.abs(P[:,0])-wd),np.maximum(P[:,2]-1.72,.34+.02*np.sin(P[:,0]*18)-P[:,2]))
    col=lambda P:np.sqrt((np.sqrt((P[:,0]/1.18)**2+(P[:,1]-.03)**2)-.262)**2+(P[:,2]-1.695-.10*(P[:,1]))**2)-.072
    h.badd('Cape',cape,(-.66,-.02,.28),(.66,.72,1.78),.0145,2200,lambda P,N:(mix(np.where((P[:,1:2]*0+ (N[:,1:2]>0)),mix(np.tile(hexc(0xb01030),(len(P),1)),hexc(0x5a0418),np.clip(.4+fbm(P,4),0,1)*.6),hexc(0x6a2fd8)),hexc(0xffd23d),ss(.004,.0,np.minimum(np.abs(np.abs(P[:,0])-(.30+.30*np.clip((1.72-P[:,2])/1.38,0,1)-.03)),np.abs(P[:,2]-.41))-.014)),np.full(len(P),.7,F)),lambda P,N:.0015*noise(P,120),'cloth',.8)
    h.badd('Collar',lambda P:col(P)-.010*fbm(P,16,3),(-.46,-.36,1.55),(.46,.44,1.86),.0125,1300,lambda P,N:(mix(np.tile(hexc(0xfbf8f2),(len(P),1)),hexc(0x14101c),ss(.62,.70,noise(P,15,6))),np.full(len(P),.9,F)),lambda P,N:.006*noise(P,60),'cloth',.8); h.build()
@char
def steam():
    fire=lambda P:ss(-.018,.018,P[:,0]+.020*np.sin(P[:,2]*17+3*np.sin(P[:,1]*6))+.02*noise(P,9))
    wl=lambda P:np.abs(np.sin(fbm(P*A(1,1,1.4),2.6,3,3)*9+P[:,2]*9)); vn=lambda P:np.abs(fbm(P,3.4,4,11))
    def p(P,N):
        k=fire(P);n=fbm(P,3,4,2); W=mix(np.tile(hexc(0x1f9bff),(len(P),1)),hexc(0x0a3fb8),np.clip(.4*ss(0,1,N[:,1])+.35*ss(.2,-.8,N[:,2])+.6*n,0,1)*.85); W=mix(W,hexc(0xa8f0ff),ss(.90,1.,wl(P))*.75); Fr=mix(np.tile(hexc(0x7a1c08),(len(P),1)),hexc(0x2a0a08),np.clip(.4+.9*n,0,1)*.7); g=ss(.085,.0,vn(P)); Fr=mix(Fr,hexc(0xff6a10),ss(.13,.03,vn(P))); Fr=mix(Fr,hexc(0xffd84a),ss(.045,.0,vn(P))); C=mix(W,Fr,k); C=mix(C,A(1,1,1),np.exp(-((k-.5)/.28)**2)*.55); return C,(.07+.05*n)*(1-k)+k*(.75-.4*g)
    def det(P,N): k=fire(P); return (1-k)*.004*wl(P)+k*(.010*ss(.0,.12,vn(P))+.004*fbm(P,22,3))
    H0=U(.09,ell((0,.02,2.24),(.395,.365,.37)),mir(ell((.21,-.13,2.07),(.14,.16,.12))))
    h=Hero('steam','Siz_',pal(0x1f7dff,0x0f3f9e,0xffffff,0xffffff,0x14101c,acc=0x1f9bff,shoe=0xffffff),'100',p,det,w=.98,muscle=.7,nr=.155)
    h.face(H0,eyes=(.158,2.275,.142),iris=0x2ab8ff,ring=0x0a3a9a,lid=(.62,.72,-.12),lidc=None,mouth=dict(x=.0,z=2.05,w=.165,h=.105,curve=1.5,tilt=.0,th=.036),brow=dict(c=0xffffff,dz=.20,t=.028,**{'in':.03},len=.10))
    for q in h.parts:
        if q.name=='Eye_R': q.paint=eye_paint((h.eyeC[0],h.eyeC[1],h.eyeC[2]),(.08,-1,-.03),0xff8a1a,0xa02800,.33,None,size=.68)
        if q.name=='Brows': q.paint=lambda P,N:(np.where(P[:,:1]>0,hexc(0xff8a10),hexc(0xe6fbff)),np.full(len(P),.5,F)); q.mat='misc'
    wv=U(.05,chain([(-.05,.06,2.50),(-.12,.02,2.74),(-.24,-.06,2.90),(-.40,-.12,2.90),(-.47,-.12,2.77),(-.40,-.11,2.70)],[.17,.13,.095,.07,.045,.015],.05),chain([(-.26,.10,2.44),(-.40,.12,2.60),(-.54,.08,2.62),(-.57,.05,2.54)],[.12,.075,.042,.012],.04),chain([(-.16,.26,2.42),(-.24,.38,2.58),(-.36,.44,2.60)],[.12,.07,.015],.04)); cr=lambda P:np.abs(np.sin(np.sqrt((P[:,0]+.30)**2+(P[:,2]-2.72)**2)*58)); h.fit('Wave',wv,(-.28,.1,2.65),(.45,.5,.42),h=.02,tris=1500,paint=lambda P,N:(mix(mix(np.tile(hexc(0x1f9bff),(len(P),1)),hexc(0x0a4fc8),np.clip(.4+fbm(P,5),0,1)*.6),hexc(0xeaffff),np.clip(ss(.90,1.,cr(P))*.8+ss(2.88,2.98,P[:,2]),0,1)),np.full(len(P),.06,F)),det=lambda P,N:.004*cr(P),weight=.9)
    rg=np.random.default_rng(8); FL=U(.03,*[flame((x,y,2.50-.6*x*x),h_,.09,x*.6,rg.random()*6) for x,y,h_ in((.07,-.08,.44),(.17,-.04,.42),(.28,.02,.30),(.10,.10,.50),(.22,.14,.40),(.08,.26,.36),(.33,.12,.24))]); h.fit('Flames',FL,(.2,.08,2.7),(.42,.45,.45),h=.02,tris=1500,paint=flamepaint(2.45,3.0),mat='glow',weight=.8)
    dr=U(0,*[sph(q,r_) for q,r_ in(((-.52,-.05,2.42),.035),((-.58,.0,2.28),.024),((-.50,-.16,2.12),.028),((-.62,-.12,2.72),.028))]); h.fit('Drops',dr,(-.55,-.08,2.4),(.14,.18,.42),h=.013,tris=320,paint=const(0x6fd8ff,.04),mat='eye',weight=.5)
    J0=h.pal; 
    def recolor(part,keepz):
        g=part.paint
        def f(P,N): o=list(g(P,N)); C=o[0]; b=(np.abs(C-hexc(0x1f7dff)).sum(1)<.5)[:,None]; b2=(np.abs(C-hexc(0x0f3f9e)).sum(1)<.35)[:,None]; k=(P[:,:1]>0); C=np.where(k&b2,hexc(0xb83206),np.where(k&b,hexc(0xff6a1a)*(C.max(1,keepdims=True)),C)); o[0]=C; return tuple(o)
        part.paint=f
    import hero as _h; bb=_h.build
    def bld(parts,*a,**k):
        for q in parts:
            if q.name in('Jersey','Shorts','Shoe_R','Sole_R') or q.name=='Arm_R': recolor(q,0)
        return bb(parts,*a,**k)
    _h.build=bld; h.build(); _h.build=bb
@char
def banana():
    fk=lambda P:ss(.60,.72,noise(P*A(1,1,.45),24,4))*ss(.45,.7,.5+fbm(P,3,2,9)); rid=lambda P:np.arctan2(P[:,0],-P[:,1]+.02)
    def p(P,N): n=fbm(P*A(1,1,.4),4,4,2); C=np.tile(hexc(0xffdf2e),(len(P),1)); C=mix(C,hexc(0xf0a80a),np.clip(.35*ss(0,1,N[:,1])+.65*n+.15,0,1)*.75); C=mix(C,hexc(0xfff69a),ss(.15,.5,noise(P*A(1,1,.3),9,6))*.35); C=mix(C,hexc(0x7a4a10),fk(P)*.75); tip=ss(2.93,3.02,P[:,2]); return mix(C,mix(np.tile(hexc(0x6a4a1a),(len(P),1)),hexc(0x3a2408),ss(3.03,3.07,P[:,2])),tip),.42-.1*n
    det=lambda P,N:.004*noise(P*A(1,1,.12),42)+.0008*noise(P,120)
    H0=U(.06,chain([(0,-.02,2.02),(0,-.0,2.24),(.03,.03,2.50),(.08,.08,2.74),(.13,.10,2.90)],[.335,.375,.335,.225,.115],.06),chain([(.13,.10,2.90),(.16,.10,3.00),(.20,.08,3.09)],[.085,.058,.062],.03)); rf=lambda P:.012*np.cos(rid(P)*5)*ss(2.0,2.3,P[:,2]); H1=lambda P:H0(P)-rf(P)
    h=Hero('banana','Ban_',pal(0x2560e8,0x12309a,0xffffff,0xffffff,0x081a4a,acc=0xff3a4a,shoe=0xffffff,lace=0x2560e8),'1',p,det,w=1.0,muscle=.65,nr=.17); h.hands=0xffffff; h.band=0xff3a4a; h.fitk=(1.14,-.165,1.93)
    h.face(H1,eyes=(.150,2.315,.145),iris=0x3a9a4a,ring=0x0e4a20,lid=(.62,.74,.04),lidc=0xffb81a,cheeks=(0xff9a3a,2.12,.24),mouth=dict(x=.02,z=2.085,w=.17,h=.12,curve=1.5,tilt=.10,th=.040),brow=dict(c=0x6a3f10,dz=.205,t=.028,**{'in':.01},len=.10))
    hb=lambda P:np.maximum(np.abs(H1(P))-.022,np.abs(P[:,2]-2.60-.10*P[:,1])-.045)*.85; h.fit('Headband',U(.02,hb,both(chain([(-.24,.26,2.62),(-.36,.36,2.56),(-.40,.44,2.40)],[.05,.05,.055],.02),lambda P:np.abs(P[:,1]-.33-.5*(P[:,0]+.30)*-1)-.03,.02)),(0,.05,2.55),(.5,.5,.25),h=.018,tris=1300,paint=lambda P,N:(mix(np.tile(hexc(0xff3a4a),(len(P),1)),A(1,1,1),ss(.004,.0,np.abs(P[:,2]-2.60-.10*P[:,1])-.010)*(P[:,1]<.25)),np.full(len(P),.85,F)),det=lambda P,N:.002*np.abs(np.sin(P[:,2]*260)),mat='cloth',weight=.8)
    pe=lambda a,L:(lambda c,s:chain([(c*.20,s*.17+.02,1.80),(c*.42,s*.36+.02,1.86),(c*.60,s*.54+.02,1.72),(c*.66*L,s*.62*L+.02,1.50),(c*.63*L,s*.60*L+.02,1.40)],[.085,.09,.075,.045,.012],.03))(math.cos(a),math.sin(a)); PL=U(.02,*[pe(a,1.) for a in(.15,math.pi-.15,math.pi/2+.55,math.pi/2-.55)]); h.badd('Peel',PL,(-.80,-.20,1.32),(.80,.80,2.0),.0135,2000,lambda P,N:(lambda C,r:(mix(C,hexc(0xfff6cf),ss(.1,.5,-N[:,2])),r))(*p(P,N)),det,'skin',.8); h.build(headbox=((-.55,-.6,1.70),(.55,.6,3.2)))
@char
def dino():
    import subprocess; subprocess.run([sys_.executable,'rex.py','2048'],check=True)
if __name__=='__main__':
    for n in sys_.argv[2:]:
        print('==',n); C_[n]()
