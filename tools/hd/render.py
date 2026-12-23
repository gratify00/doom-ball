import bpy,sys,math,os
def shot(glb,out,w=300,h=400,yaw=-0.5,look=1.35,dist=7.2,lens=55,samples=16,camz=1.7):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb)
    sc=bpy.context.scene
    w_=bpy.data.worlds.new("w"); sc.world=w_; w_.use_nodes=True
    b=w_.node_tree.nodes.get("Background") or w_.node_tree.nodes.new("ShaderNodeBackground")
    b.inputs[0].default_value=(.10,.10,.16,1); b.inputs[1].default_value=1
    t=bpy.data.objects.new("t",None); t.location=(0,0,look); sc.collection.objects.link(t)
    def tr(o):
        c=o.constraints.new("TRACK_TO"); c.target=t; c.track_axis="TRACK_NEGATIVE_Z"; c.up_axis="UP_Y"
    for loc,e,col,s in (((-3,-4,4.5),520,(1,.95,.88),1.6),((4,-3,2.5),130,(.8,.88,1),3),((1.8,4.2,3.8),520,(.65,.78,1),2)):
        l=bpy.data.lights.new("l","AREA"); l.energy=e; l.color=col; l.size=s
        o=bpy.data.objects.new("l",l); o.location=loc; sc.collection.objects.link(o); tr(o)
    c=bpy.data.cameras.new("c"); c.lens=lens; o=bpy.data.objects.new("c",c)
    o.location=(math.sin(yaw)*dist,-math.cos(yaw)*dist,camz); sc.collection.objects.link(o); tr(o); sc.camera=o
    if globals().get("fix"): fix()
    sc.render.engine="CYCLES"; sc.cycles.samples=samples; sc.cycles.use_denoising=True; sc.cycles.max_bounces=3
    sc.render.resolution_x=w; sc.render.resolution_y=h; sc.view_settings.view_transform="Standard"
    sc.render.filepath=out; sc.render.image_settings.file_format="PNG"; bpy.ops.render.render(write_still=True)
if __name__=="__main__":
    a=sys.argv; import glob
    for g in a[2:]:
        shot(g,os.path.join(a[1],os.path.basename(g)[:-4]+".png"),220,300,samples=8)
