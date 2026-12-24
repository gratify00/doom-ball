import json,subprocess
from lineup import JS
A=['banana:{"hat":"crown"}','steam:{"hat":"shades"}','bolt:{"hat":"tophat","jersey":"stripes"}','bear:{"hat":"shades","skin":"galaxy"}','king:{"hat":"tophat"}','wizcat:{"hat":"shades","skin":"gold"}','dino:{"hat":"crown"}']
B=['alien:{"hat":"shades"}','snowman:{"hat":"crown","jersey":"stripes"}','clock:{"hat":"shades"}','robot:{"hat":"shades"}','bunny:{"hat":"tophat"}','dragon:{"hat":"shades"}','octopus:{"hat":"tophat","skin":"lava"}']
v=[{"n":f"lx{i}","js":"(window.__L||[]).forEach(m=>tiltInner.remove(m.group));"+JS%(json.dumps(k),52,"-.35",62,265,42)} for i,k in enumerate((A,B))]
v.append({"n":"pow","js":"(window.__L||[]).forEach(m=>tiltInner.remove(m.group));ballMesh.visible=true;save.equip.p1.char='bolt';save.equip.p2.char='king';startGame();devFreeze=true;const a=players[0],b=players[1];players.forEach(p=>{if(p.mesh)p.mesh.group.visible=true});phase='play';a.x=560;a.y=300;a.fx=-1;a.fy=0;a.pcd=0;b.x=470;b.y=305;ball.mode='held';ball.holder=b;window.__u=usePower(a);screen='x';updateCamera=()=>{};camera.position.set(450,95,520);camera.lookAt(450,40,290);window.__o=[a.x,b.freeze,ball.mode,flashes.length]"})
subprocess.run(["timeout","280","python3","shot.py",json.dumps(v),"1600x640","1"])
