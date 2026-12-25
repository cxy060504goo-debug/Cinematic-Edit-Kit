#version 330
in vec3 position,cell;
uniform mat4 vp;
uniform float t;
out vec3 w;
out vec2 tex;
out float level;
flat out vec3 tile;
void main(){
 vec3 a=position;
 float x=cell.x,y=cell.y;
 float pulse=sin(y*6.+x*2.-t*5.);
 float lock=smoothstep(2.26,4.62,t+.16*x);
 float h=cell.z*.94+.172*pulse+.093*cos(8.*x+t*3.);
 a.z=position.z<0.?-.48:mix(h+position.z-cell.z,0.,lock);
 a.xy=mix(a.xy,cell.xy+(a.xy-cell.xy)*1.187,lock);
 w=a;
 tex=vec2(a.x/6.564,-a.y/3.69225)+.5;
 tile=cell;level=position.z;
 gl_Position=vp*vec4(a,1.);
 gl_Position.y=-gl_Position.y;
 gl_Position.xy*=1.+(1.-smoothstep(2.85,4.985,t))*(1.235-.107*t);
}
