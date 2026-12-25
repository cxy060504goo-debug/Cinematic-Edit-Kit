#version 330
in vec3 position, normal;
in float material;
uniform mat4 vp,pose;
out vec3 w,n,p;
flat out int k;
void main(){
 vec4 a=pose*vec4(position,1.);
 w=a.xyz;
 p=position;
 n=mat3(pose)*normal;
 k=int(material+.5);
 gl_Position=vp*a;
 gl_Position.y=-gl_Position.y;
}
