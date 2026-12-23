# four kinds of alien fans, sculpted small. rough>.9 marks skin, which the game tints with each fan's own color
from sculpt import *
import sys
SK=A(.93,.93,.93)
def skin(P,N,spots=0.):
    C=np.tile(SK,(len(P),1))*(1-.10*np.clip(fbm(P,3,3,2),0,1))[:,None]; C=mix(C,A(1,1,1),.5*ss(.0,.8,-N[:,1])); 
    if spots: C=mix(C,A(.62,.62,.66),spots*ss(.42,.55,noise(P,4.2,3)))
    return C
def fan(ix,x0,body,eyes,shirt,shirtz,col,mouth,extra=None,exc=None,arm=(.42,1.0,.095),spots=0.):
    O=A(x0,0,0); parts=[]; T=lambda f:(lambda P:f(P-O))
    mz,mw,mh,my=mouth; cav=ell((0,my,mz),(mw,.34,mh),(.12,0,0)); smile=lambda P:smax(cav(P),(P[:,2]-(mz+mh*.35+1.1*P[:,0]**2)),.02)
    bf=lambda P:smax(U(.05,body,lambda Q:np.abs(smile(Q))*0+9)(P),-smax(smile(P),-(body(P)+.13),.01),.015)
    sh=lambda P:smax(shirt(P),np.abs(P[:,2]-(shirtz[0]+shirtz[1])/2)-(shirtz[1]-shirtz[0])/2,.02)
    full=lambda P:np.minimum(bf(P),sh(P))
    c1,c2,num=col; M=np.clip(gaussian_filter(np.pad(textmask(num,200),8),3)*2.4-.7,0,1)
    def paint(P,N):
        P=P-O; C=skin(P,N,spots); r=np.full(len(P),.95,F); inn=(body(P)<-.02)&(smile(P)<.02); C=mix(C,A(.24,.03,.08),inn*1.); r[inn]=.4; tg=inn&(P[:,2]<mz-mh*.30); C[tg]=A(.95,.35,.42)
        te=inn&(P[:,2]>mz+mh*.05+1.1*P[:,0]**2)&(body(P)>-.10); C[te]=A(1,1,.95)
        s=sh(P)<bf(P); C[s]=hexc(c1); e=np.minimum(np.abs(P[:,2]-shirtz[0]),np.abs(P[:,2]-shirtz[1])); C[s&(e<.05)]=hexc(c2); d=decal(P,M,0,(shirtz[0]+shirtz[1])/2,.24)*(P[:,1]<0); C=mix(C,hexc(c2),s*ss(.4,.6,d)); r[s]=.6; return C,r
    parts.append(Part(f's{ix}_Body',T(full),(x0-.62,-.62,-.02),(x0+.62,.62,1.62),.026,430,paint,lambda P,N:.004*noise(P,20),'c',1.))
    for t,sx in((1,-1),(2,1)):
        a0=(sx*arm[0],0,arm[1]); f=U(.05,cap(a0,(sx*(arm[0]+.16),-.03,arm[1]-.27),arm[2],arm[2]*.8),cap((sx*(arm[0]+.16),-.03,arm[1]-.27),(sx*(arm[0]+.20),-.10,arm[1]-.50),arm[2]*.8,arm[2]*.72)); hd=(sx*(arm[0]+.205),-.115,arm[1]-.60)
        f=U(.03,f,sph(hd,.105),*[cap(hd,(hd[0]+q*.09,hd[1]-.03,hd[2]-.15),.045,.04) for q in(-1,0,1)],cap(hd,(hd[0]-sx*.12,hd[1]-.07,hd[2]-.02),.045,.04))
        def ap(P,N,f=f,sx=sx):
            C=skin(P-O,N); r=np.full(len(P),.95,F); s=(P[:,2]>arm[1]-.13); C[s]=hexc(c1); r[s]=.6; return C,r
        parts.append(Part(f's{ix}_Arm{t}',T(f),(x0+sx*.55-.42,-.36,arm[1]-.86),(x0+sx*.55+.42,.2,arm[1]+.18),.024,150,ap,None,'c',.9))
    if eyes:
        E=U(0,*[sph(e[:3],e[3]) for e in eyes])
        def ep(P,N):
            Q=P-O; C=np.tile(A(1,1,1),(len(P),1)); 
            for x,y,z,r in eyes:
                n=(Q-A(x,y,z))/r; own=np.abs(np.linalg.norm(Q-A(x,y,z),axis=1)-r)<.03; ax=n@(A(.0,-1,-.05)/1.001); C[own&(ax>.72)]=A(.12,.10,.22); C[own&(ax>.86)]=A(.01,.01,.02); C[own&(np.linalg.norm(n-A(.28,-.88,.38),axis=1)<.20)]=A(1,1,1)
            return C,np.full(len(P),.1,F)
        lo=np.min([A(*e[:3])-e[3] for e in eyes],0)-.05;hi=np.max([A(*e[:3])+e[3] for e in eyes],0)+.05
        parts.append(Part(f's{ix}_Eyes',T(E),lo+O,hi+O,.022,70*len(eyes)+20,ep,None,'c',1.3))
    if extra: parts.append(Part(f's{ix}_Extra',T(extra[0]),A(*extra[1])+O,A(*extra[2])+O,.022,extra[3],(lambda g:lambda P,N:g(P-O,N))(exc),None,'c',.8))
    return parts
P=[]
# 0: pear-shaped fan with two antennae and a foam finger
b=U(.16,ell((0,0,.42),(.40,.35,.42)),ell((0,-.0,1.04),(.40,.36,.38))); b=U(.03,b,mir(cap((.12,0,1.36),(.24,-.03,1.52),.03,.022)),mir(sph((.25,-.03,1.54),.062)))
P+=fan(0,0,b,[(-.155,-.275,1.14,.125),(.155,-.275,1.14,.125)],lambda Q:U(.16,ell((0,0,.42),(.40,.35,.42)),ell((0,0,1.04),(.40,.36,.38)))(Q)-.03,(.18,.78),(0xff2f7a,0xffffff,'1'),(.905,.19,.12,-.33))
# 1: tall one-eyed fan with horns and a scarf
b=U(.12,ell((0,0,.45),(.33,.29,.47)),ell((0,-.01,1.12),(.34,.31,.36))); b=U(.03,b,mir(cap((.2,0,1.36),(.34,.02,1.53),.075,.015)))
sc=U(.03,lambda Q:np.sqrt((np.sqrt((Q[:,0]/1.05)**2+Q[:,1]**2)-.30)**2+(Q[:,2]-.80)**2)-.085,both(cap((.13,-.33,.76),(.18,-.37,.36),.085,.085),lambda Q:np.abs(Q[:,1]+.34)-.045,.02))
P+=fan(1,1.7,b,[(0,-.225,1.19,.205)],lambda Q:U(.12,ell((0,0,.45),(.33,.29,.47)),ell((0,-.01,1.12),(.34,.31,.36)))(Q)-.026,(.14,.72),(0x18b8ff,0x0a1030,'7'),(.915,.15,.075,-.29),(sc,(-.45,-.48,.22),(.45,.45,.95),190),lambda Q,N:(mix(np.tile(hexc(0xffd23d),(len(Q),1)),hexc(0xff2f7a),(np.sin(np.where(np.abs(Q[:,2]-.80)<.1,np.arctan2(Q[:,0],-Q[:,1])*9,Q[:,2]*30))>0)*1.),np.full(len(Q),.7,F)),arm=(.35,.93,.082))
# 2: wide frog-like fan with eyes on stalks and a cap
b0=U(.14,ell((0,0,.40),(.44,.36,.40)),ell((0,-.02,.88),(.47,.38,.32))); b=U(.05,b0,mir(cap((.2,-.06,1.1),(.23,-.10,1.27),.085,.10)),mir(sph((.235,-.10,1.31),.145)))
capf=U(.02,both(ell((0,.05,1.14),(.20,.24,.19)),lambda Q:1.14-Q[:,2],.02),both(ell((0,-.18,1.155),(.17,.24,.05)),lambda Q:np.abs(Q[:,2]-1.155)-.022,.01))
P+=fan(2,3.4,b,[(-.235,-.175,1.325,.118),(.235,-.175,1.325,.118)],lambda Q:b0(Q)-.055,(.14,.60),(0xffb01f,0x3a1470,'99'),(.84,.27,.11,-.35),(capf,(-.26,-.46,1.08),(.26,.34,1.38),170),lambda Q,N:(np.where((Q[:,1:2]<-.10),hexc(0xffffff),hexc(0xff2f7a)),np.full(len(Q),.6,F)),arm=(.46,.80,.10),spots=1.)
# 3: squid-headed fan with three eyes and headphones
b0=U(.12,ell((0,0,.42),(.34,.30,.43)),ell((0,.0,1.12),(.38,.36,.42))); tn=[chain([(math.cos(a)*.30,math.sin(a)*.28,.92),(math.cos(a)*.40,math.sin(a)*.38,.78),(math.cos(a)*.47,math.sin(a)*.44,.70)],[.075,.055,.03]) for a in np.linspace(.15,math.pi-.15,6)]; b=U(.05,b0,*tn)
hp=U(.02,lambda Q:np.maximum(np.sqrt((np.sqrt(Q[:,0]**2+(Q[:,2]-1.12)**2)-.43)**2+(Q[:,1])**2)-.03,1.1-Q[:,2]),mir(ell((.40,-.02,1.1),(.06,.12,.13))))
P+=fan(3,5.1,b,[(-.20,-.27,1.12,.10),(.20,-.27,1.12,.10),(0,-.275,1.27,.10)],lambda Q:U(.12,ell((0,0,.42),(.34,.30,.43)),ell((0,.0,1.12),(.38,.36,.42)))(Q)-.028,(.14,.70),(0x7a3dff,0x7cffea,'3'),(.94,.14,.085,-.32),(hp,(-.5,-.2,.95),(.5,.2,1.62),190),lambda Q,N:(np.where((np.abs(Q[:,:1])>.36)&(Q[:,2:3]<1.26),hexc(0x18e0ff),hexc(0x14121f)),np.full(len(Q),.35,F)),arm=(.36,.88,.085))
build(P,'crowd.glb','',1024,debug='crowd')
