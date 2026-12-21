"""Executed by spatial.py inside the same bpy process."""
import moderngl as gl
ctx=gl.create_standalone_context(require=330)
scale=1 if mode in ("preview","proof") else 2
res=W*scale,H*scale
hdr=ctx.texture(res,4,dtype='f2')
hdr.repeat_x=hdr.repeat_y=False
scene_buffer=ctx.framebuffer([hdr],ctx.depth_renderbuffer(res))
final=ctx.simple_framebuffer((W,H),components=4)
program=ctx.program(vertex_shader="""#version 330
uniform mat4 mvp,model;
uniform int kind,theme;
uniform float time;
in vec3 pos,normal;
in vec2 coord;
out vec3 world,norm,local;
out vec2 uv;
void main(){
 vec3 v=pos;
 uv=coord;
 if(kind==6||kind==8||kind==10){
  v.xy+=coord.y*vec2(.38*sin(8.*coord.y+time*10.+v.y),.26*cos(13.*coord.y-time*8.+v.x));
 }
 if(kind==4) v.z+=.12*sin(v.y*8.+time*7.);
 local=v;
 world=(model*vec4(v,1.)).xyz;
 norm=mat3(model)*normal;
 gl_Position=mvp*vec4(v,1.);
}
""",fragment_shader="""#version 330
uniform sampler2D media;
uniform vec3 eye,base;
uniform int kind,theme;
uniform float time;
in vec3 world,norm,local;
in vec2 uv;
out vec4 frag;
#define sat(x) clamp(x,0.,1.)
float sq(float x){return x*x;}
float bar(float p,float w){return exp(-abs(p)*w);}
vec3 imageAt(vec2 v){return texture(media,vec2(v.x,1.-v.y)).rgb;}
void main(){
 vec3 v=normalize(eye-world);
 vec3 n=normalize(norm);
 if(dot(n,v)<0.) n=-n;
 float fres=pow(1.-abs(dot(v,n)),3.);
 vec3 refl=reflect(-v,n);
 float d=length(eye-world);
 vec3 blue=vec3(.13,.47,1.);
 vec3 c=base;
 if(kind<2){
  vec3 L=normalize(-world);
  float lam=max(dot(n,L),0.);
  float key=pow(max(0.,dot(refl,normalize(vec3(.45,.1,1.)))),30.);
  float strip=bar(refl.z-.49,40.)+bar(refl.z+.37,68.)+.6*bar(refl.y+.73,22.);
  float heat=pow(max(dot(refl,L),0.),10.);
  c=base*(.018+.11*lam+.25*fres+strip*3.9+key*2.4);
  c+=vec3(1.,.35,.048)*(heat*3.8+lam*.14+bar(refl.y-.65,12.))*min(1.,10./dot(world,world));
  c+=blue*(.21*pow(abs(refl.x),5.)+.35*fres);
 }else if(kind==2){
  vec3 raw=imageAt(uv);
  c=raw*raw*vec3(3.5,1.25,.8)+vec3(1.,.26,.024)*(.065+2.6*fres);
 }else if(kind==3){
  c=base*(1.65+1.3*sin(7.*world.x+time*9.));
 }else if(kind==4){
  c=base*(.36+2.*pow(.5+.5*sin(world.z*30.+time*14.),4.));
  if(d<1.65)discard;c*=smoothstep(1.65,3.,d);
 }else if(kind==5){
  vec3 video=imageAt(vec2(.71+local.x*.121,.5+local.z*.24));
  float rib=pow(.5+.5*cos(uv.x*6.283*40.+1.6*sin(uv.y*9.)),14.);
  float branch=bar(sin(uv.x*6.283*8.+.3*cos(uv.y*11.)),9.);
  float lip=bar(uv.y-.976,74.);
  float cells=pow(.5+.5*cos(uv.x*6.283*86.+sin(uv.y*30.)),5.)*pow(.5+.5*sin(uv.y*163.),7.);
  c=vec3(.008,.023,.104)*(.74+.45*video.b)+video*video*.25;
  c+=vec3(.1,.88,1.55)*(rib*.54+branch*.62+lip*2.1+fres*1.35);
  c+=vec3(1.,.11,.52)*(cells*1.24+pow(uv.y,4.)*.41+pow(1.-uv.y,4.));
  c+=vec3(.43,.91,1.)*pow(max(0.,refl.z),16.);
 }else if(kind==7&&theme==1){
  vec3 pic=imageAt(uv);
  c=pow(pic,vec3(2.))*vec3(.038,.061,.05)+vec3(.001,.006,.023);
 }else if(kind==7){
  vec3 img=imageAt(uv);
  float top=step(.7,abs(n.z));
  float h=local.z/2.7;
  float scan=bar(world.x+world.y*.38+9.-18.*time,5.);
  c=mix(vec3(.004,.012,.036),vec3(.012,.094,.16),h);
  c+=top*(img*img*vec3(.7,1.15,1.36)+h*h*vec3(.13,.21,.28));
  c+=vec3(.13,.72,1.)*h*(.12+.34*abs(n.y)+bar(fract(local.z*4.)-.5,23.)*.78)*(1.-top);
  c+=vec3(.09,.84,1.5)*scan*.8;
  c+=vec3(1.,.27,.035)*smoothstep(.59,.83,h)*(.62+top*.86);
 }else{
  c=base*(.37+fres*1.5+.43*sq(sin(uv.y*15.+time*8.)))*(1.-uv.y*.81);
 }
 c*=1.-.55*smoothstep(8.,24.,d);
 frag=vec4(c,1.);
}
""")
post=ctx.program(vertex_shader="""#version 330
out vec2 uv;
void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0.,1.);}
""",fragment_shader="""#version 330
in vec2 uv;
uniform sampler2D src;
uniform float time,lod;
uniform int theme;
out vec4 color;
void main(){
 vec2 p=uv-.5;
 vec3 c=textureLod(src,uv,lod).rgb;
 vec3 blur=vec3(0.);
 for(int i=2;i<8;i++){
  float l=float(i)+lod;
  vec2 delta=exp2(l)/vec2(textureSize(src,0))*.46;
  blur+=textureLod(src,uv+delta,l).rgb+textureLod(src,uv-delta,l).rgb;
  blur+=textureLod(src,uv+delta*vec2(1.,-1.),l).rgb+textureLod(src,uv-delta*vec2(1.,-1.),l).rgb;
 }
 c+=blur*(theme==0?.007:.012);
 if(theme==1)c+=vec3(.0,.1,.19)*exp(-length((p-vec2(.18,.59))*vec2(1.6,2.8)));
 c*=1.-1.16*dot(p,p);
 c=1.-exp(-max(c,vec3(0.))*1.18);
 c=pow(c,vec3(.57));
 float fade=smoothstep(.0,.05,time)*(1.-smoothstep(.946,1.,time));
 color=vec4(c*fade,1.);
}
""")
theme=["reactor","medusa","relief"].index(name)
program["theme"]=theme
post["theme"]=theme
post["lod"]=math.log2(scale)
quad=ctx.vertex_array(post,[])
draws=[]
def geometry(m,uv):
    m.calc_loop_triangles()
    ids=np.empty(len(m.loop_triangles)*3,dtype='i')
    m.loop_triangles.foreach_get('vertices',ids)
    pos=np.empty(len(m.vertices)*3,dtype='f')
    m.vertices.foreach_get('co',pos)
    ns=np.empty(len(m.vertices)*3,dtype='f')
    m.vertices.foreach_get('normal',ns)
    uvs=np.zeros((len(m.vertices),2),'f') if uv is None else np.asarray(uv,dtype='f')
    arr=np.column_stack((pos.reshape(-1,3),ns.reshape(-1,3),uvs))[ids]
    if not m.polygons[0].use_smooth:
        normal=np.empty(len(ids),dtype="f")
        m.loop_triangles.foreach_get("normal",normal)
        arr[:,3:6]=np.repeat(normal.reshape(-1,3),3,axis=0)
    return arr.tobytes()
for ob,k,col,uv in objs:
    buf=ctx.buffer(geometry(ob.data,uv))
    vao=ctx.vertex_array(program,[(buf,"3f 3f 2f","pos","normal","coord")])
    draws.append((ob,k,col,uv,buf,vao))
def matrix(m):return np.array(m,dtype='f').T.tobytes()
media=None
for frame in (sorted({1,round(N*.14),round(N*.32),round(N*.54),round(N*.81),N}) if mode=="proof" else range(1,N+1)):
    scene.frame_set(frame)
    dg=bpy.context.evaluated_depsgraph_get()
    image=Image.open(root/"media-000"/f"{frame:06}.png").convert("RGB")
    if media is None:
        media=ctx.texture(image.size,3)
        media.repeat_x=media.repeat_y=False
    media.write(image.tobytes())
    media.build_mipmaps()
    media.use(0)
    scene_buffer.use()
    ctx.enable(gl.DEPTH_TEST)
    scene_buffer.clear(.0008,.002,.008,depth=1.)
    vp=camera.calc_matrix_camera(dg,x=W,y=H)@camera.matrix_world.inverted()
    program["eye"].value=tuple(camera.location)
    program["time"].value=post["time"].value=(frame-1)/(N-1)
    for ob,k,col,uv,buf,vao in draws:
        if theme==2 and k==7:buf.write(geometry(ob.evaluated_get(dg).data,uv))
        program["kind"].value=k
        program["base"].value=col
        program["model"].write(matrix(ob.matrix_world))
        program["mvp"].write(matrix(vp@ob.matrix_world))
        vao.render()
    ctx.disable(gl.DEPTH_TEST)
    hdr.build_mipmaps()
    final.use()
    hdr.use(0)
    quad.render(vertices=3)
    pic=Image.frombytes('RGB',(W,H),final.read(components=3)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    pic.save(root/"frames"/f"{frame:06}.png",compress_level=1)
    if frame%24==0:print("Frame",frame,flush=True)

