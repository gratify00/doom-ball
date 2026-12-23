import sys,json,struct,io,time; sys.path.insert(0,'..')
from arena import *
import bpy,xatlas
from PIL import Image
from scipy.ndimage import distance_transform_edt,gaussian_filter
SA,SB,SPP=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
B=lambda v:np.stack([v[:,0],-v[:,2],v[:,1]],1)           # game -> Blender axes
def mat(n,c,emit=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();o=nt.nodes.new('ShaderNodeOutputMaterial')
    if emit: e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*c,1);e.inputs[1].default_value=emit
    else: e=nt.nodes.new('ShaderNodeBsdfDiffuse');e.inputs[0].default_value=(*c,1)
    nt.links.new(e.outputs[0],o.inputs[0]);return m
def obj(name,v,t,mats,mi,uv=None):
    me=bpy.data.meshes.new(name);me.from_pydata(B(v).tolist(),[],t.tolist());o=bpy.data.objects.new(name,me);sc.collection.objects.link(o)
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('material_index',mi)
    if uv is not None: l=me.uv_layers.new();l.data.foreach_set('uv',uv[t.ravel()].astype(np.float32).ravel())
    me.update();return o
names=list(MATS); ML=[mat(n,MATS[n][:3]) for n in names]
def unwrap(m,S,res):
    v,t,mt,sm=m.done(); 
    k,inv=np.unique(np.round(v,3),axis=0,return_inverse=True)
    # split vertices wherever the surface has a hard edge: group by position + face direction
    n=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); ok=np.isfinite(n).all(1)&(np.linalg.norm(n,axis=1)>.5); t,mt,sm,n=t[ok],mt[ok],sm[ok],n[ok]
    ar=.5*np.linalg.norm(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),axis=1).sum(); tpu=math.sqrt(.72*res*res/ar)
    for _ in range(14):
        at=xatlas.Atlas(); at.add_mesh(v.astype(np.float32),t.astype(np.uint32)); co=xatlas.ChartOptions();co.max_iterations=1;po=xatlas.PackOptions();po.texels_per_unit=tpu;po.padding=3;po.bilinear=True
        at.generate(co,po)
        if max(at.width,at.height)<=res: break
        tpu*=max(.8,min(.97,res/max(at.width,at.height)))
    print('texels per unit',tpu)
    vm,tt,uv=at[0]; print('atlas',at.width,at.height,at.utilization,at.chart_count); uv=uv*[at.width/res,at.height/res]
    vv=v[vm]; # smooth normals inside smooth pieces only (tubes share vertices), flat elsewhere
    N=np.zeros_like(vv)
    key=vm; acc=np.zeros_like(v); np.add.at(acc,t.ravel(),np.repeat(n*(1),3,0)); acc/=np.maximum(np.linalg.norm(acc,axis=1,keepdims=True),1e-9); N=acc[vm]
    vm_m=np.zeros(len(vv),int); vm_m[tt.ravel()]=np.repeat(mt,3)
    return dict(v=vv,t=tt.astype(np.uint32),uv=uv,n=N,mt=mt,vm=vm_m)
def mi(a): 
    ix={n:i for i,n in enumerate(names)}; return np.array([ix[x] for x in a],np.int32)
for m in(S,Rf,H): m.m=[m_ for m_ in m.m]
def conv(m): m.m=np.array([names.index(x) for x in m.m])
for m in(S,Rf,H): conv(m)
US=unwrap(S,'S',SA)
# hoop and roof share the second picture
hv,ht,hm,hs=H.done();rv,rt,rm,rs=Rf.done(); C=Mesh(); C.v=[hv,rv];C.t=[ht,rt+len(hv)];C.m=np.concatenate([hm,rm]);C.sm=np.concatenate([hs,rs])
UC=unwrap(C,'C',SB)
oS=obj('S',US['v'],US['t'],ML,US['mt'].astype(np.int32),US['uv'])
tm=UC['v'][UC['t']].mean(1); isH=UC['mt']*0; lim=len(ht)
hoopT=np.zeros(len(UC['t']),bool); 
# hoop triangles: roof lives far above y=300
hoopT=UC['v'][UC['t']][:,:,1].max(1)<290
Hv=UC['v'].copy(); hvtx=np.zeros(len(Hv),bool); hvtx[UC['t'][hoopT].ravel()]=True; Hv[hvtx]+=[76,0,270]
oC=obj('C',Hv,UC['t'],ML,UC['mt'].astype(np.int32),UC['uv'])
o2=obj('H2',hv*[-1,1,1]+[884,0,270],ht[:,::-1],ML,hm.astype(np.int32))
gv,gt,gm,_=G.done(); gn=list(GL); gb=gv.copy(); hm_=np.array([x=='pinkH' for x in gm]); gb[np.unique(gt[hm_])]+=[76,0,270]; obj('G',gb,gt,[mat('g'+n,GL[n],POWER[n]) for n in gn],np.array([gn.index(x) for x in gm],np.int32))
# light sources that the game draws itself: the glowing court, LED boards, screens
def em(q,c,p): obj('e',np.array(q,float),np.array([[0,1,2],[0,2,3]]),[mat('e',c,p)],np.zeros(2,np.int32))
for i in range(12):
    f=i/11; c=np.array([1.,.16,.62])*(1-f)+np.array([.12,.45,1.])*f; x=40+i*880/12; em([(x,.1,40),(x,.1,500),(x+880/12,.1,500),(x+880/12,.1,40)],c,.55)
for d,y0,y1,p in((-.05,2.5,17.8,2.4),(UD-.2,UY-17,UY+1,2.2)):
    L=Mesh(); sweep(L,[(d,y0),(d,y1)],0); v,t,_,_=L.done(); cs=[(.15,.8,1.),(1.,.2,.6),(1.,.75,.25),(.5,.25,1.)]; obj('led',v,t,[mat('l%d'%i,c,p) for i,c in enumerate(cs)],((v[t][:,:,0].mean(1)+v[t][:,:,2].mean(1))//120%4).astype(np.int32))
# stand-ins for the fans, so the seats get real shade
rg=np.random.default_rng(1); fb=Mesh()
for x,y,z,r_,lv in fans: tube(fb,[(x,y,z),(x,y+5,z),(x,y+15,z),(x,y+20,z)],[3.5,5.6,5.4,3],0,6)
v,t,_,_=fb.done(); obj('fans',v,t,[mat('fan',(.22,.2,.26))],np.zeros(len(t),np.int32))
for x,y,z in LX:
    l=bpy.data.lights.new('l','SPOT');l.energy=5.2e5;l.color=(1,.95,.9);l.spot_size=1.5;l.spot_blend=.8;l.shadow_soft_size=8;o=bpy.data.objects.new('l',l);o.location=(x,-z,404);sc.collection.objects.link(o)
    tx,tz=480+(x-480)*.75,270+(z-270)*.4; import mathutils; o.rotation_euler=mathutils.Vector((tx-x,-(tz-z),-404)).to_track_quat('-Z','Y').to_euler()
for x,y,z,p,c in((480,330,700,5.0e5,(.75,.7,1)),(60,300,690,3e5,(1,.5,.8)),(900,300,690,3e5,(.45,.75,1)),(480,360,-60,4.5e5,(.8,.7,1)),(-90,330,300,3.5e5,(1,.55,.85)),(1050,330,300,3.5e5,(.5,.75,1))):
    l=bpy.data.lights.new('l','AREA');l.energy=p;l.color=c;l.size=120;o=bpy.data.objects.new('l',l);o.location=(x,-z,y);sc.collection.objects.link(o)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND');b.inputs[0].default_value=(.10,.07,.26,1);b.inputs[1].default_value=.35
sc.render.engine='CYCLES';sc.cycles.samples=SPP;sc.cycles.max_bounces=3;sc.cycles.diffuse_bounces=3;sc.cycles.sample_clamp_indirect=4;sc.cycles.use_denoising=False
def bake(o,res,uvd):
    im=bpy.data.images.new('b',res,res,float_buffer=True,alpha=True)
    for m in o.data.materials:
        nt=m.node_tree
        for n in [n for n in nt.nodes if n.type=='TEX_IMAGE']: nt.nodes.remove(n)
        t=nt.nodes.new('ShaderNodeTexImage');t.image=im;nt.nodes.active=t
    for q in bpy.data.objects:q.select_set(False)
    o.select_set(True);bpy.context.view_layer.objects.active=o; t0=time.time()
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT','COLOR'},margin=0,use_clear=True)
    a=np.array(im.pixels[:],np.float32).reshape(res,res,4)[::-1]; print(o.name,'baked',time.time()-t0,'mean',a[a[...,3]>0][:,:3].mean(0),'p99',np.percentile(a[a[...,3]>0][:,:3],99)); return a
def finish(a,seed=.8):
    m=a[...,3]>.5; c=a[...,:3]
    # edge-aware blur in log space to clean the grain (only within the same patch of the atlas)
    from scipy.ndimage import label
    L=np.log(c+.004)
    for r_ in(1,2,1):
        num=0;den=0
        for dx in range(-2,3):
            for dy in range(-2,3):
                q=np.roll(L,(dy*r_,dx*r_),(0,1)); mq=np.roll(m,(dy*r_,dx*r_),(0,1)); d=((q-L)**2).sum(-1); w_=np.exp(-d/.35)*np.exp(-(dx*dx+dy*dy)/4.)*mq; num=num+q*w_[...,None];den=den+w_
        L=np.where(m[...,None],num/np.maximum(den,1e-6)[...,None],L)
    c=np.exp(L)-.004; idx=distance_transform_edt(~m,return_distances=False,return_indices=True); c=c[idx[0],idx[1]]
    e=np.clip(c/1.5,0,1)**.4; return Image.fromarray((e*255+.5).astype(np.uint8))
def webp(im,q=88): b_=io.BytesIO();im.save(b_,'WEBP',quality=q,method=6);return b_.getvalue()
# Blender's V axis points up; the game's glTF V points down
for U in(US,UC): U['uvg']=np.stack([U['uv'][:,0],1-U['uv'][:,1]],1)
ia=finish(bake(oS,SA,US)); ib=finish(bake(oC,SB,UC)); ia.save('lmA.png');ib.save('lmB.png')
# ---- write the GLB ----
Bf=bytearray();bv=[];acc=[]
def view(d,tg=None,st=None):
    while len(Bf)%4:Bf.append(0)
    q={'buffer':0,'byteOffset':len(Bf),'byteLength':len(d)}
    if tg:q['target']=tg
    if st:q['byteStride']=st
    Bf.extend(d);bv.append(q);return len(bv)-1
def ac(d,ct,n,ty,tg,st=None,**k): acc.append({'bufferView':view(d,tg,st),'componentType':ct,'count':n,'type':ty,**k});return len(acc)-1
images=[{'mimeType':'image/webp','bufferView':view(webp(i))} for i in(ia,ib)]
meshes=[];nodes=[]
def prim(name,v,n,uv,col,t,m):
    used=np.unique(t);mp=np.zeros(t.max()+1,int);mp[used]=np.arange(len(used));v,n,uv,col,t=v[used],n[used],uv[used],col[used],mp[t]
    v=v.astype('<f4');nq=np.zeros((len(v),4),np.int8);nq[:,:3]=np.round(n*127);uq=np.round(np.clip(uv,0,1)*65535).astype('<u2');big=len(v)>65535
    a={'POSITION':ac(v.tobytes(),5126,len(v),'VEC3',34962,min=v.min(0).tolist(),max=v.max(0).tolist()),'NORMAL':ac(nq.tobytes(),5120,len(v),'VEC3',34962,4,normalized=True),'TEXCOORD_0':ac(uq.tobytes(),5123,len(v),'VEC2',34962,normalized=True),'COLOR_0':ac(np.round(np.clip(col,0,1)*255).astype(np.uint8).tobytes(),5121,len(v),'VEC4',34962,normalized=True)}
    ix=ac(t.astype('<u4' if big else '<u2').tobytes(),5125 if big else 5123,t.size,'SCALAR',34963); meshes.append({'name':name,'primitives':[{'attributes':a,'indices':ix,'material':m}]});nodes.append({'mesh':len(meshes)-1,'name':name}); print(name,len(t),'tris')
# color channels: gloss, surface pattern (metal plates / fabric / none), unused
PAT=dict(metal=1,panel=.8,deck=.6,riser=.8,tread=.4,step=.4,trim=.2)
def cols_(U): g=np.array([MATS[n][3] for n in names]);p=np.array([PAT.get(n,0) for n in names]);z=np.zeros(len(U['vm']));return np.stack([g[U['vm']],p[U['vm']],z,z+1],1)
prim('Static',US['v'],US['n'],US['uvg'],cols_(US),US['t'],0)
# roof trusses (looking up) are separate so the overhead camera can hide them
prim('Hoop',UC['v'],UC['n'],UC['uvg'],cols_(UC),UC['t'][hoopT],1); prim('Roof',UC['v'],UC['n'],UC['uvg'],cols_(UC),UC['t'][~hoopT],1)
gmi=np.array([gn.index(x) for x in gm]); col=np.zeros((len(gv),4));col[gt.ravel()]=np.repeat(np.array([[*GL[n],1.] for n in gn])[gmi],3,0); nz=np.tile([0,1.,0],(len(gv),1)); uz=np.zeros((len(gv),2)); 
grp=np.array([('GlowRoof' if n.endswith('R') else 'GlowHoop' if n.endswith('H') else 'Screens' if n=='screen' else 'Doors' if n=='door' else 'Glow') for n in gn])[gmi]
for q in('Glow','GlowRoof','GlowHoop','Screens','Doors'): prim(q,gv,nz,uz,col,gt[grp==q],2)
js={'asset':{'version':'2.0'},'extensionsUsed':['KHR_mesh_quantization','EXT_texture_webp'],'extensionsRequired':['KHR_mesh_quantization','EXT_texture_webp'],'scene':0,'scenes':[{'nodes':list(range(len(nodes)))}],'nodes':nodes,'meshes':meshes,'materials':[{'name':'bakeA','pbrMetallicRoughness':{'baseColorTexture':{'index':0}}},{'name':'bakeB','pbrMetallicRoughness':{'baseColorTexture':{'index':1}}},{'name':'glow'}],'textures':[{'sampler':0,'extensions':{'EXT_texture_webp':{'source':i}}} for i in(0,1)],'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}],'images':images,'accessors':acc,'bufferViews':bv}
while len(Bf)%4:Bf.append(0)
js['buffers']=[{'byteLength':len(Bf)}];j=json.dumps(js,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
open('arena.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(Bf))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(Bf),0x004E4942)+bytes(Bf)); print('arena.glb',28+len(j)+len(Bf))
json.dump(dict(fans=fans,path=dict(X0=X0,X1=X1,ZN=ZN,ZS=ZS,R=R),aisles=AISLE,led=[[-.05,2.5,17.8],[UD-.15,UY-17,UY+1]],rail=[[-.2,22.4,30.4],[UD+.4,UY+4,UY+13]],lamps=LX,top=[dT+30,yT]),open('arena.json','w'),separators=(',',':'))
# a quick look
if len(sys.argv)>4:
    import mathutils
    for i,(p,t) in enumerate((((480,450,1040),(480,0,290)),((480,150,640),(480,90,0)),((60,60,470),(-60,90,120)))):
        c=bpy.data.cameras.new('c');c.angle=1.25;c.clip_end=5000;o=bpy.data.objects.new('c',c);o.location=(p[0],-p[2],p[1]);d=mathutils.Vector((t[0]-p[0],-(t[2]-p[2]),t[1]-p[1]));o.rotation_euler=d.to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o);sc.camera=o
        sc.render.resolution_x=960;sc.render.resolution_y=540;sc.cycles.samples=24;sc.cycles.use_denoising=True;sc.view_settings.view_transform='AgX';sc.render.filepath=f'/tmp/q{i}.png';bpy.ops.render.render(write_still=True)
