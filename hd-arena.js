/* =====================================================
   THE HD ARENA
   This file swaps the simple arena for the high-detail one (Fancy graphics only).
   - models/arena.glb  : the arena bowl, made in Blender with its lighting baked into pictures
   - models/crowd.glb  : four kinds of alien fans
   - Shaders (little programs for the graphics card) draw the floor, crowd, sky, light beams and final colors.
   ===================================================== */
(function () {
  "use strict";
  if (!renderer.capabilities.isWebGL2) return;
  const HDA = window.HDA = { ready: false, on: false, quality: 1 };
  // CONFIG: easy things to play with
  const LOOK = HDA.look = { bloom: 0.34, exposure: 1.0, saturation: 1.16, vignette: 0.38, grain: 0.02, reflect: 1.25, standsLight: 1.45, beams: 0.17 };
  const NOISE = `
  float h11(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
  float h21(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
  float h31(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
  float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
  float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z);}
  float fbm(vec3 p){float a=.5,s=0.;for(int i=0;i<6;i++){s+=a*n3(p);p=p*2.03+17.1;a*=.5;}return s;}
  float fbm2(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n2(p);p=p*2.03+17.1;a*=.5;}return s;}`;
  const time = { value: 0 }, uCheer = { value: 0 }, uWave = { value: new THREE.Vector4(480, 0, 270, 99) };   // wave: a ring of light that races out from the hoop after a score
  const envCube = { value: null };
  const hdOnly = [], oldOnly = [];                    // things to show in HD / things to hide in HD
  const hdRoot = new THREE.Group(); hdRoot.visible = false; scene.add(hdRoot); hdOnly.push(hdRoot);
  const lift = new THREE.Group(); hdRoot.add(lift);   // the bowl sinks down in Tilt zone

  // Everything that belongs to the old arena gets hidden
  const keep = new Set([tiltPivot, hdRoot, jumbo.g]);
  for (const s of searchlights) { keep.add(s.pivot); keep.add(s.spot); }
  for (const o of scene.children) if (!keep.has(o) && !o.isLight && !(o.isObject3D && o.type === "Object3D")) oldOnly.push(o);
  for (const g of courtGlows) oldOnly.push(g.m);

  /* ---------- 1. The sky: painted once by the graphics card, then reused ---------- */
  const skyRT = new THREE.WebGLCubeRenderTarget(1024, { format: THREE.RGBAFormat, type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
  (function paintSky() {
    const s = new THREE.Scene();
    s.add(new THREE.Mesh(new THREE.BoxGeometry(10, 10, 10), new THREE.ShaderMaterial({
      side: THREE.BackSide, depthWrite: false,
      vertexShader: `varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
      fragmentShader: `varying vec3 d;${NOISE}
      void main(){ vec3 r=normalize(d);
        vec3 q=r*2.1+vec3(3.,1.,7.); vec3 w=vec3(fbm(q),fbm(q+5.2),fbm(q+9.7)); float a=fbm(q+2.4*w), b=fbm(q*1.7+3.*w+4.);
        float band=exp(-pow(dot(r,normalize(vec3(.25,.82,.45)))*2.2,2.));                       // a milky way across the sky
        vec3 c=vec3(.006,.007,.022);
        float dust=smoothstep(.42,.78,a)*(.35+band);
        c+=vec3(.42,.06,.38)*pow(dust,1.4)*.75; c+=vec3(.05,.20,.50)*pow(smoothstep(.40,.8,b),1.5)*(.35+band*.9);
        c+=vec3(.95,.45,.25)*pow(smoothstep(.55,.85,a*b*2.1),2.)*.5*band; c+=vec3(.05,.40,.42)*pow(smoothstep(.5,.8,fbm(q*1.3+w.zxy*2.)),2.)*.28;
        c*=1.-.75*smoothstep(.5,.7,fbm(q*2.6+w*1.5+20.))*band;                                     // dark dust lanes
        for(int k=0;k<3;k++){ float sc=90.+float(k)*120.; vec3 p=r*sc,i=floor(p); float h=h31(i+float(k)*31.); if(h>.988-band*.02){ vec3 o=vec3(h31(i+1.),h31(i+2.),h31(i+3.))-.5; float dd=length(fract(p)-.5-o*.6); float m=pow(h31(i+7.),5.)*5.+.35; c+=mix(vec3(1.,.78,.6),vec3(.65,.8,1.),h31(i+9.))*m*smoothstep(.13,.0,dd); } }
        gl_FragColor=vec4(c,1.); }` })));
    const cc = new THREE.CubeCamera(0.1, 100, skyRT); s.add(cc); cc.update(renderer, s);
  })();
  const sky = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, depthTest: false, uniforms: { m: { value: skyRT.texture } },
    vertexShader: `varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*vec4(mat3(viewMatrix)*position*100.,1.);gl_Position=p.xyww;}`,
    fragmentShader: `uniform samplerCube m;varying vec3 d;void main(){vec3 c=textureCube(m,vec3(-d.x,d.yz)).rgb;gl_FragColor=vec4(pow(c,vec3(1./2.2))*.92,1.);}`,
  }));
  sky.frustumCulled = false; sky.renderOrder = -1000; hdRoot.add(sky);

  // Planets with swirling clouds, an atmosphere glow and rings
  function planet(x, y, z, r, kind, ring) {
    const sun = new THREE.Vector3(0.75, 0.45, 0.55).normalize();
    const body = new THREE.Mesh(new THREE.SphereGeometry(r, 96, 64), new THREE.ShaderMaterial({
      uniforms: { t: time, sun: { value: sun }, kind: { value: kind } },
      vertexShader: `varying vec3 n,p,v;void main(){n=normalize(mat3(modelMatrix)*normal);p=normal;vec4 w=modelMatrix*vec4(position,1.);v=normalize(cameraPosition-w.xyz);gl_Position=projectionMatrix*viewMatrix*w;}`,
      fragmentShader: `uniform float t,kind;uniform vec3 sun;varying vec3 n,p,v;${NOISE}
      void main(){ vec3 q=normalize(p); float a=t*.004; q.xz=mat2(cos(a),-sin(a),sin(a),cos(a))*q.xz; vec3 c;
        if(kind<.5){ vec3 w=vec3(fbm(q*3.),fbm(q*3.+4.),0.); float s=q.y*7.+2.2*(fbm(vec3(q.x*2.,q.y*9.,q.z*2.)+w)-.5)+.5*w.x; float b=.5+.5*sin(s*3.1), e=.5+.5*sin(s*7.7+1.); c=mix(vec3(.62,.26,.12),vec3(1.,.78,.50),b); c=mix(c,vec3(.95,.92,.82),e*.4); c=mix(c,vec3(.75,.16,.12),smoothstep(.20,.05,length((q-normalize(vec3(.3,-.28,.9)))*vec3(1.,1.9,1.)))*.85); c*=.75+.5*fbm(q*22.); }
        else if(kind<1.5){ float h=fbm(q*2.6+1.3*fbm(q*5.)); c=mix(vec3(.03,.10,.34),vec3(.10,.42,.60),smoothstep(.3,.5,h)); c=mix(c,mix(vec3(.16,.30,.12),vec3(.5,.4,.24),fbm(q*9.)),smoothstep(.52,.56,h)); c=mix(c,vec3(1.),smoothstep(.5,.72,fbm(q*4.+vec3(t*.01,0,0)+2.*fbm(q*6.)))*.9); }
        else { float h=fbm(q*4.); c=mix(vec3(.30,.28,.34),vec3(.62,.58,.62),h); for(int i=0;i<3;i++){ vec3 g=q*(3.+float(i)*4.); vec3 o=floor(g); float d=length(fract(g)-.5-(vec3(h31(o),h31(o+3.),h31(o+5.))-.5)*.5); c*=mix(1.,.62+.6*smoothstep(.0,.3,d),step(d,.3)); } }
        float l=dot(n,sun); float f=pow(1.-max(dot(n,v),0.),3.); vec3 atm=kind<.5?vec3(1.,.62,.36):kind<1.5?vec3(.35,.65,1.):vec3(0.);
        c=c*(smoothstep(-.12,.9,l)*1.15+.015)+atm*f*smoothstep(-.35,.7,l)*1.1; gl_FragColor=vec4(pow(c,vec3(1./2.2)),1.); }` }));
    body.position.set(x, y, z); body.rotation.set(0.25, 0, 0.35); hdRoot.add(body);
    if (kind < 2) { const halo = new THREE.Mesh(new THREE.SphereGeometry(r * 1.09, 64, 48), new THREE.ShaderMaterial({ side: THREE.BackSide, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { sun: { value: sun }, c: { value: new THREE.Color(kind < 1 ? 0xffa060 : 0x59a6ff) } },
      vertexShader: `varying vec3 n,v;void main(){n=normalize(mat3(modelMatrix)*normal);vec4 w=modelMatrix*vec4(position,1.);v=normalize(cameraPosition-w.xyz);gl_Position=projectionMatrix*viewMatrix*w;}`,
      fragmentShader: `uniform vec3 sun,c;varying vec3 n,v;void main(){float f=pow(clamp(-dot(n,v)*2.6,0.,1.),2.2);gl_FragColor=vec4(c*f*smoothstep(-.5,.6,dot(n,sun))*.75,1.);}` })); halo.position.copy(body.position); hdRoot.add(halo); }
    if (ring) { const g = new THREE.RingGeometry(r * 1.3, r * 2.25, 160, 1); const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ side: THREE.DoubleSide, transparent: true, depthWrite: false, uniforms: { r: { value: r } },
      vertexShader: `varying float d;varying vec2 q;void main(){d=length(position.xy);q=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
      fragmentShader: `uniform float r;varying float d;varying vec2 q;${NOISE}void main(){float x=(d/r-1.3)/.95;float b=.35+.65*n2(vec2(x*38.,1.))*n2(vec2(x*120.,4.))*1.6;b*=smoothstep(0.,.05,x)*smoothstep(1.,.9,x)*(1.-.92*smoothstep(.03,.0,abs(x-.58)));vec3 c=mix(vec3(1.,.80,.58),vec3(.75,.62,.72),x);float sh=1.-.85*smoothstep(1.02,.9,abs(q.x*.35-q.y*.1)/r+step(0.,q.y)*9.);gl_FragColor=vec4(c*(.45+.4*b)*sh,b*.85);}` }));
      m.position.copy(body.position); m.rotation.set(-Math.PI / 2 + 0.42, 0.18, 0); hdRoot.add(m); }
  }
  planet(-620, 640, -2300, 430, 0, true); planet(1750, 900, -2100, 260, 1, false); planet(700, 1050, -2700, 90, 2, false);

  /* ---------- 2. The arena surfaces: baked Blender lighting + metal panels + reflections ---------- */
  function bakedMat(tex) {
    return new THREE.ShaderMaterial({
      uniforms: { map: { value: tex }, env: envCube, t: time, cheer: uCheer, k: { value: LOOK.standsLight }, wave: uWave },
      vertexShader: `attribute vec4 color;varying vec2 u;varying vec3 w,n,on,op;varying vec4 c;void main(){u=uv;c=color;op=position;on=normal;vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;n=mat3(modelMatrix)*normal;gl_Position=projectionMatrix*viewMatrix*p;}`,
      fragmentShader: `uniform sampler2D map;uniform samplerCube env;uniform float t,cheer,k;uniform vec4 wave;varying vec2 u;varying vec3 w,n,on,op;varying vec4 c;${NOISE}
      float line(float x,float s,float wd){float a=abs(fract(x/s-.5)-.5)*s;float f=fwidth(x);return 1.-smoothstep(wd,wd+f*1.2,a);}
      void main(){ vec3 L=pow(texture2D(map,u).rgb,vec3(2.5))*1.5; vec3 N=normalize(gl_FrontFacing?n:-n); vec3 V=normalize(cameraPosition-w);
        vec3 a=abs(normalize(on)); vec2 q=a.y>.6?op.xz:(a.x>a.z?op.zy:op.xy); float dist=length(cameraPosition-w); float near=smoothstep(900.,250.,dist);
        float gl=c.r, pat=c.g, rough=1.-gl*.8; if(pat>.5&&pat<.7){ gl*=.45; rough=.62; } float det=1.;
        if(pat>.3){ vec2 s=pat>.95?vec2(24.,16.):pat>.7?vec2(40.,1e4):vec2(64.,64.); float g=max(line(q.x,s.x,.28),line(q.y,s.y,.28)); vec2 id=floor(q/s); det*=mix(.82,1.18,h21(id+.5)); det*=1.-.6*g*(.4+.6*near);
          vec2 e=abs(fract(q/s)-.5)*s; float bolt=length(e-(s*.5-3.)); if(s.y<1e3) det*=1.+near*(.8*smoothstep(.95,.7,bolt)-.6*smoothstep(1.3,1.,bolt)*step(.95,bolt)); rough+=.15*(h21(id)-.5); }
        float gr=pat>.1?1.:.25; det*=1.+gr*(.2*(n2(q*.9)-.5)*near+.06*(n2(q*.12)-.5)); rough+=.22*gr*(fbm2(q*.05)-.5); rough=clamp(rough,.04,1.);
        vec3 lin=L*k*det*(1.+cheer*.35); float rg=abs(distance(w.xz,wave.xz)-wave.w*620.); lin+=L*3.*exp(-rg*rg/3600.)*exp(-wave.w*1.4)*step(wave.w,3.);
        vec3 R=reflect(-V,N); vec3 e2=textureLod(env,vec3(-R.x,R.yz),rough*6.5).rgb; float F=mix(.03,.42,gl*gl)+(.6*(1.-rough))*pow(1.-max(dot(N,V),0.),4.);
        lin+=e2*F*(.35+.65*min(1.,dot(L,vec3(9.)))); gl_FragColor=vec4(pow(max(lin,0.),vec3(1./2.2)),1.); }`,
      side: THREE.DoubleSide, extensions: { derivatives: true },
    });
  }
  const glowMat = (k) => new THREE.ShaderMaterial({ uniforms: { k: { value: k }, t: time, cheer: uCheer, wave: uWave }, side: THREE.DoubleSide,
    vertexShader: `attribute vec4 color;varying vec3 c,w;void main(){c=color.rgb;vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}`,
    fragmentShader: `uniform float k,t,cheer;uniform vec4 wave;varying vec3 c,w;void main(){float r=abs(distance(w.xz,wave.xz)-wave.w*620.);float b=1.+cheer*.5*sin(t*14.-w.x*.02)+4.*exp(-r*r/2500.)*exp(-wave.w*1.2)*step(wave.w,3.);gl_FragColor=vec4(pow(c,vec3(.8))*k*b,1.);}` });

  /* ---------- 3. The hardwood floor ---------- */
  const paintCv = document.createElement("canvas"), glowCv = document.createElement("canvas"); paintCv.width = glowCv.width = 3840; paintCv.height = glowCv.height = 2160;
  const mk = cv => { const t = new THREE.CanvasTexture(cv); t.anisotropy = renderer.capabilities.getMaxAnisotropy(); return t; };
  const paintTex = mk(paintCv), glowTexHD = mk(glowCv);
  function paintFloor() {
    const P = paintCv.getContext("2d"), G = glowCv.getContext("2d");
    for (const c of [P, G]) { c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, 3840, 2160); c.scale(4, 4);
      if (rules.tilt) { const m = 40; c.scale(W / (COURT.w + m * 2), H / (COURT.h + m * 2)); c.translate(-(COURT.x - m), -(COURT.y - m)); } }
    G.fillStyle = "#000"; G.fillRect(-500, -500, 2000, 2000);
    const { x, y, w, h } = COURT, mx = x + w / 2, bw = CONFIG.PAINT_W, bh = CONFIG.PAINT_H, T3 = CONFIG.THREE_POINT_DIST, a3 = Math.PI / 2.2;
    // paint on the wood (see-through where the wood should show)
    P.fillStyle = "#0d0a2b"; P.fillRect(-500, -500, 2000, 2000); P.clearRect(x, y, w, h);
    const wash = (x0, c0, c1) => { const g = P.createLinearGradient(x0 < mx ? x : x + w, 0, mx, 0); g.addColorStop(0, c0); g.addColorStop(1, c1); P.fillStyle = g; P.fillRect(x0, y, w / 2, h); };
    wash(x, "rgba(214,18,92,.62)", "rgba(120,20,120,.30)"); wash(mx, "rgba(18,92,214,.62)", "rgba(60,30,150,.30)");
    P.fillStyle = "rgba(58,10,120,.92)"; P.fillRect(x, CY - bh / 2, bw, bh); P.fillRect(x + w - bw, CY - bh / 2, bw, bh);
    P.fillStyle = "rgba(20,10,60,.80)"; P.beginPath(); P.arc(mx, CY, 76, 0, 7); P.fill();
    P.fillStyle = "rgba(255,255,255,.92)"; P.font = "italic 900 27px system-ui, sans-serif"; P.textAlign = "center"; P.textBaseline = "middle";
    P.fillText("D O O M   B A L L", x + w * .25, y + h + 20); P.fillText("D O O M   B A L L", x + w * .75, y + h + 20);
    P.save(); P.globalAlpha = .07; P.font = "italic 900 150px system-ui, sans-serif"; P.fillStyle = "#fff"; P.save(); P.translate(x + w * .345, CY); P.rotate(-Math.PI / 2); P.fillText("DOOM", 0, 0); P.restore(); P.save(); P.translate(x + w * .655, CY); P.rotate(Math.PI / 2); P.fillText("BALL", 0, 0); P.restore(); P.restore();
    drawBananaLogo(P, mx, CY);
    // glowing inlays: thin, crisp light tubes set into the wood
    const cyan = "#19e6ff", pink = "#ff2fa8", vio = "#8f4dff";
    const ln = (c, wd, f) => { G.save(); G.lineCap = "round"; G.lineJoin = "round"; G.strokeStyle = c; G.globalAlpha = .16; G.lineWidth = wd * 5; G.filter = "blur(" + 14 + "px)"; G.beginPath(); f(); G.stroke(); G.filter = "none"; G.globalAlpha = 1; G.lineWidth = wd; G.beginPath(); f(); G.stroke(); G.restore();
      P.save(); P.strokeStyle = "rgba(5,4,16,.9)"; P.lineWidth = wd + 1.6; P.beginPath(); f(); P.stroke(); P.restore(); };
    ln(vio, 2.2, () => { G.rect(x, CY - bh / 2, bw, bh); G.rect(x + w - bw, CY - bh / 2, bw, bh); P.rect(x, CY - bh / 2, bw, bh); P.rect(x + w - bw, CY - bh / 2, bw, bh); });
    const both = f => () => { f(G); f(P); };
    ln(vio, 1.8, both(c => { c.arc(x + bw, CY, bh / 2, -Math.PI / 2, Math.PI / 2); c.moveTo(x + w - bw, CY - bh / 2); c.arc(x + w - bw, CY, bh / 2, -Math.PI / 2, Math.PI / 2, true); }));
    ln(cyan, 3, both(c => { c.rect(x, y, w, h); c.moveTo(mx, y); c.lineTo(mx, y + h); }));
    ln(pink, 2.6, both(c => { c.arc(mx, CY, 62, 0, Math.PI * 2); })); ln(cyan, 1.6, both(c => { c.arc(mx, CY, 78, 0, Math.PI * 2); }));
    ln(pink, 2.8, both(c => { c.arc(HOOP.left.x, CY, T3, -a3, a3); })); ln(pink, 2.8, both(c => { c.arc(HOOP.right.x, CY, T3, Math.PI - a3, Math.PI + a3); }));
    ln(cyan, 1.6, both(c => { c.arc(HOOP.left.x, CY, 34, -Math.PI / 2, Math.PI / 2); })); ln(cyan, 1.6, both(c => { c.arc(HOOP.right.x, CY, 34, Math.PI / 2, Math.PI * 1.5); }));
    for (const i of [-3, -2, -1, 1, 2, 3]) for (const s of [0, 1]) { const px = s ? x + w - bw * (.28 + Math.abs(i) * .17) : x + bw * (.28 + Math.abs(i) * .17), py = CY + Math.sign(i) * (bh / 2 + 5); G.fillStyle = vio; G.fillRect(px - 1.2, py - 4, 2.4, 8); }
    paintTex.needsUpdate = glowTexHD.needsUpdate = true;
  }
  const mirrorRT = new THREE.WebGLRenderTarget(1280, 720, { stencilBuffer: true, type: THREE.HalfFloatType, format: THREE.RGBAFormat, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter });
  const mirrorCam = new THREE.PerspectiveCamera(), mirrorMat = { value: new THREE.Matrix4() }, mirrorAmt = { value: 1 };
  const floorHD = new THREE.ShaderMaterial({
    lights: true, extensions: { derivatives: true },
    uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.lights, { paint: { value: null }, glow: { value: null }, mirror: { value: null }, mm: { value: new THREE.Matrix4() }, size: { value: new THREE.Vector2(W, H) } }]),
    vertexShader: `#include <common>
    #include <shadowmap_pars_vertex>
    uniform mat4 mm;varying vec2 u;varying vec3 w;varying vec4 mu;
    void main(){
      #include <beginnormal_vertex>
      #include <defaultnormal_vertex>
      #include <begin_vertex>
      #include <project_vertex>
      #include <worldpos_vertex>
      #include <shadowmap_vertex>
      u=uv; vec4 p=modelMatrix*vec4(position,1.); w=p.xyz; mu=mm*p; }`,
    fragmentShader: `#include <common>
    #include <packing>
    #include <bsdfs>
    #include <lights_pars_begin>
    #include <shadowmap_pars_fragment>
    #include <shadowmask_pars_fragment>
    uniform sampler2D paint,glow,mirror;uniform vec2 size;uniform float t,cheer,amt,refl;uniform vec4 wave;varying vec2 u;varying vec3 w;varying vec4 mu;
    ${NOISE}
    void main(){ vec2 q=u*size; vec3 V=normalize(cameraPosition-w); float fw=max(length(fwidth(q)),1e-4), near=smoothstep(1.6,.25,fw);
      // planks: long boards with random lengths, tints and wood grain
      float pw=7.; float row=floor(q.y/pw); float xo=q.x+h11(row+.5)*170.; float L=88.; float bi=floor(xo/L); float id=h21(vec2(bi,row)); vec2 lp=vec2(mod(xo,L),mod(q.y,pw));
      float ed=min(min(lp.y,pw-lp.y),min(lp.x,L-lp.x)); float seam=1.-smoothstep(.10,.10+fw*1.1,ed); seam*=min(1.,.5/fw);
      vec2 gq=vec2(q.x*.055+id*91.,q.y*1.15+id*37.); float g1=fbm2(gq+vec2(0.,1.6*n2(gq*vec2(.9,.35)))), g2=n2(vec2(q.x*.35+id*50.,q.y*9.)); float ring=.5+.5*sin((lp.y*1.4+g1*9.+id*20.)*2.2);
      vec3 wood=mix(vec3(.34,.165,.075),vec3(.62,.36,.18),id*.55+.45*g1); wood*=mix(1.,.80+.28*ring,.55*near+.2); wood*=mix(1.,.86+.24*g2,near); wood*=1.-.62*seam;
      vec4 pt=texture2D(paint,u); vec3 pc=pt.a>0.?pt.rgb:vec3(0.); vec3 alb=mix(wood*.60,pow(pc,vec3(1.9)),pt.a); alb*=1.-.30*seam; alb*=.93+.12*id;
      // lighting: arena lights with player shadows, brighter in the middle
      float sh=mix(.42,1.,getShadowMask()); float pool=.62+.55*exp(-dot((w.xz-vec2(480.,270.))/vec2(430.,260.),(w.xz-vec2(480.,270.))/vec2(430.,260.))); vec3 lin=alb*sh*pool*1.18*vec3(1.02,.98,1.06);
      // glowing lines, with a wave of light racing outward after a score
      vec3 gl=texture2D(glow,u).rgb; gl=pow(gl,vec3(1.6)); float r=abs(distance(w.xz,wave.xz)-wave.w*620.); float wv=exp(-r*r/2200.)*exp(-wave.w*1.1)*step(wave.w,3.); float pulse=1.+.12*sin(t*1.6-w.x*.012)+cheer*.6; vec3 em=gl*(1.55*pulse+7.*wv);
      em+=mix(vec3(1.,.15,.6),vec3(.1,.75,1.),clamp(w.x/960.,0.,1.))*wv*.35;
      // soft reflections in the lacquer: blurrier where the floor is scuffed
      float sc=fbm2(q*.045+3.), sc2=n2(q*vec2(.9,.12)); float rough=.05+.26*sc*sc+.06*sc2*near+.05*pt.a+.2*seam*near; vec2 wob=(vec2(n2(q*.5),n2(q*.5+40.))-.5)*.0035+vec2(0.,(id-.5)*.006); vec2 m=mu.xy/mu.w+wob;
      float lod=rough*7.5; vec3 rf=textureLod(mirror,m,lod).rgb*.5+textureLod(mirror,m+vec2(0.,.006+.012*rough),lod+1.).rgb*.3+textureLod(mirror,m+vec2(0.,.02+.03*rough),lod+2.).rgb*.2; rf=pow(min(rf,6.),vec3(2.0));
      float F=.09+.75*pow(1.-max(V.y,0.),2.6); F*=1.-.5*seam*near; lin+=rf*F*amt*refl;
      vec3 c=pow(max(lin,0.),vec3(1./2.2)); gl_FragColor=vec4(c+em,1.); }`,
  });
  Object.assign(floorHD.uniforms, { t: time, cheer: uCheer, wave: uWave, amt: mirrorAmt, refl: { value: LOOK.reflect } });
  floorHD.uniforms.paint.value = paintTex; floorHD.uniforms.glow.value = glowTexHD; floorHD.uniforms.mirror.value = mirrorRT.texture; floorHD.uniforms.mm = mirrorMat;
  const oldFloorMat = floor.material;
  const oldRedraw = redrawCourt; redrawCourt = function () { oldRedraw(); paintFloor(); };
  // Draw the world upside-down below the floor, into a picture the floor can blur
  const _pl = new THREE.Plane(), _cp = new THREE.Vector4(), _q4 = new THREE.Vector4(), _nrm = new THREE.Vector3(0, 1, 0);
  function drawMirror() {
    mirrorAmt.value = rules.tilt ? 0 : 1; if (rules.tilt || camera.position.y < 2) return;
    camera.updateMatrixWorld(); const p = camera.position, d = new THREE.Vector3(0, 0, -1).applyQuaternion(camera.quaternion), up = new THREE.Vector3(0, 1, 0).applyQuaternion(camera.quaternion);
    mirrorCam.position.set(p.x, -p.y, p.z); mirrorCam.up.set(up.x, -up.y, up.z).negate(); mirrorCam.up.set(-up.x, up.y, -up.z); mirrorCam.lookAt(p.x + d.x, -p.y - d.y, p.z + d.z);
    mirrorCam.projectionMatrix.copy(camera.projectionMatrix); mirrorCam.far = camera.far; mirrorCam.updateMatrixWorld(); mirrorCam.matrixWorldInverse.copy(mirrorCam.matrixWorld).invert();
    mirrorMat.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(mirrorCam.projectionMatrix).multiply(mirrorCam.matrixWorldInverse);
    _pl.setFromNormalAndCoplanarPoint(_nrm, new THREE.Vector3(0, 0.3, 0)).applyMatrix4(mirrorCam.matrixWorldInverse); _cp.set(_pl.normal.x, _pl.normal.y, _pl.normal.z, _pl.constant);     // cut off everything under the floor
    const pm = mirrorCam.projectionMatrix, e = pm.elements; _q4.set((Math.sign(_cp.x) + e[8]) / e[0], (Math.sign(_cp.y) + e[9]) / e[5], -1, (1 + e[10]) / e[14]); _cp.multiplyScalar(2 / _cp.dot(_q4)); e[2] = _cp.x; e[6] = _cp.y; e[10] = _cp.z + 1; e[14] = _cp.w;
    const vis = floor.visible, au = renderer.shadowMap.autoUpdate; floor.visible = false; renderer.shadowMap.autoUpdate = false;
    renderer.setRenderTarget(mirrorRT); renderer.clear(); renderer.render(scene, mirrorCam); renderer.setRenderTarget(null); floor.visible = vis; renderer.shadowMap.autoUpdate = au;
  }

  /* ---------- 4. LED boards, glass rails and light beams ---------- */
  let D = null;                                        // arena.json: where the fans, boards and rails go
  function pathAt(s, d) {
    const { X0, X1, ZN, ZS, R } = D.path, Lw = ZS - ZN - R, La = Math.PI / 2 * R, Ln = X1 - X0 - 2 * R;
    if (s <= Lw) return [X0 - d, ZS - s]; s -= Lw;
    if (s <= La) return [X0 + R - (R + d) * Math.cos(s / R), ZN + R - (R + d) * Math.sin(s / R)]; s -= La;
    if (s <= Ln) return [X0 + R + s, ZN - d]; s -= Ln;
    if (s <= La) return [X1 - R + (R + d) * Math.sin(s / R), ZN + R - (R + d) * Math.cos(s / R)]; s -= La;
    return [X1 + d, ZN + R + s];
  }
  function strip(d, y0, y1) {
    const { X0, X1, ZN, ZS, R } = D.path, T = 2 * (ZS - ZN - R) + Math.PI * R + X1 - X0 - 2 * R, n = 260, pos = [], uv = [], ix = [];
    for (let i = 0; i <= n; i++) { const s = T * i / n, [x, z] = pathAt(s, d); pos.push(x, y0, z, x, y1, z); uv.push(s, 0, s, 1); if (i < n) { const k = i * 2; ix.push(k, k + 2, k + 1, k + 1, k + 2, k + 3); } }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(ix); return g;
  }
  function ledTexture(words, cols) {
    const cv = document.createElement("canvas"); cv.width = 4096; cv.height = 96; const c = cv.getContext("2d");
    const g = c.createLinearGradient(0, 0, 4096, 0); cols.forEach((k, i) => g.addColorStop(i / (cols.length - 1), k)); c.fillStyle = "#05040f"; c.fillRect(0, 0, 4096, 96); c.globalAlpha = .28; c.fillStyle = g; c.fillRect(0, 0, 4096, 96); c.globalAlpha = 1;
    c.font = "italic 900 66px system-ui, sans-serif"; c.textBaseline = "middle"; c.textAlign = "center"; const step = 4096 / words.length;
    words.forEach((w, i) => { c.fillStyle = "#fff"; c.fillText(w, (i + .5) * step, 51, step * .84); c.fillStyle = cols[i % cols.length]; c.fillRect(i * step - 5, 14, 10, 68); }); c.fillStyle = g; c.fillRect(0, 0, 4096, 6); c.fillRect(0, 90, 4096, 6);
    const t = mk(cv); t.wrapS = THREE.RepeatWrapping; return t;
  }
  const leds = [];
  function addLed(d, y0, y1, tex, tex2, speed, flip) {
    const m = new THREE.ShaderMaterial({ extensions: { derivatives: true }, side: THREE.DoubleSide, uniforms: { a: { value: tex }, b: { value: tex2 }, t: time, cheer: uCheer, sp: { value: speed }, hh: { value: y1 - y0 } },
      vertexShader: `varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
      fragmentShader: `uniform sampler2D a,b;uniform float t,cheer,sp,hh;varying vec2 u;void main(){ float px=.62; vec2 q=vec2(u.x,u.y*hh); vec2 c=(floor(q/px)+.5)*px; float f=length(fwidth(q))/px; float near=smoothstep(.9,.25,f); vec2 s=mix(q,c,near); vec2 uv2=vec2(s.x/(hh*42.7)+t*sp,s.y/hh); vec3 k=texture2D(a,uv2).rgb; vec3 k2=texture2D(b,vec2(s.x/(hh*42.7)-t*.14,s.y/hh)).rgb*(.65+.5*step(.5,fract(t*4.))); k=mix(k,k2,smoothstep(.35,.45,cheer)); float dd=length(fract(q/px)-.5); k*=mix(1.,1.7*smoothstep(.52,.28,dd),near); gl_FragColor=vec4(pow(k,vec3(1.15))*1.35+.012,1.); }` });
    const mesh = new THREE.Mesh(strip(d, y0, y1), m); lift.add(mesh); leds.push(m);
  }
  function addGlass(d, y0, y1) {
    lift.add(new THREE.Mesh(strip(d, y0, y1), new THREE.ShaderMaterial({ side: THREE.DoubleSide, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { env: envCube },
      vertexShader: `varying vec3 w;varying vec2 u;void main(){u=uv;w=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
      fragmentShader: `uniform samplerCube env;varying vec3 w;varying vec2 u;void main(){vec3 V=normalize(cameraPosition-w);vec3 n=normalize(cross(dFdx(w),dFdy(w)));if(dot(n,V)<0.)n=-n;vec3 R=reflect(-V,n);float F=.05+.8*pow(1.-dot(n,V),4.);vec3 c=textureLod(env,vec3(-R.x,R.yz),1.5).rgb*F+vec3(.10,.22,.32)*(.05+.35*smoothstep(.93,1.,u.y));gl_FragColor=vec4(pow(c,vec3(.6)),1.);}`, extensions: { derivatives: true } })));
  }
  for (const s of searchlights) {                       // the light beams get soft edges and drifting dust
    s.oldMat = s.beam.material; s.oldGeo = s.beam.geometry; const g = new THREE.CylinderGeometry(3, 52, 1, 40, 1, true); g.translate(0, -0.5, 0);
    s.hdGeo = g; s.hdMat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { c: { value: s.oldMat.color }, t: time, k: { value: LOOK.beams } },
      vertexShader: `varying vec3 w,n;varying float y;void main(){y=-position.y;vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;n=normalize(mat3(modelMatrix)*vec3(normal.x,0.,normal.z));gl_Position=projectionMatrix*viewMatrix*p;}`,
      fragmentShader: `uniform vec3 c;uniform float t,k;varying vec3 w,n;varying float y;${NOISE}void main(){vec3 V=normalize(cameraPosition-w);float e=pow(abs(dot(normalize(n),V)),2.4);float dust=.55+.9*n3(w*.018+vec3(t*.10,-t*.05,t*.04))*n3(w*.06+vec3(-t*.2,t*.1,0.));float a=e*mix(1.,.10,pow(y,.6))*dust*smoothstep(1.,.86,y);gl_FragColor=vec4(c*a*k,1.);}` });
  }

  /* ---------- 5. The crowd ---------- */
  const crowdMats = [];
  function buildCrowd(gltf) {
    let tex = null; gltf.scene.traverse(o => { if (o.isMesh && !tex) tex = o.material.map; });
    tex.encoding = THREE.LinearEncoding; tex.anisotropy = 4; const mask = (() => { let t = null; gltf.scene.traverse(o => { if (o.isMesh && !t) t = o.material.roughnessMap; }); return t; })();
    const off = [0, 1.7, 3.4, 5.1], armP = [[.42, 1.0], [.35, .93], [.46, .80], [.36, .88]];
    const skins = [0x7cff5a, 0xb060ff, 0x35dcff, 0xff58c8, 0xff9330, 0xe9ff4a, 0x5c86ff, 0x2dffb8, 0xff6a5a, 0xd8b8ff].map(h => new THREE.Color(h)), sticks = [0x19e6ff, 0xff2fa8, 0xffe21f, 0x6cff4a].map(h => new THREE.Color(h));
    const lists = [[], [], [], []]; D.fans.forEach(f => lists[Math.floor(Math.random() * 4)].push(f));
    for (let k = 0; k < 4; k++) {
      const pos = [], nor = [], uv = [], part = [], ix = []; let base = 0;
      gltf.scene.updateMatrixWorld(true);
      gltf.scene.traverse(o => { if (!o.isMesh || !o.name.startsWith("s" + k)) return; const g = o.geometry, P = g.attributes.position, N = g.attributes.normal, U = g.attributes.uv, pt = /Arm1/.test(o.name) ? 1 : /Arm2/.test(o.name) ? 2 : 0;
        for (let i = 0; i < P.count; i++) { pos.push(P.getX(i) - off[k], P.getY(i), P.getZ(i)); nor.push(N.getX(i), N.getY(i), N.getZ(i)); const nu = U.normalized && U.array instanceof Uint16Array ? 65535 : 1; uv.push(U.getX(i) / (U.getX(i) > 1.01 ? nu : 1), U.getY(i) / (U.getY(i) > 1.01 ? nu : 1)); part.push(pt); }
        for (let i = 0; i < g.index.count; i++) ix.push(g.index.getX(i) + base); base += P.count; });
      const st = new THREE.CylinderGeometry(.045, .045, .75, 6); { const P = st.attributes.position, N = st.attributes.normal; for (let i = 0; i < P.count; i++) { pos.push(P.getX(i) + armP[k][0] + .205, P.getZ(i) * -1 + armP[k][1] - .62, P.getY(i) * -1 * -1 + .32); nor.push(N.getX(i), N.getY(i), N.getZ(i)); uv.push(0, 0); part.push(3); } for (let i = 0; i < st.index.count; i++) ix.push(st.index.getX(i) + base); }
      const g = new THREE.InstancedBufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute("part", new THREE.Float32BufferAttribute(part, 1)); g.setIndex(ix);
      const L = lists[k], a = new Float32Array(L.length * 4), b = new Float32Array(L.length * 4), c = new Float32Array(L.length * 3), e = new Float32Array(L.length * 3);
      L.forEach((f, i) => { a.set([f[0], f[1], f[2], f[3] + (Math.random() - .5) * .5], i * 4); b.set([Math.random() * 6.283, 0.7 + Math.random() * .7, Math.random() < .3 ? 1 : 0, 13.6 + Math.random() * 3.2], i * 4); const q = skins[Math.floor(Math.random() * skins.length)]; c.set([q.r, q.g, q.b], i * 3); const h = Math.random() < .30 ? sticks[Math.floor(Math.random() * 4)] : null; e.set(h ? [h.r, h.g, h.b] : [0, 0, 0], i * 3); });
      g.setAttribute("ia", new THREE.InstancedBufferAttribute(a, 4)); g.setAttribute("ib", new THREE.InstancedBufferAttribute(b, 4)); g.setAttribute("ic", new THREE.InstancedBufferAttribute(c, 3)); g.setAttribute("ie", new THREE.InstancedBufferAttribute(e, 3)); g.instanceCount = L.length;
      const m = new THREE.ShaderMaterial({ uniforms: { map: { value: tex }, orm: { value: mask }, t: time, cheer: uCheer, wave: uWave, piv: { value: new THREE.Vector2(...armP[k]) } },
        vertexShader: `attribute float part;attribute vec4 ia,ib;attribute vec3 ic,ie;uniform float t,cheer;uniform vec2 piv;uniform vec4 wave;varying vec2 u;varying vec3 n,w,tc,gc;varying float ly;
        void main(){ u=uv;tc=ic;gc=ie;vec3 p=position,q=normal; float ph=ib.x, ex=clamp(cheer*1.25+ib.z*.45,0.,1.); float s=sin(t*(4.+cheer*5.)*ib.y+ph);
          float d=distance(ia.xz,vec2(480.,270.)); float mex=smoothstep(.93,1.,sin(t*.55-atan(ia.x-480.,ia.z-270.)*1.0)); ex=max(ex,mex*.9);      // a stadium wave travels around the stands
          if(part>.5){ float sd=part<1.5?-1.:1.; float up=mix(.12,2.55,ex)+s*.30*(.35+ex); if(part>2.5&&dot(ie,ie)<.01) p=vec3(0.); vec2 o=vec2(sd*piv.x,piv.y),r=p.xy-o; float c=cos(sd*up),z=sin(sd*up); if(part<2.5||dot(ie,ie)>.01) p.xy=o+vec2(r.x*c-r.y*z,r.x*z+r.y*c); q.xy=vec2(q.x*c-q.y*z,q.x*z+q.y*c); }
          float hop=max(0.,s)*(.05+.42*cheer+.25*mex); float sq=1.+.05*s*(.4+cheer); p.y=p.y*sq+hop; p.x+=.05*sin(t*1.7*ib.y+ph)*p.y; ly=position.y;
          float a=ia.w,ca=cos(a),sa=sin(a); mat2 m=mat2(ca,-sa,sa,ca); p.xz=m*p.xz; q.xz=m*q.xz; n=q; w=p*ib.w+ia.xyz; vec4 wp=modelMatrix*vec4(w,1.); gl_Position=projectionMatrix*viewMatrix*wp; if(part>2.5) ly=-9.; }`,
        fragmentShader: `uniform sampler2D map,orm;uniform float t,cheer;uniform vec4 wave;varying vec2 u;varying vec3 n,w,tc,gc;varying float ly;
        void main(){ if(ly<-5.){ gl_FragColor=vec4(gc*2.4+.25,1.); return; } vec3 N=normalize(n),V=normalize(cameraPosition-w); vec3 a=texture2D(map,u).rgb; float k=smoothstep(.82,.93,texture2D(orm,u).g); a=mix(a,a*mix(tc,vec3(1.),.10),k); a=pow(a,vec3(2.2));
          vec3 toC=normalize(vec3(480.,40.,270.)-w); float side=clamp(w.x/960.,0.,1.); vec3 court=mix(vec3(1.,.42,.72),vec3(.45,.72,1.),side); float dc=exp(-max(0.,distance(w.xz,vec2(480.,270.))-330.)/420.);
          float df=max(dot(N,toC)*.6+.4,0.); vec3 L=vec3(.075,.06,.13)*(.6+.4*N.y)+court*df*df*.62*(.35+.65*dc)+vec3(.9,.85,1.)*max(dot(N,normalize(vec3(.1,.9,.35))),0.)*.20; L*=smoothstep(-.1,.9,ly)*.75+.25;
          float r=abs(distance(w.xz,wave.xz)-wave.w*620.); L+=court*1.6*exp(-r*r/4000.)*exp(-wave.w)*step(wave.w,3.); L*=1.+cheer*.7;
          vec3 c=a*L; float f=pow(1.-max(dot(N,V),0.),3.); c+=mix(vec3(.7,.2,1.),vec3(.2,.7,1.),side)*f*.16*smoothstep(.1,.8,ly); vec3 H=normalize(V+vec3(.1,.8,.4)); c+=pow(max(dot(N,H),0.),40.)*.12; gl_FragColor=vec4(pow(c,vec3(1./2.2)),1.); }` });
      const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; lift.add(mesh); crowdMats.push(m);
    }
    // camera flashes twinkling in the stands
    const F = 420, fp = new Float32Array(F * 3), fh = new Float32Array(F); for (let i = 0; i < F; i++) { const f = D.fans[Math.floor(Math.random() * D.fans.length)]; fp.set([f[0], f[1] + 17, f[2]], i * 3); fh[i] = Math.random() * 100; }
    const fg = new THREE.BufferGeometry(); fg.setAttribute("position", new THREE.BufferAttribute(fp, 3)); fg.setAttribute("h", new THREE.BufferAttribute(fh, 1));
    const fl = new THREE.Points(fg, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { t: time, cheer: uCheer, px: { value: 1 } },
      vertexShader: `attribute float h;uniform float t,cheer,px;varying float a;void main(){float r=mix(9.,1.6,min(cheer,1.));float c=fract(t/r+h);a=smoothstep(.0,.004*9./r,c)*smoothstep(.018*9./r,.004*9./r,c);vec4 p=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*p;gl_PointSize=a>.01?px*26000./-p.z*.5:0.;}`,
      fragmentShader: `varying float a;void main(){vec2 q=gl_PointCoord*2.-1.;float r=length(q);float s=exp(-r*r*16.)*2.5+exp(-abs(q.x)*26.)*exp(-abs(q.y)*4.)*.7+exp(-abs(q.y)*26.)*exp(-abs(q.x)*4.)*.7;gl_FragColor=vec4(vec3(.85,.92,1.)*s*a*smoothstep(1.,.6,r),1.);}` })); fl.frustumCulled = false; HDA.flash = fl; lift.add(fl);
  }

  /* ---------- 6. Hoops and Jumbotron ---------- */
  function dressHoop(side, src, glowSrc, mB) {
    const g = hoopMeshes[side][0], net = g.userData.net, dir = side === "left" ? 1 : -1; const olds = g.children.filter(o => o !== net); olds.forEach(o => oldOnly.push(o));
    const hd = new THREE.Group(); hd.rotation.y = dir > 0 ? 0 : Math.PI; g.add(hd); hdOnly.push(hd);
    const m = new THREE.Mesh(src.geometry, mB); m.castShadow = true; const gl = new THREE.Mesh(glowSrc.geometry, glowMat(1.7)); hd.add(m, gl);
    const cv = document.createElement("canvas"); cv.width = 768; cv.height = 512; const c = cv.getContext("2d"); c.strokeStyle = "#fff"; c.lineWidth = 13; c.strokeRect(12, 12, 744, 488); c.lineWidth = 11; c.strokeRect(384 - 118, 262, 236, 176);
    c.globalAlpha = .9; c.font = "italic 900 60px system-ui, sans-serif"; c.textAlign = "center"; c.fillStyle = "#fff"; c.fillText("DOOM BALL", 384, 110);
    const board = new THREE.Mesh(new THREE.PlaneGeometry(77, 50), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { map: { value: mk(cv) }, env: envCube, cheer: uCheer, col: { value: new THREE.Color(dir > 0 ? 0xff2f7a : 0x19b8ff) } },
      vertexShader: `varying vec2 u;varying vec3 w,n;void main(){u=uv;vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;n=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*viewMatrix*p;}`,
      fragmentShader: `uniform sampler2D map;uniform samplerCube env;uniform vec3 col;uniform float cheer;varying vec2 u;varying vec3 w,n;void main(){vec3 V=normalize(cameraPosition-w),N=normalize(n);if(dot(N,V)<0.)N=-N;vec3 R=reflect(-V,N);float F=.10+.7*pow(1.-max(dot(N,V),0.),3.);vec3 e=pow(textureLod(env,vec3(-R.x,R.yz),.8).rgb,vec3(1./2.2));float ln=texture2D(map,u).a;vec2 b=min(u,1.-u);float ed=exp(-min(b.x*1.5,b.y)*26.);vec3 c=e*F+col*(ed*(.8+cheer*1.5)+.05);c=mix(c,vec3(1.)*(.92+cheer),ln);gl_FragColor=vec4(c,clamp(F*.9+.16+ed*.6+ln,0.,1.));}` }));
    board.position.set(-22, 119, 0); board.rotation.y = Math.PI / 2; board.renderOrder = 3; hd.add(board);
    // the little scoreboard on top shows that team's points
    const sc = document.createElement("canvas"); sc.width = 128; sc.height = 72; const st = new THREE.CanvasTexture(sc); const sm = new THREE.Mesh(new THREE.PlaneGeometry(26, 14), new THREE.MeshBasicMaterial({ map: st, color: new THREE.Color(1.5, 1.5, 1.5) })); sm.position.set(-20.3, 159, 0); sm.rotation.y = Math.PI / 2; hd.add(sm);
    HDA["clock_" + side] = { sc, st, k: "" };
    // a real rope net
    const rows = 7, cols = 14, geos = [], pos = [], nor = [], ix = []; const rp = (r, k) => [Math.cos(k / cols * Math.PI * 2) * r, Math.sin(k / cols * Math.PI * 2) * r];
    const rope = (a, b) => { const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), t = B.clone().sub(A).normalize(), s = new THREE.Vector3(0, 1, 0.01).cross(t).normalize(), q = t.clone().cross(s), n = pos.length / 3; for (const p of [A, B]) for (let i = 0; i < 5; i++) { const an = i / 5 * 6.283, v = s.clone().multiplyScalar(Math.cos(an)).addScaledVector(q, Math.sin(an)); nor.push(v.x, v.y, v.z); pos.push(p.x + v.x * .42, p.y + v.y * .42, p.z + v.z * .42); } for (let i = 0; i < 5; i++) { const j = (i + 1) % 5; ix.push(n + i, n + j, n + 5 + i, n + j, n + 5 + j, n + 5 + i); } };
    const rad = i => 15 - 6.2 * Math.pow(i / rows, .8) + (i === rows ? .8 : 0); for (let i = 0; i < rows; i++) for (let k = 0; k < cols; k++) { const o = i % 2 ? .5 : 0, [ax, az] = rp(rad(i), k + o), [bx, bz] = rp(rad(i + 1), k + o + .5), [cx, cz] = rp(rad(i + 1), k + o - .5), y0 = -2 - i * 4.3, y1 = -2 - (i + 1) * 4.3; rope([ax, y0, az], [bx, y1, bz]); rope([ax, y0, az], [cx, y1, cz]); }
    const ng = new THREE.BufferGeometry(); ng.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); ng.setAttribute("normal", new THREE.Float32BufferAttribute(nor, 3)); ng.setIndex(ix);
    const nm = new THREE.Mesh(ng, new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .8, emissive: 0x3a3a48, side: THREE.DoubleSide })); nm.castShadow = true; net.children.forEach(o => oldOnly.push(o)); net.add(nm); hdOnly.push(nm);
  }
  function dressJumbo(env) {
    const g = jumbo.g, scr = []; const metal = new THREE.MeshStandardMaterial({ color: 0x23202f, metalness: .9, roughness: .38, envMap: env, envMapIntensity: 1.2 }), dark = new THREE.MeshStandardMaterial({ color: 0x0c0b14, metalness: .5, roughness: .6, envMap: env });
    g.traverse(o => { if (o.isMesh && o.material.map === jumbo.tex) scr.push(o); else if (o.isMesh && !jumbo.crown.includes(o)) oldOnly.push(o); });
    jumbo.cv.width = 1024; jumbo.cv.height = 600; jumbo.cv.getContext("2d").scale(2, 2); jumbo.tex.dispose(); jumbo.tex.anisotropy = 8; jumbo.key = "";
    const led = new THREE.ShaderMaterial({ extensions: { derivatives: true }, uniforms: { map: { value: jumbo.tex }, cheer: uCheer }, vertexShader: `varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
      fragmentShader: `uniform sampler2D map;uniform float cheer;varying vec2 u;void main(){vec2 n=vec2(256.,150.);vec2 q=u*n;float f=length(fwidth(q));float near=smoothstep(.8,.3,f);vec3 c=texture2D(map,mix(u,(floor(q)+.5)/n,near)).rgb;c*=mix(1.,1.6*smoothstep(.55,.3,length(fract(q)-.5)),near);gl_FragColor=vec4(pow(c,vec3(1.1))*1.45+.01,1.);}` });
    const hd = new THREE.Group(); g.add(hd); hdOnly.push(hd); const box = (w, h, d, x, y, z, m, p) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); (p || hd).add(b); return b; };
    scr.forEach(s => { s.userData.old = s.material; s.userData.hd = led; const sw = s.geometry.parameters.width, sh = s.geometry.parameters.height, fr = new THREE.Group(); fr.position.copy(s.position); fr.rotation.copy(s.rotation); const par = new THREE.Group(); par.rotation.copy(s.parent.rotation); par.add(fr); hd.add(par);
      box(sw + 9, 5, 7, 0, sh / 2 + 2.6, -.4, metal, fr); box(sw + 9, 5, 7, 0, -sh / 2 - 2.6, -.4, metal, fr); for (const q of [-1, 1]) { box(5, sh + 10, 7, q * (sw / 2 + 2.6), 0, -.4, metal, fr); for (let i = 0; i < 5; i++) box(6.2, 1, 7.6, q * (sw / 2 + 2.6), -sh / 2 + sh * (i + .5) / 5, -.4, dark, fr); }
      for (let i = 0; i < 9; i++) box(1.1, 1.1, 1, -sw / 2 + sw * i / 8, sh / 2 + 2.6, 3.4, dark, fr); box(sw * .9, .9, .9, 0, -sh / 2 - 2.6, 3.4, new THREE.MeshBasicMaterial({ color: new THREE.Color(.2, 2.1, 2.4) }), fr); });
    const body = new THREE.Mesh(new THREE.CylinderGeometry(99, 65, 73, 4, 1), dark); body.rotation.y = Math.PI / 4; hd.add(body); const cap = new THREE.Mesh(new THREE.CylinderGeometry(80, 100, 12, 4), metal); cap.rotation.y = Math.PI / 4; cap.position.y = 45; hd.add(cap);
    for (const [cx, cz] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) { const c = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 230, 8), metal); c.position.set(cx * 34, 160, cz * 34); hd.add(c); const sp = box(13, 50, 13, cx * 62, 4, cz * 62, metal); sp.rotation.y = Math.PI / 4; }
    const hub = new THREE.Mesh(new THREE.CylinderGeometry(46, 60, 9, 32), metal); hub.position.y = -41; hd.add(hub); const lens = new THREE.Mesh(new THREE.CylinderGeometry(24, 24, 1, 40), new THREE.MeshBasicMaterial({ color: new THREE.Color(.7, 1.6, 2.2) })); lens.position.y = -46; hd.add(lens);
    const halo = new THREE.Mesh(new THREE.TorusGeometry(52, 1.6, 10, 72), new THREE.MeshBasicMaterial({ color: new THREE.Color(2.4, .3, 1.3) })); halo.rotation.x = Math.PI / 2; halo.position.y = -46; hd.add(halo);
    HDA.screens = scr;
  }

  /* ---------- 7. Final picture: glow, film colors, sharpness ---------- */
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), null), qs = new THREE.Scene(), qc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); quad.frustumCulled = false; qs.add(quad);
  const FV = `varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}`;
  const pass = (fs, un) => new THREE.ShaderMaterial({ vertexShader: FV, fragmentShader: "varying vec2 u;" + fs, uniforms: un, depthTest: false, depthWrite: false });
  const down = pass(`uniform sampler2D s;uniform vec2 p;uniform float first;vec3 g(vec2 o){vec3 c=texture2D(s,u+o*p).rgb;if(first>.5){c=min(c,vec3(8.));float b=max(c.r,max(c.g,c.b));c*=smoothstep(.92,1.5,b);c/=1.+b*.15;}return c;}void main(){vec3 c=g(vec2(0.))*.125;c+=(g(vec2(-1,-1))+g(vec2(1,-1))+g(vec2(-1,1))+g(vec2(1,1)))*.125;c+=(g(vec2(-2,-2))+g(vec2(2,-2))+g(vec2(-2,2))+g(vec2(2,2)))*.03125;c+=(g(vec2(0,-2))+g(vec2(0,2))+g(vec2(-2,0))+g(vec2(2,0)))*.0625;gl_FragColor=vec4(c,1.);}`, { s: { value: null }, p: { value: new THREE.Vector2() }, first: { value: 0 } });
  const upm = pass(`uniform sampler2D s,b;uniform vec2 p;uniform float k;void main(){vec3 c=texture2D(s,u).rgb*4.;c+=(texture2D(s,u+vec2(-1,0)*p).rgb+texture2D(s,u+vec2(1,0)*p).rgb+texture2D(s,u+vec2(0,-1)*p).rgb+texture2D(s,u+vec2(0,1)*p).rgb)*2.;c+=texture2D(s,u+p).rgb+texture2D(s,u-p).rgb+texture2D(s,u+vec2(1,-1)*p).rgb+texture2D(s,u+vec2(-1,1)*p).rgb;gl_FragColor=vec4(c/16.*k+texture2D(b,u).rgb,1.);}`, { s: { value: null }, b: { value: null }, p: { value: new THREE.Vector2() }, k: { value: .85 } });
  const grade = pass(`uniform sampler2D s,b;uniform vec2 p;uniform float bl,ex,sat,vig,gr,t;${NOISE}
    void main(){ vec2 q=u-.5; float r2=dot(q,q); vec2 ca=q*r2*.0045; vec3 c=vec3(texture2D(s,u+ca).r,texture2D(s,u).g,texture2D(s,u-ca).b);
      vec3 n=min((texture2D(s,u+vec2(p.x,0.)).rgb+texture2D(s,u-vec2(p.x,0.)).rgb+texture2D(s,u+vec2(0.,p.y)).rgb+texture2D(s,u-vec2(0.,p.y)).rgb)*.25,vec3(1.2)); vec3 cm=min(c,vec3(1.2)); c+=clamp((cm-n)*.35,-.06,.06);
      c+=texture2D(b,u).rgb*bl; c*=ex;
      float m=max(c.r,max(c.g,c.b)); float k=.68; float nm=m<k?m:k+(1.-k)*(1.-exp(-(m-k)/(1.-k)*.9)); c*=nm/max(m,1e-4); c=mix(c,vec3(nm),smoothstep(2.2,7.,m)*.75);      // bright neon keeps its color instead of turning white
      c=mix(c,c*c*(3.-2.*c),.42); float l=dot(c,vec3(.3,.59,.11)); c=mix(vec3(l),c,sat); c=mix(c,c*vec3(.93,.96,1.10),(1.-l)*.35); c*=1.-vig*smoothstep(.12,.72,r2*1.6); c+=(h21(u*vec2(1920.,1080.)+fract(t)*91.)-.5)*gr; gl_FragColor=vec4(c,1.); }`,
    { s: { value: null }, b: { value: null }, p: { value: new THREE.Vector2() }, bl: { value: LOOK.bloom }, ex: { value: LOOK.exposure }, sat: { value: LOOK.saturation }, vig: { value: LOOK.vignette }, gr: { value: LOOK.grain }, t: time });
  let main = null, chain = [], pr = 0;
  function setSize(force) {
    const want = Math.min(2.7, Math.max(1.5, (canvas.clientWidth || W) * (window.devicePixelRatio || 1) / W)) * HDA.quality; if (!force && Math.abs(want - pr) < .08) return;
    pr = want; renderer.setPixelRatio(pr); renderer.setSize(W, H, false); hud.width = W * pr; hud.height = H * pr; hctx.setTransform(pr, 0, 0, pr, 0, 0);
    const w = Math.round(W * pr), h = Math.round(H * pr); if (main) { main.dispose(); chain.forEach(c => { c.d.dispose(); c.u.dispose(); }); }
    main = new THREE.WebGLMultisampleRenderTarget(w, h, { type: THREE.HalfFloatType, format: THREE.RGBAFormat, stencilBuffer: true }); main.samples = 4; chain = []; const o = { type: THREE.HalfFloatType, format: THREE.RGBAFormat, depthBuffer: false };
    for (let i = 0, a = w, b = h; i < 7; i++) { a = Math.max(2, a >> 1); b = Math.max(2, b >> 1); chain.push({ d: new THREE.WebGLRenderTarget(a, b, o), u: new THREE.WebGLRenderTarget(a, b, o) }); }
    mirrorRT.setSize(w >> 1, h >> 1); if (HDA.flash) HDA.flash.material.uniforms.px.value = pr / 1.5 * .034;
  }
  function blit(m, to) { quad.material = m; renderer.setRenderTarget(to); renderer.render(qs, qc); }
  function drawHD() {
    for (const p of platformParts) p.visible = false;             // the new deck replaces the old platform
    setSize(); if (roof) roof.forEach(r => { r.visible = camMode !== "overhead" || screen !== "game"; }); drawMirror();
    renderer.setRenderTarget(main); renderer.clear(); renderer.render(scene, camera); const au = renderer.shadowMap.autoUpdate; renderer.shadowMap.autoUpdate = false;
    let src = main; chain.forEach((c, i) => { down.uniforms.s.value = src.texture; down.uniforms.p.value.set(1 / src.width, 1 / src.height); down.uniforms.first.value = i ? 0 : 1; blit(down, c.d); src = c.d; });
    let s2 = chain[6].d; for (let i = 5; i >= 0; i--) { upm.uniforms.s.value = s2.texture; upm.uniforms.b.value = chain[i].d.texture; upm.uniforms.p.value.set(1 / s2.width, 1 / s2.height); blit(upm, chain[i].u); s2 = chain[i].u; }
    grade.uniforms.s.value = main.texture; grade.uniforms.b.value = s2.texture; grade.uniforms.p.value.set(1 / main.width, 1 / main.height); blit(grade, null); renderer.shadowMap.autoUpdate = au;
  }
  HDA.regrade = () => { grade.uniforms.bl.value = LOOK.bloom; grade.uniforms.ex.value = LOOK.exposure; grade.uniforms.sat.value = LOOK.saturation; grade.uniforms.vig.value = LOOK.vignette; floorHD.uniforms.refl.value = LOOK.reflect; HDA.baked.forEach(m => { m.uniforms.k.value = LOOK.standsLight; }); };

  /* ---------- 8. Loading, and switching between the HD and simple arenas ---------- */
  let roof = null; const oldEnv = ENV_TEX; let hdEnv = null;
  const wasVis = new Map();
  function setHD(on) {
    if (HDA.on === on) return; HDA.on = on;
    for (const o of oldOnly) { if (on) { wasVis.set(o, o.visible); o.visible = false; } else o.visible = wasVis.get(o); }
    for (const o of hdOnly) o.visible = on;
    floor.material = on ? floorHD : oldFloorMat; if (floorMirror) floorMirror.visible = false;
    for (const s of searchlights) { s.beam.material = on ? s.hdMat : s.oldMat; s.beam.geometry = on ? s.hdGeo : s.oldGeo; }
    for (const s of HDA.screens) s.material = on ? s.userData.hd : s.userData.old;
    jumbo.crown.forEach(r => { r.material.color.multiplyScalar(on ? 1.9 : 1 / 1.9); });
    ENV_TEX = on ? hdEnv : oldEnv; scene.traverse(o => { const m = o.material; if (m && m.isMeshStandardMaterial && m.envMap && (m.envMap === oldEnv || m.envMap === hdEnv)) { m.envMap = ENV_TEX; m.needsUpdate = true; } });
    if (on) { sun.shadow.mapSize.set(4096, 4096); sun.shadow.camera.left = -620; sun.shadow.camera.right = 620; sun.shadow.camera.top = 420; sun.shadow.camera.bottom = -420; sun.shadow.camera.updateProjectionMatrix(); if (sun.shadow.map) { sun.shadow.map.dispose(); sun.shadow.map = null; } setSize(true); }
    else { for (const p of platformParts) p.visible = !rules.tilt; pr = 0; renderer.setPixelRatio(PR); renderer.setSize(W, H, false); hud.width = W * PR; hud.height = H * PR; hctx.setTransform(PR, 0, 0, PR, 0, 0); }
  }
  const load = u => new Promise((ok, no) => new THREE.GLTFLoader().load(u, ok, null, no));
  HDA.start = async function (base) {
    const [A, C, J] = await Promise.all([load(base + "arena.glb"), load(base + "crowd.glb"), fetch(base + "arena.json").then(r => r.json())]); D = J;
    const get = n => A.scene.getObjectByName(n), tx = o => { const t = o.material.map; t.encoding = THREE.LinearEncoding; t.anisotropy = 8; return t; };
    const mA = bakedMat(tx(get("Static"))), mB = bakedMat(tx(get("Roof"))); HDA.baked = [mA, mB]; const st = get("Static"); st.material = mA; lift.add(st); const rf = get("Roof"); rf.material = mB; const gr = get("GlowRoof"); gr.material = glowMat(2.2); roof = [rf, gr]; lift.add(rf, gr);
    for (const [n, k] of [["Glow", 1.75], ["Screens", 1.5], ["Doors", .55]]) { const o = get(n); o.material = glowMat(k); lift.add(o); }
    const hoop = get("Hoop"), hg = get("GlowHoop"); dressHoop("left", hoop, hg, mB); dressHoop("right", hoop, hg, mB);
    const t1 = ledTexture(["DOOM BALL", "HOOPS AT THE EDGE OF THE GALAXY", "MAKE SOME NOISE!", "BIG NANNER SMOOTHIES", "SLAM DUNK ZONE", "ZERO-G SNEAKERS"], ["#19e6ff", "#ff2fa8", "#ffd23d", "#8f4dff", "#19e6ff"]), t2 = ledTexture(["★ SCORE! ★", "WHAT A SHOT!", "★ SCORE! ★", "BOOM!", "★ SCORE! ★", "WOW!"], ["#ffd23d", "#ff2fa8", "#ffd23d"]);
    addLed(D.led[0][0], D.led[0][1], D.led[0][2], t1, t2, .006); addLed(D.led[1][0], D.led[1][1], D.led[1][2], t1, t2, -.004); for (const r of D.rail) addGlass(r[0], r[1], r[2]);
    buildCrowd(C); paintFloor();
    // Take a 360° picture of the finished arena, so shiny things reflect the real neon around them
    const cubeRT = new THREE.WebGLCubeRenderTarget(256, { type: THREE.HalfFloatType, format: THREE.RGBAFormat, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }), cc = new THREE.CubeCamera(5, 6000, cubeRT); cc.position.set(480, 95, 270); scene.add(cc); envCube.value = skyRT.texture;
    dressJumbo(oldEnv); setHD(true); const hide = [...players.map(p => p.mesh && p.mesh.group).filter(Boolean), ballMesh], hv = hide.map(o => o.visible); hide.forEach(o => { o.visible = false; }); floorHD.uniforms.amt = { value: 0 }; renderer.shadowMap.needsUpdate = true; cc.update(renderer, scene); floorHD.uniforms.amt = mirrorAmt; hide.forEach((o, i) => { o.visible = hv[i]; }); scene.remove(cc);
    envCube.value = cubeRT.texture; const pm = new THREE.PMREMGenerator(renderer); hdEnv = pm.fromCubemap(cubeRT.texture).texture; pm.dispose(); HDA.on = false; for (const o of oldOnly) o.visible = wasVis.get(o); jumbo.crown.forEach(r => r.material.color.multiplyScalar(1 / 1.9)); setHD(gfxMode === "fancy"); HDA.ready = true;
    renderer.setRenderTarget(null); return "HD arena ready";
  };
  // Hook into the game
  const oldFrame = renderFrame, oldCrowd = animateCrowd, oldCam = updateCamera; let lastCheer = 0, last = 0;
  let started = false, slowT = 0, slowN = 0, tries = 0, before = 0;
  function begin() { if (started || HDA.manual) return; started = true; HDA.start("models/").catch(e => console.warn("HD arena could not load, keeping the simple one:", e && e.message)); }
  // If the computer can't keep up, draw a little less sharply. If that doesn't help, go back (then the slowness is something else).
  function keepSmooth() {
    const n = performance.now(); if (n - slowT < 4000) { slowN++; return; }
    const fps = slowN * 1000 / (n - slowT), steady = slowT && n - slowT < 4600; slowT = n; slowN = 0; if (!steady || document.hidden || tries > 2) return;
    if (before) { if (fps < before * 1.15) { HDA.quality /= .72; tries = 9; } before = 0; return; }
    if (fps < 48) { before = fps; HDA.quality *= .72; tries++; }
  }
  renderFrame = function () { if (gfxMode === "fancy") begin(); if (HDA.on && HDA.ready) keepSmooth(); if (HDA.ready) setHD(gfxMode === "fancy"); if (HDA.on && HDA.ready) drawHD(); else oldFrame(); };
  animateCrowd = function (now, dt) {
    if (!HDA.on) { oldCrowd(now, dt); return; }
    cheer *= Math.pow(0.985, dt); if (cheer > lastCheer + .3) uWave.value.set(ball.x, 0, ball.y, 0); lastCheer = cheer; uCheer.value = Math.min(1.5, cheer < .02 ? 0 : cheer); time.value = now * .001 % 3600; uWave.value.w += Math.min(.1, (now - last) * .001); last = now;
    lift.position.y += ((rules.tilt ? -80 : 0) - lift.position.y) * .1;
    for (const [side, tm] of [["left", "B"], ["right", "A"]]) { const c = HDA["clock_" + side], k = String(score[tm]) + screen; if (c && c.k !== k) { c.k = k; const x = c.sc.getContext("2d"); x.fillStyle = "#07060c"; x.fillRect(0, 0, 128, 72); x.fillStyle = "#ff4a1f"; x.font = "900 60px ui-monospace, monospace"; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText(String(score[tm]).padStart(2, "0"), 64, 40); c.st.needsUpdate = true; } }
  };
  updateCamera = function (dt) {
    if (HDA.on && screen === "splash") { const t = Date.now() * .00007, r = 430 + Math.sin(t * 2.3) * 60; camPos.set(480 + Math.cos(t) * r, 172 + Math.sin(t * 1.7) * 26, 290 + Math.sin(t) * r * .72); camLook.set(480, 96, 262); camera.position.copy(camPos); camera.lookAt(camLook); return; }
    oldCam(dt);
  };
})();
