#version 330
in vec2 uv;
out vec4 result;
uniform sampler2D rendered,live,card,matte,model;
uniform float t;
uniform int kind;
uniform vec2 pivot;
uniform float radius;
const vec2 ar=vec2(1.77777778,1.);
float sq(float a){return a*a;}
float g(float x){return exp(-x*x);}
float s(float a,float b,float x){return smoothstep(a,b,x);}
float hash(vec2 a){vec3 v=fract(a.xyx*vec3(.1031,.103,.0973));v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);}
vec3 hdr(vec2 p,vec3 col){
 float d=length(p);
 return col*(.27*exp(-d*5.)+.37*exp(-d*32.)+.43*exp(-d*123.)+.153*exp(-abs(p.x)*3.2-abs(p.y)*312.));}
vec3 stars(vec2 p,float seed){
 vec2 a=floor(p);
 float h=hash(a);
 vec2 b=fract(p)-vec2(hash(a+.64),hash(a+2.25));
 return vec3(.49,.72,1.)*step(.91,h)*g(length(b)*(6.+6.*h))*(.45+.42*cos(h*310.+seed+t))*h;
}
vec3 orrery(){
 float flight=s(3.03,6.,t);
 vec2 p=(uv-pivot)*ar;
 float size=radius*(1.-.16*s(5.91,8.96,t));
 vec2 q=p/size;
 vec2 d=.5+q*.401;
 vec3 media=texture(live,clamp(d,.001,.999)).rgb;
 float r=length(q);
 float mask=1.-s(1.07,1.246,max(abs(q.x),abs(q.y)));
 float flare=(.73+.47*g((t-4.93)*3.7));
 vec3 space=vec3(.005,.011,.025)+vec3(.091,.144,.216)*g(length(p-vec2(-.67,.56))*1.62);
 space+=stars((uv+vec2(.002*t,t*.003))*ar*57.,.4)*.49+stars((uv-vec2(.004*t,.005*t))*ar*27.,.9)*.49;
 vec3 plasma=pow(media,vec3(.87,.986,1.19))*vec3(1.237,.989,.72);
 plasma+=vec3(1.,.418,.038)*g((r-.982)*26.)*.16;
 vec3 aura=vec3(1.,.319,.027)*(exp(-abs(r-.97)*4.81)*.26+.095*exp(-r*.91));
 vec3 c=space*s(.93,1.05,r)+aura+plasma*mask;
 vec4 ring=texture(rendered,uv,.48+.94*s(.53,1.03,length(p)));
 float cover=min(1.,ring.a*1.92)*max(s(.961,1.01,r),s(.56,.955,ring.a));
 c=mix(c,ring.rgb,cover*(1.-s(4.76,6.29,t)));
 c+=aura*.18; c+=hdr(p-vec2(.226,-.211),vec3(1.,.62,.291))*.57*g((t-1.972)*2.4);
 c+=hdr(p-vec2(.754,-.667)*size,vec3(1.,.506,.19))*(.26+.55*flight)*flare;
 c+=hdr(p+vec2(size*.749,size*.66),vec3(1.,.7,.391))*.38;
 c+=texture(rendered,uv,4.7).rgb*vec3(.12,.081,.046)*g((r-1.1)*.88)*(1.-flight);
 c*=1.-.912*(1.-s(.343,.563,uv.x))*(1.-s(2.8,4.9,t));
 return c;
}
vec3 formation(){
 vec4 field=texture(rendered,uv,.6+.87*s(.32,.78,length(uv-.5)));
 vec3 plate=mix(texture(live,uv,4.7).rgb*.33,field.rgb,field.a);
 vec3 liveframe=texture(live,uv).rgb;
 float open=s(4.58,4.975,t);
 vec3 c=mix(plate,liveframe,open);
 float beam=uv.x-uv.y*.268-.48 +.38*cos(t*1.23);
 c+=vec3(.75,.137,.046)*g(beam*39.)*.25*(1.-open);
 c+=vec3(.8,.166,.043)*g(beam*13.)*.088*(1.-open);
 c*=1.-.49*g(length((uv-.5)*vec2(1.1,2.86)))*(1.-open);
 return c;
}
vec3 typography(vec3 c){
 float enter=s(0.,1.11,t),leave=s(2.94,4.21,t);
 bool sci=kind==0;
 vec2 center=sci?vec2(.263,.466):vec2(.5,.458);
 vec2 v=(uv-center)*ar;
 v.x+=sci?.352*leave:-.57*leave;
 v.y+=.062*leave-.027*(1.-enter);
 float w=(sci?.644:1.11)*(.953+.027*t+.35*sq(1.-enter)+.61*sq(leave));
 v/=w;
 float a=sci?.014*(1.-enter):-.058+.013*t;
 v=mat2(cos(a),sin(a),-sin(a),cos(a))*v;
 v.x*=1.-(1.-enter)*.29*v.x;
 float cover=s(-.5,.21,1.94*enter-.927-v.x)*(1.-s(-.57,.41,1.96*leave-.85-v.x));
 float blur=4.*(sq(1.-enter)+sq(leave));
 vec2 tc=v*vec2(.813,sci?2.62:2.53)+.5;
 vec4 title=texture(card,tc,blur-.34);
 float glint=g((v.x-.47*t+.804)*9.);
 c*=1.-.53*texture(card,tc,3.44).a*cover;
 c=mix(c,title.rgb*(1.01+.375*glint),title.a*cover);
 vec2 qc=(v-vec2(0.,sci?.186:.19))*vec2(1.14,12.1)+.5;
 if(!sci)c*=1.-.54*g((v.y-.19)*23.)*g(v.x*2.85)*cover;
 vec4 small=texture(matte,qc,blur);
 c=mix(c,small.rgb,small.a*cover*s(.43,1.44,t));
 return c;
}
void main(){
 vec3 c;
 if(kind==0){
  c=orrery();
  float shift=s(8.12,9.16,t);
  vec3 m=texture(model,uv).rgb;
  c=mix(c,m,shift);
 }else c=formation();
 if(t<4.2)c=typography(c);
 c*=1.-dot(uv-.5,uv-.5)*(.84-.68*s(3.55,5.43,t));
 c+=(hash(gl_FragCoord.xy+t*403.)-.5)*.0071;
 result=vec4(c,1.);
}
