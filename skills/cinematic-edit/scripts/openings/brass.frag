#version 330
in vec3 w,n,p;
flat in int k;
uniform vec3 camera;
uniform float t;
out vec4 frag;
float hash(vec2 a){vec3 v=fract(a.xyx*vec3(.1031,.103,.0973));v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);}
float soft(vec3 x,vec3 dir,float size){
 float q=clamp(dot(x,normalize(dir)),0.,1.);
 return pow(q,size);
}
float sq(float a){return a*a;}
void main(){
 vec3 v=normalize(camera-w),b=normalize(n);
 if(dot(v,b)<0.)b=-b;
 vec3 r=reflect(-v,b);
 vec3 sun=normalize(-w);
 float rim=pow(1.-max(0.,dot(b,v)),3.);
 float grain=hash(floor(vec2(length(p.xy)*1361.+p.z*2291.,atan(p.y,p.x)*325.)))-.5;
 float fine=hash(floor(p.xy*1444.+p.z*760.))-.5;
 float mill=1.+.106*grain+.128*fine;
 vec3 gold=vec3(.91,.52,.191),ice=vec3(.49,.699,1.);
 vec3 metal=k==0?vec3(.145,.169,.218):k==1?gold:k==2?vec3(.52,.588,.668):k==4?vec3(.026,.03,.042):vec3(.99,.85,.58);
 vec3 key=normalize(vec3(-.68,.68,.64));
 float ao=.65+.35*smoothstep(-.1,.144,p.z);
 vec3 br=vec3(.044,.049,.063)+.25*pow(max(dot(b,key),0.),3.)*vec3(1.,.904,.73);
 br+=vec3(2.72,1.21,.38)*max(dot(sun,b),0.)/(1.+.116*dot(w,w));
 br+=ice*.38*max(0.,dot(b,normalize(vec3(-.56,-.29,.85))));
 float window=exp(-sq((r.x+.338+.19*sin(t*.72)+.032*w.y)*11.))*smoothstep(.24,.79,r.z);
 float edge=exp(-sq((r.y+.311+.044*w.x)*34.))*max(r.z,0.);
 vec3 reflection=vec3(1.,.847,.691)*(2.9*window+4.21*soft(r,key,161.)+1.61*soft(r,key,12.));
 reflection+=vec3(.396,.63,1.)*(2.5*edge+1.64*soft(r,vec3(.94,-.21,.07),14.)+.16);
 reflection+=vec3(1.,.41,.088)*(5.9*soft(r,sun,24.)+1.93*soft(r,sun,5.));
 reflection+=vec3(1.,.76,.39)*exp(-sq((r.y-.48)*11.))*smoothstep(-.4,.5,r.x)*2.2;
 vec3 c=metal*(br+.69*reflection)*ao*mill+rim*vec3(.31,.32,.37)*.51;
 if(k==3)c=vec3(1.92,.529,.063)*(.97+.26*sin(7.*atan(p.y,p.x)+t));
 if(k==5)c+=vec3(.726,.54,.29);
 float an=atan(w.y,w.x);
 float bevel=1.-abs(normalize(n).z);
 float hot=exp(-sq(6.*sin(an-.14*t+.37*w.z)))+.58*exp(-sq(9.*cos(an+.072*t)));
 float tooth=smoothstep(.66,.86,cos(19.*an+1.63*w.z));
 vec3 hotrim=vec3(.79,.55,.242)*pow(max(0.,hot),2.)*(bevel+.16)*(1.75+.42*tooth);
 c*=.27+.77*(.56+.44*cos(an*3.+w.z*1.47))+.41*hot;
 c+=hotrim+vec3(.187,.327,.597)*bevel*exp(-sq(8.*sin(an+1.16)));
 c*=.84+.21*exp(-abs(w.z)*.37);
 frag=vec4(pow(1.-exp(-max(c,vec3(0.))*1.26),vec3(.765)),dot(camera,w)>0.?1.:.52);
}
