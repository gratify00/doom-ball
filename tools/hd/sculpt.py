# HD sculpt kit: signed-distance sculpting -> mesh -> UV atlas -> painted colour / object-space normal / roughness -> GLB
# Z up, front = -Y, floor z=0.
import numpy as np, json, struct, io, math
from skimage.measure import marching_cubes
from scipy.ndimage import map_coordinates, gaussian_filter, distance_transform_edt
from scipy.spatial import cKDTree
import fast_simplification, xatlas
from PIL import Image, ImageDraw, ImageFont
F=np.float32
def A(*v): return np.array(v,F)
# ---------- shapes ----------
def rotm(rx=0,ry=0,rz=0):
    cx,sx,cy,sy,cz,sz=math.cos(rx),math.sin(rx),math.cos(ry),math.sin(ry),math.cos(rz),math.sin(rz)
    return (np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])).astype(F)
def ell(c,r,rot=None):
    c,r=A(*c),A(*r); R=rotm(*rot) if rot else None
    def f(P):
        q=P-c
        if R is not None: q=q@R
        a=np.sqrt(np.einsum('ij,ij->i',q/r,q/r)); b=np.sqrt(np.einsum('ij,ij->i',q/(r*r),q/(r*r)))
        return a*(a-1)/np.maximum(b,1e-6)
    return f
def sph(c,r):
    c=A(*c); return lambda P: np.sqrt(((P-c)**2).sum(1))-r
def cap(a,b,ra,rb=None):
    a,b=A(*a),A(*b); rb=ra if rb is None else rb; ab=b-a; L=float(ab@ab)
    def f(P):
        t=np.clip((P-a)@ab/L,0,1); d=P-a-t[:,None]*ab
        return np.sqrt((d*d).sum(1))-(ra+(rb-ra)*t)
    return f
def chain(pts,rs,k=.03): return U(k,*[cap(pts[i],pts[i+1],rs[i],rs[i+1]) for i in range(len(pts)-1)])
def smin(a,b,k):
    if k<=0: return np.minimum(a,b)
    h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
def smax(a,b,k): return -smin(-a,-b,k)
def U(k,*fs):
    def f(P):
        d=fs[0](P)
        for g in fs[1:]: d=smin(d,g(P),k)
        return d
    return f
def cut(f,g,k=.01): return lambda P: smax(f(P),-g(P),k)
def both(f,g,k=.01): return lambda P: smax(f(P),g(P),k)
def mir(f):               # same shape on both sides
    def g(P):
        Q=P.copy(); Q[:,0]=np.abs(Q[:,0]); return f(Q)
    return g
def flipx(f): return lambda P: f(P*A(-1,1,1))
# ---------- noise ----------
_r=np.random.default_rng(7); _N=_r.random((64,64,64)).astype(F)
def noise(P,s,seed=0):
    q=(P*s+seed*7.31)%64
    return map_coordinates(_N,q.T,order=1,mode='grid-wrap')*2-1
def fbm(P,s,o=4,seed=0):
    v=0;a=.5
    for i in range(o): v=v+a*noise(P,s*2**i,seed+i); a*=.5
    return v
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def hexc(h): return A((h>>16&255)/255,(h>>8&255)/255,(h&255)/255)
def mix(a,b,t): return a*(1-t[:,None])+b*t[:,None]
def const(col,rough=.6): return lambda P,N: (np.tile(hexc(col) if isinstance(col,int) else col,(len(P),1)),np.full(len(P),rough,F))
def grid(f,lo,hi,h,chunk=400000):
    ax=[np.arange(lo[i],hi[i]+h,h,dtype=F) for i in range(3)]
    G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3)
    v=np.concatenate([f(G[i:i+chunk]) for i in range(0,len(G),chunk)])
    return v.reshape([len(a) for a in ax]).astype(F)
class Field:
    """a sampled distance field that can be looked up anywhere"""
    def __init__(s,f,lo,hi,h): s.lo=A(*lo);s.h=h;s.v=grid(f,lo,hi,h);s.g=None
    def __call__(s,P): return map_coordinates(s.v,((P-s.lo)/s.h).T,order=1,mode='nearest')
    def normal(s,P):
        if s.g is None: s.g=[gaussian_filter(x,.8) for x in np.gradient(s.v,s.h)]
        n=np.stack([map_coordinates(g,((P-s.lo)/s.h).T,order=1,mode='nearest') for g in s.g],1)
        return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-6)
class Part:
    def __init__(s,name,f,lo,hi,h=.012,tris=2000,paint=None,detail=None,mat='misc',weight=1.,cull=None):
        s.__dict__.update(name=name,f=f,lo=lo,hi=hi,h=h,tris=tris,paint=paint,detail=detail,mat=mat,weight=weight,cull=cull)
    def mesh(s):
        s.F=Field(s.f,s.lo,s.hi,s.h)
        v,t,_,_=marching_cubes(s.F.v,0,spacing=(s.h,)*3); v=(v+np.array(s.lo)).astype(F); t=t[:,::-1].copy()
        # outward check
        n=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); c=v[t].mean(1)
        if (n*s.F.normal(c)).sum()<0: t=t[:,::-1].copy()
        s.hv=v
        if s.cull is not None:
            t=t[~s.cull(c)]; used=np.unique(t); m=np.full(len(v),-1); m[used]=np.arange(len(used)); v=v[used]; t=m[t]
        if len(t)>s.tris: v,t=fast_simplification.simplify(v.astype(F),t.astype(np.uint32),target_count=s.tris,agg=4)
        s.v,s.t=v.astype(F),t.astype(np.uint32); return s
def scales(points,groove=.25,dome=.5):
    """bumps around scattered points: a groove between neighbours and a dome in the middle. Returns height 0..1"""
    T=cKDTree(points)
    def f(P):
        d,_=T.query(P,k=2,workers=-1); e=(d[:,1]-d[:,0])/np.maximum(d[:,1]+d[:,0],1e-6)
        return (ss(0,groove,e)*(1-dome)+dome*np.clip(1-(d[:,0]/np.maximum(d[:,1],1e-6))**2,0,1)).astype(F)
    f.tree=T; return f
def poisson(v,size,seed=1):
    """scatter points over surface vertices, spaced by size(P)"""
    r=np.random.default_rng(seed); o=r.permutation(len(v)); v=v[o]; sz=size(v); T=cKDTree(v); alive=np.ones(len(v),bool); out=[]
    for i in range(len(v)):
        if alive[i]: out.append(i); alive[T.query_ball_point(v[i],sz[i])]=False
    return v[out]
_font={}
def textmask(txt,px=512,font=None):
    f=ImageFont.truetype(font or FONT,px); b=f.getbbox(txt); im=Image.new('L',(b[2]-b[0]+40,b[3]-b[1]+40),0)
    ImageDraw.Draw(im).text((20-b[0],20-b[1]),txt,font=f,fill=255); return np.asarray(im,F)/255
import glob
FONT=next((p for k in ('LiberationSans-Bold.','DejaVuSans-Bold.','Bold') for p in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if k in p),None)
def decal(P,mask,cx,cz,h,flip=False):
    """sample a text mask projected along Y. returns signed-ish 0..1"""
    H,W=mask.shape; w=h*W/H; u=(P[:,0]-cx)/w*(-1 if flip else 1)+.5; v=.5-(P[:,2]-cz)/h
    ok=(u>0)&(u<1)&(v>0)&(v<1); r=np.zeros(len(P),F)
    r[ok]=map_coordinates(mask,[v[ok]*(H-1),u[ok]*(W-1)],order=1); return r
# ---------- bake ----------
def raster(uv,t,S):
    pid=np.full((S,S),-1,np.int32); bc=np.zeros((S,S,3),F); p=uv*S-.5
    for i,(a,b,c) in enumerate(t):
        A_,B,C=p[a],p[b],p[c]; x0=max(int(min(A_[0],B[0],C[0])),0);x1=min(int(max(A_[0],B[0],C[0]))+2,S);y0=max(int(min(A_[1],B[1],C[1])),0);y1=min(int(max(A_[1],B[1],C[1]))+2,S)
        d=(B[1]-C[1])*(A_[0]-C[0])+(C[0]-B[0])*(A_[1]-C[1])
        if abs(d)<1e-9 or x1<=x0 or y1<=y0: continue
        X=np.arange(x0,x1);Y=np.arange(y0,y1)[:,None]
        w0=((B[1]-C[1])*(X-C[0])+(C[0]-B[0])*(Y-C[1]))/d; w1=((C[1]-A_[1])*(X-C[0])+(A_[0]-C[0])*(Y-C[1]))/d; w2=1-w0-w1
        m=(w0>=-.02)&(w1>=-.02)&(w2>=-.02)
        if m.any():
            pid[y0:y1,x0:x1][m]=i; bc[y0:y1,x0:x1][m]=np.stack([w0,w1,w2],-1)[m]
    return pid,bc
def build(parts,out,pfx,S=2048,mats=None,ao=1.0,debug=None):
    ok=[]
    for p in parts:
        try: p.mesh(); ok.append(p)
        except ValueError: print('!! EMPTY',p.name)
        else:
            b=p.F.v; e=min(b[0].min(),b[-1].min(),b[:,0].min(),b[:,-1].min(),b[:,:,0].min(),b[:,:,-1].min())
            if e<0: print('!! CLIPPED',p.name)
    parts=ok
    lo=np.min([p.lo for p in parts],0)-.1; hi=np.max([p.hi for p in parts],0)+.1; h=.022
    sc=None
    ax=[np.arange(lo[i],hi[i]+h,h,dtype=F) for i in range(3)]; scene=np.full([len(a) for a in ax],9,F)
    WORN=('Beanie','Crown','Gems','Hat','Headband')      # these can be taken off, so they must not leave a shadow behind
    for p in parts:       # merge the part fields into one scene field for soft contact shadows
        if p.name in WORN: continue
        i0=[np.searchsorted(ax[i],p.lo[i]) for i in range(3)]; i1=[np.searchsorted(ax[i],p.hi[i]) for i in range(3)]
        g=np.stack(np.meshgrid(*[ax[i][i0[i]:i1[i]] for i in range(3)],indexing='ij'),-1).reshape(-1,3)
        s=tuple(slice(i0[i],i1[i]) for i in range(3)); scene[s]=np.minimum(scene[s],p.F(g).reshape(scene[s].shape))
    # outside part boxes the field is unknown: relax with a distance transform
    scene=np.minimum(scene,distance_transform_edt(scene>.0)*h); 
    look=lambda P: map_coordinates(scene,((P-lo)/h).T,order=1,mode='nearest')
    at=xatlas.Atlas()
    for p in parts: at.add_mesh(p.v*p.weight,p.t,p.F.normal(p.v))
    co=xatlas.ChartOptions(); co.max_iterations=2; po=xatlas.PackOptions(); po.resolution=S; po.padding=4; po.bilinear=True
    at.generate(co,po); print('atlas',at.width,at.height,at.chart_count,'util',at.utilization)
    met=np.zeros((S,S),F);col=np.zeros((S,S,3),F);nor=np.zeros((S,S,3),F);nor[...,2]=1;rgh=np.full((S,S),.6,F);aoI=np.ones((S,S),F);mask=np.zeros((S,S),bool)
    for i,p in enumerate(parts):
        vm,t,uv=at[i]; uv=uv*[at.width/max(at.width,at.height),at.height/max(at.width,at.height)]
        p.ov=p.v[vm];p.ot=t.astype(np.uint32);p.ouv=uv.astype(F);p.on=p.F.normal(p.ov)
        pid,bc=raster(uv,t,S); m=pid>=0
        P=(p.ov[p.ot[pid[m]]]*bc[m][...,None]).sum(1).astype(F)
        for _ in range(2): P-=(np.clip(p.F(P),-.03,.03)[:,None]*p.F.normal(P))*.9      # slide onto the true sculpted surface
        N=p.F.normal(P); H=None
        if p.detail:
            e=.0018; ref=np.where(np.abs(N[:,2:3])<.9,A(0,0,1),A(1,0,0)); T1=np.cross(ref,N);T1/=np.linalg.norm(T1,axis=1,keepdims=True);T2=np.cross(N,T1)
            H=p.detail(P,N); g1=(p.detail(P+T1*e,N)-p.detail(P-T1*e,N))/(2*e); g2=(p.detail(P+T2*e,N)-p.detail(P-T2*e,N))/(2*e)
            s=np.sqrt(g1*g1+g2*g2); k=np.minimum(1,1.6/np.maximum(s,1e-6)); D=N-(g1*k)[:,None]*T1-(g2*k)[:,None]*T2
            D/=np.linalg.norm(D,axis=1,keepdims=True)
        else: D=N
        occ=0
        for d,w in ((.03,.30),(.07,.30),(.14,.25),(.26,.2)): occ=occ+w*np.clip((d-look(P+N*d))/d,0,1)
        o=np.clip(1-occ*1.05,0.12,1)
        pr_=p.paint(P,N); c,r=pr_[:2]; c=np.clip(c,0,1)
        if len(pr_)>2: met[m]=pr_[2]
        tint=o[:,None]**(ao*np.array([.62,.85,.95]))       # shadows lean warm, like light inside skin
        col[m]=c*tint; nor[m]=D; rgh[m]=r; aoI[m]=o; mask|=m
    idx=distance_transform_edt(~mask,return_distances=False,return_indices=True); col,nor,rgh,aoI,met=[x[idx[0],idx[1]] for x in (col,nor,rgh,aoI,met)]
    img=lambda a: Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8))
    N3=np.stack([nor[...,0],nor[...,2],-nor[...,1]],-1)              # game space (y up)
    def jpg(im,q,s=None):
        if s: im=im.resize((s,s),Image.LANCZOS)
        b=io.BytesIO(); im.save(b,'WEBP',quality=q,method=5); return b.getvalue()
    ims=[jpg(img(np.clip(col,0,1)**.80*1.06),84),jpg(img(N3*.5+.5),86),jpg(img(np.stack([aoI,rgh,met],-1)),70,S//2)]
    if debug: img(col).save(debug+'_col.png'); img(nor*.5+.5).save(debug+'_nor.png'); img(np.stack([aoI,rgh,met],-1)).save(debug+'_orm.png')
    write(parts,out,pfx,ims,mats or {})
    L=S//2; write(parts,out.replace('.glb','_lite.glb'),pfx,[jpg(img(np.clip(col,0,1)**.80*1.06),80,L),jpg(img(N3*.5+.5),80,L),jpg(img(np.stack([aoI,rgh,met],-1)),66,L//2)],mats or {}); return parts
def write(parts,out,pfx,ims,mats):
    B=bytearray();bv=[];acc=[]
    def view(d,tgt=None,stride=None):
        while len(B)%4:B.append(0)
        v={'buffer':0,'byteOffset':len(B),'byteLength':len(d)}
        if tgt:v['target']=tgt
        if stride:v['byteStride']=stride
        B.extend(d);bv.append(v);return len(bv)-1
    def ac(d,ct,n,ty,tgt,stride=None,**k): acc.append({'bufferView':view(d,tgt,stride),'componentType':ct,'count':n,'type':ty,**k});return len(acc)-1
    images=[{'mimeType':'image/webp','bufferView':view(i)} for i in ims]
    names=list(dict.fromkeys(p.mat for p in parts)); M=[]
    for n in names:
        x=mats.get(n,{}); M.append({'name':pfx+n,'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':1,'roughnessFactor':1,'metallicRoughnessTexture':{'index':2}},'normalTexture':{'index':1},'occlusionTexture':{'index':2},**({'emissiveFactor':x['emit']} if 'emit' in x else {}),'extras':{'hd':1}})
        if x.get('metal'): M[-1]['pbrMetallicRoughness'].pop('metallicRoughnessTexture'); M[-1]['pbrMetallicRoughness']['roughnessFactor']=x.get('rough',.35)
    meshes=[];nodes=[]
    for p in parts:
        v=np.stack([p.ov[:,0],p.ov[:,2],-p.ov[:,1]],1).astype('<f4');n=np.stack([p.on[:,0],p.on[:,2],-p.on[:,1]],1)
        nq=np.zeros((len(n),4),np.int8);nq[:,:3]=np.round(n*127); uq=np.round(np.clip(p.ouv,0,1)*65535).astype('<u2'); big=len(v)>65535
        a={'POSITION':ac(v.tobytes(),5126,len(v),'VEC3',34962,min=v.min(0).tolist(),max=v.max(0).tolist()),'NORMAL':ac(nq.tobytes(),5120,len(v),'VEC3',34962,4,normalized=True),'TEXCOORD_0':ac(uq.tobytes(),5123,len(v),'VEC2',34962,normalized=True)}
        ix=ac(p.ot.astype('<u4' if big else '<u2').tobytes(),5125 if big else 5123,p.ot.size,'SCALAR',34963)
        meshes.append({'name':pfx+p.name,'primitives':[{'attributes':a,'indices':ix,'material':names.index(p.mat)}]});nodes.append({'mesh':len(meshes)-1,'name':pfx+p.name})
    js={'asset':{'version':'2.0','generator':'doomball hd'},'extensionsUsed':['KHR_mesh_quantization','EXT_texture_webp'],'extensionsRequired':['KHR_mesh_quantization','EXT_texture_webp'],'scene':0,'scenes':[{'nodes':list(range(len(nodes)))}],'nodes':nodes,'meshes':meshes,'materials':M,'textures':[{'sampler':0,'extensions':{'EXT_texture_webp':{'source':i}}} for i in range(3)],'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}],'images':images,'accessors':acc,'bufferViews':bv}
    while len(B)%4:B.append(0)
    js['buffers']=[{'byteLength':len(B)}]; j=json.dumps(js,separators=(',',':')).encode(); j+=b' '*(-len(j)%4)
    open(out,'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(B))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(B),0x004E4942)+bytes(B))
    print(out,28+len(j)+len(B),'bytes',sum(len(p.ot) for p in parts),'tris')
