#version 330
// Fullscreen compositor. Normalised image coordinates, origin at top left.
in vec2 uv;
out vec4 outColor;
uniform float t;
uniform int chapter;
uniform sampler2D live, hero, heading, caption;
const float aspect=1.77777778;
const vec2 ar=vec2(aspect,1.);
const vec3 amber=vec3(1.,.468,.16),ice=vec3(.28,.63,1.);
float sat(float v){return clamp(v,0.,1.);}
float S(float start,float end,float x){return smoothstep(start,end,x);}
float q(float x){return x*x;}
float gauss(float x){return exp(-x*x);}
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
float hash(vec2 a){vec3 v=fract(a.xyx*vec3(.1031,.103,.0973));v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);}
float noise(vec2 p){
    vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1)),f.x),f.y);
}
float gate(vec2 v){return 1.-step(.5,max(abs(v.x-.5),abs(v.y-.5)));}
vec4 layer(sampler2D tex,vec2 c,float diff) {
    vec4 a=texture(tex,c,diff);
    return a*gate(c);
}
// Ray / rotated plane intersection with finite focal distance.
vec2 project(vec2 p,float yaw,float pitch,float roll,float size){
    vec3 ex=vec3(cos(yaw),0.,-sin(yaw));
    vec3 ey=vec3(sin(yaw)*sin(pitch),cos(pitch),cos(yaw)*sin(pitch));
    vec3 normal=cross(ex,ey);
    vec3 ray=vec3(p,2.3);
    vec3 hit=ray*(2.3*normal.z/max(.14,dot(ray,normal)))-vec3(0,0,2.3);
    return rot(roll)*vec2(dot(hit,ex),dot(hit,ey))/size;
}
vec3 scatter(vec2 v,vec3 tint,float amount){
    float d=length(v);
    return tint*amount*(.32*exp(-d*5.)+.25*exp(-d*18.)+.55*exp(-d*72.)
        +(.085*exp(-abs(v.y)*128.)+.19*exp(-abs(v.y)*660.))*exp(-abs(v.x)*3.));
}
vec3 solar(){
    float open=S(0.,1.92,t), slide=S(2.82,5.10,t),fly=S(3.13,5.42,t);
    float end=S(4.5,5.7,t);
    vec2 center=mix(vec2(.88-.122*open,.56-.064*open),vec2(.46,.564),slide);
    vec2 p=(uv-center)*ar;
    float yaw=(-.81+.42*open+.037*t)*(1.-slide);
    float pitch=(.27-.18*open)*(1.-slide);
    float dim=1.81+.99*(1.-open)+.046*t+3.7*q(fly);
    vec2 disk=project(p,yaw,pitch,.85-.71*open-.15*t-1.24*fly,dim);
    float r=length(disk);
    // A second barrel behind the retaining ring, visible at glancing angles.
    vec2 deep=project(p+vec2(.146*sin(yaw),-.106*sin(pitch)),yaw,pitch,.15*t,dim*.976);
    float rear=length(deep);
    float z=1.+.52*(1.-slide)+.065*fly;
    vec2 coord=(uv-center)/z+mix(vec2(.492,.604),center,slide);
    vec3 sun=texture(live,coord).rgb;
    vec3 glow=texture(live,coord,5.).rgb;
    sun=pow(sun,vec3(1.06,.865,1.11))*vec3(.965,1.07,.89);
    sun+=glow*glow*vec3(.056,.107,.096);
    vec3 bg=vec3(.008,.013,.022)+vec3(.07,.136,.234)*gauss(length(p+vec2(.95,.73))*.98);
    bg+=amber*.095*gauss(length(p+vec2(.35,-.32))*1.5);
    vec4 housing=layer(hero,.5+disk,.14+1.4*S(3.58,4.5,t));
    float light=gauss((disk.x+.19-.038*t)*8.)*gauss((disk.y+.19)*5.);
    vec3 metal=housing.rgb*(.68+.28*light);
    metal+=vec3(.86,.49,.21)*light*housing.rgb*.6;
    float inside=1.-S(.23,.235,r);
    vec3 wall=vec3(.038,.016,.009)+vec3(.18,.057,.012)*pow(.5+.5*cos(1230.*rear),2.);
    sun=mix(sun,wall,S(.229,.232,rear));
    vec3 c=mix(bg,sun,inside);
    c=mix(c,metal,housing.a);
    c+=amber*.32*exp(-abs(r-.233)*66.)*(1.-end)*(.41+glow.g);
    c+=scatter(p-vec2(-.307,-.227)*dim/1.8,vec3(1.,.73,.51),(.4+.38*gauss((t-2.55)*2.))*(1.-fly));
    c*=1.-.84*(1.-S(.326,.574,uv.x))*(1.-slide);
    float flash=gauss((t-3.84)*3.5);
    c+=scatter((coord-vec2(.448,.654))*ar,amber,.27+.41*flash);
    return c;
}
vec3 abyss(){
    float open=S(-.34,2.20,t), turn=S(2.72,5.64,t), release=S(3.61,5.93,t);
#ifdef PELAGIC
    vec2 center=mix(vec2(.699-.021*open,.411+.028*open),vec2(.48,.52),turn);
#else
    vec2 center=mix(vec2(.722-.05*open,.438+.021*open),vec2(.48,.52),turn);
#endif
    vec2 p=(uv-center)*ar;
    vec2 k=mix(vec2(.433,.564),center,turn);
#ifdef PELAGIC
    vec2 co=(uv-center)/mix(1.246+.072*open,1.,turn)+k;
#else
    vec2 co=(uv-center)/mix(1.349+.052*open,1.,turn)+k;
#endif
#ifdef PELAGIC
    vec3 feed=pow(texture(live,co).rgb,vec3(.94,1.049,1.145))*vec3(1.06,1.21,1.12);
#else
    vec3 feed=pow(texture(live,co).rgb,vec3(.91,1.045,1.1))*vec3(1.06,1.21,1.12);
#endif
    feed+=max(vec3(0.),texture(live,co).rgb-texture(live,co,1.7).rgb)*.55;
    float vign=gauss(length(p)*2.23);
    vec3 teal=vec3(.009,.048,.079)+vec3(.013,.131,.186)*gauss(length(p+vec2(.24,.54))*1.31);
    vec3 c=mix(teal,feed,max(turn,vign));
    vec2 origin=(uv-vec2(.56,-.78))*ar;
    float beam=atan(origin.x,origin.y);
    float shafts=noise(vec2(17.*beam+t*.16,1.))+noise(vec2(50.*beam+.1*t,.9));
    c+=vec3(.015,.088,.107)*shafts*exp(-2.4*uv.y)*gauss(beam*2.)*(1.-.8*turn);
    float dim=1.22+.21*q(1.-open)+.055*t+1.47*q(turn);
    vec2 a=project(p+vec2(.021,.028),-.48+.28*open,.16*sin(1.21*t),.78-.268*t-.75*turn,dim);
    a+=.011*vec2(sin(a.y*12.+t*1.27),cos(a.x*13.+t*1.12));
    vec2 h=a+vec2(.437,.507);
    vec4 lace=layer(hero,h,.08+.74*(1.-open)+2.5*turn);
    vec4 soft=layer(hero,h,4.5);
    float edge=1.-S(.43,.5,max(abs(h.x-.5),abs(h.y-.5)));
    lace.a*=edge;
    soft.a*=edge;
#ifdef PELAGIC
    float rim=.44+.67*gauss((a.y+.23-.09*t)*5.); rim+=.32*gauss((a.y+.32-.147*t+a.x*.52)*25.);
#else
    float rim=.46+.58*gauss((a.y+.23-.09*t)*5.);
#endif
    c=mix(c,lace.rgb*rim*vec3(.87,.99,1.07),lace.a*(1.-release));
#ifdef PELAGIC
    c+=soft.rgb*soft.a*.44*(1.-release); c+=vec3(.062,.19,.245)*gauss((length(a)-.335)*17.)*(1.-release)*(.38+.52*soft.a);
#else
    c+=soft.rgb*soft.a*.35*(1.-release);
#endif
    vec2 near=project(p+vec2(.23,-.18),.73,.14,-2.46-.182*t,2.18+2.55*turn);
    vec4 silk=layer(hero,.5+near,2.65+1.45*turn);
    silk.a*=1.-S(.33,.49,max(abs(near.x),abs(near.y)));
    c=mix(c,silk.rgb*vec3(.25,.45,.5),silk.a*.76*(1.-release));
    c+=scatter(p+vec2(.37-.047*t,.248),vec3(.31,.86,1.),.3*(1.-turn));
    c+=scatter(p,vec3(1.,.297,.052),.22*(1.-.74*turn));
    c*=1.-.72*(1.-S(.28,.54,uv.x))*(1.-turn);
    // Keep the original NOAA bug fixed to the frame as the camera exits.
    float corner=(1.-S(.208,.309,uv.x))*(1.-S(.114,.245,uv.y))*S(2.96,3.91,t);
    c=mix(c,mix(teal,texture(live,uv).rgb,S(4.4,5.58,t)),corner);
    return c;
}
vec3 cyclone(){
    float start=S(-.12,1.96,t), shift=S(2.48,5.48,t);
    vec2 eye=mix(vec2(.525,.65),vec2(.578-.0227*t,.479+.0128*t),smoothstep(2.2,4.15,t));
    vec2 p=(uv-eye)*ar;
    vec3 surf=texture(hero,uv).rgb;
    vec2 v=(uv-.5)/(1.+.28*(1.-shift))+.5;
    vec3 iss=texture(live,v).rgb;
    iss+=.62*(iss-texture(live,v,2.).rgb);
    iss=pow(max(iss,vec3(0.)),vec3(1.14,1.08,1.03))*vec3(1.13,1.18,1.2);
    vec3 top=vec3(.008,.018,.04)+vec3(.067,.12,.205)*q(uv.y+.1);
    float horizon=.491-.121*shift+.025*(uv.x-.5);
    float air=S(horizon-.19,horizon+.14,uv.y);
    float fog=noise(uv*15.+vec2(.26*t,0.))+.45*noise(uv*38.-.1*t)+.2*noise(uv*78.);
    float haze=gauss((uv.y-horizon-.025)*6.)*fog;
    vec3 cloud=mix(top,surf,air*.94)+vec3(.12,.155,.21)*haze;
    cloud+=vec3(.05,.073,.094)*fog*air;
    cloud+=vec3(.48,.29,.173)*gauss((uv.y-horizon)*17.)*gauss((uv.x-.22)*3.7);
    cloud+=scatter((uv-vec2(.23+.043*t,horizon))*ar,vec3(1.,.643,.32),.55*(1.-shift));
    float d=length(p*vec2(.85,1.35));
    float front=1.-S(-.26,.17,d-1.59*S(3.31,5.67,t)+.31+.16*(noise(p*7.+t*.24)-.5));
    float shimmer=gauss((t-4.04)*3.);
    vec3 c=mix(cloud,iss,front);
    float rim=length(p*vec2(.82,1.43))+.014*sin(3.*atan(p.y,p.x)+t*.46);
    float echo=exp(-abs(rim-.448-.023*(t-4.7))*316.)+.47*exp(-abs(rim-.521-.04*(t-4.7))*416.);
    float trace=gauss((t-5.13)*1.33)*gauss((p.x+.34*cos(t*1.84))*2.89);
    c+=vec3(.71,.417,.182)*trace*echo;
    c+=scatter((uv-vec2(.227,.17))*ar,vec3(.51,.74,1.),.21*S(4.7,6.25,t));
    c+=scatter(p,vec3(.58,.74,1),.118*shimmer);
    c+=vec3(.059,.074,.088)*shimmer*gauss(d*2.2);
    return c;
}
vec3 lettering(vec3 c){
    float show=S(.08,1.16,t),fly=S(2.85,4.02,t);
    vec2 center=chapter==2?vec2(.5,.254):vec2(.261,.463);
    if(chapter==1)center=vec2(.29,.463);
    vec2 p=(uv-center)*ar;
    p+=vec2(chapter==2?0.:.34*fly,.064*fly-.028*(1.-show));
    float w=(chapter==2?.724:.641)*(.945+.033*t+.28*q(1.-show)+.56*q(fly));
    vec2 a=project(p,(chapter==2?.04:.12)*(1.-t*.25)+.35*(1.-show),-.037,.0,w);
    float wipe=S(0.,.29,t)*S(-.57,.17,1.5*show-.68-a.x)*(1.-S(-.48,.46,1.85*fly-.86-a.x));
    float defocus=4.5*(q(1.-show)+q(fly));
    vec2 tc=vec2(a.x*.846,a.y*2.85)+.5;
    vec4 title=layer(heading,tc,defocus-.18);
    vec4 soft=layer(heading,tc,defocus+4.6);
    vec2 sub=vec2(a.x*1.36,(a.y-.202)*16.9)+.5;
    vec4 small=layer(caption,sub,defocus);
    vec3 tint=chapter==0?vec3(1.,.747,.416):chapter==1?vec3(.72,.977,1.):vec3(.904,.933,1.);
    float glint=gauss((a.x-.56*t+1.02)*8.5);
    c*=1.-.49*soft.a*wipe;
    c=mix(c,title.rgb*(.976+.186*glint)+tint*.081*glint,title.a*wipe);
    c+=.147*tint*soft.a*glint*wipe;
    c=mix(c,tint,small.a*wipe*S(.68,1.65,t)*(1.-fly));
    return c;
}
void main(){
    vec3 c=chapter==0?solar():chapter==1?abyss():cyclone();
    if(t<4.1)c=lettering(c);
    vec2 v=uv-.5;
    c*=1.-dot(v,v)*(.8-.56*S(3.,5.38,t));
    c*=.76+.24*S(.0,.6,t);
    c+=(hash(gl_FragCoord.xy+fract(t)*100.)-.5)*.009;
    outColor=vec4(c,1.);
}
