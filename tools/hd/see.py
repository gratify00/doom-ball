# render HD glb in Blender with the object-space normal map
import bpy,sys,math,render
from PIL import Image
def hd(glb,dbg,out,**k):
    orig=bpy.ops.render.render
    import types
    def fix():
        im=bpy.data.images.load(dbg+'_nor.png'); im.colorspace_settings.name='Non-Color'
        for m in bpy.data.materials:
            if not m.use_nodes: continue
            nt=m.node_tree; b=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
            if not b: continue
            for l in list(b.inputs['Normal'].links): nt.links.remove(l)
            t=nt.nodes.new('ShaderNodeTexImage');t.image=im;nm=nt.nodes.new('ShaderNodeVectorMath');nm.operation='MULTIPLY_ADD';nm.inputs[1].default_value=(2,2,2);nm.inputs[2].default_value=(-1,-1,-1)
            nt.links.new(t.outputs[0],nm.inputs[0]);nt.links.new(nm.outputs[0],b.inputs['Normal'])
    render.fix=fix; render.shot(glb,out,**k)
if __name__=='__main__':
    n=sys.argv[1]; views=[dict(yaw=-.5,dist=5.0,look=1.38),dict(yaw=.0,look=2.2,dist=3.4,camz=2.3),dict(yaw=-.75,look=2.15,dist=3.4,camz=2.35),dict(yaw=2.5,dist=5.0,look=1.38),dict(yaw=-.7,dist=2.3,look=.3,camz=.9),dict(yaw=-.35,dist=3.,look=1.25,camz=1.5)]
    W=Image.new('RGB',(1800,1600))
    for i,v in enumerate(views): hd(n+'.glb',n,f'/tmp/v{i}.png',w=600,h=800,samples=24,**v); W.paste(Image.open(f'/tmp/v{i}.png').convert('RGB'),(i%3*600,i//3*800))
    W.save(n+'_view.jpg',quality=90)
