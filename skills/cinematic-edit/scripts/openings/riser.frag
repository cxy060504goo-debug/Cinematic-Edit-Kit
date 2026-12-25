#version 330
in vec3 w;
in vec2 tex;
in float level;
flat in vec3 tile;
uniform sampler2D footage;
uniform float t;
out vec4 frag;
float sq(float a){return a*a;}
void main(){
 vec3 src=texture(footage,tex).rgb;
 float gray=dot(src,vec3(.25,.67,.08));
 vec3 n=normalize(cross(dFdx(w),dFdy(w)));
 vec2 pos=tile.xy;
 float top=abs(n.z);
 float ripple=sin(pos.x*3.-pos.y*2.+t*3.);
 vec3 steel=vec3(.049,.073,.109)+.25*vec3(.34,.48,.63)*smoothstep(-.02,.36,w.z);
 steel+=vec3(.6,.7,.81)*exp(-sq(11.*(dot(n,normalize(vec3(.23,-.29,.89)))-.72)));
 float wipe=smoothstep(2.55,4.88,t+.13*pos.x);
 float lane=pos.x*.82-pos.y*.73+.31*cos(t*1.51);
 float trace=exp(-sq((lane-.97)*29.))+exp(-sq((lane+1.04)*22.));
 float streak=exp(-sq((lane-1.38*t+2.85)*8.));
 float light=exp(-sq((pos.y+.9*sin(.78*t)-.28*pos.x)*2.));
 vec3 slate=vec3(.093,.151,.23)*(.51+gray)+gray*gray*vec3(.46,.644,.82);
 vec3 deck=mix(slate,src,.23)+.068*light;
 float glow=smoothstep(.572,.755,tile.z)+trace+streak;
 vec3 red=vec3(1.,.141,.035);
 float rim=smoothstep(.12,.86,top)*(1.-smoothstep(.85,1.,top));
 vec3 c=mix(steel,deck,top*top)+vec3(.29,.43,.59)*rim;
 float lightbox=exp(-sq((w.x*.22+w.y-.34*sin(t*2.2))*3.));
 c+=vec3(.173,.276,.437)*lightbox*(.37+rim+.18*top);
 c+=red*(.4+.69*light)*glow;
 c+=vec3(.97,.51,.157)*pow(max(0.,streak),4.)*.6;
 c*=.66+.44*smoothstep(.0,.4,w.z)+.13*ripple;
 frag=vec4(mix(c,src,wipe),1.);
}
