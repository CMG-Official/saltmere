// Shared shader code: how everything in the world is lit. One material draws the whole city; people, land and sea use the same lighting.
import * as THREE from 'three';
export const FOGL = 12;                                    // lamps that light up the fog
export const U = {                                         // every shader reads these same values
  uTime: { value: 0 }, uCam: { value: new THREE.Vector3() }, uWet: { value: 1 }, uNight: { value: 1 }, uSun: { value: new THREE.Vector3(0, 1, 0) }, uSunC: { value: new THREE.Color() }, uSkyT: { value: new THREE.Color() }, uSkyH: { value: new THREE.Color() }, uGnd: { value: new THREE.Color() },
  uFog: { value: new THREE.Vector4(.012, 40, 0, 0) }, uFogC: { value: new THREE.Color() }, uFL: { value: Array.from({ length: FOGL }, () => new THREE.Vector4()) }, uFC: { value: Array.from({ length: FOGL }, () => new THREE.Vector4()) },
  uKeyM: { value: new THREE.Matrix4() }, uKeyP: { value: new THREE.Vector4() }, uKeyC: { value: new THREE.Color() }, tShadow: { value: null }, tL: { value: null }, tG: { value: null }, uGO: { value: new THREE.Vector4() },
  tMat: { value: null }, tCol: { value: null }, tNrm: { value: null }, tN: { value: null }, uSig: { value: 0 }, uWarm: { value: new THREE.Color() }, uRain: { value: 0 }, uSnow: { value: 0 },
};
export const HEAD = /* glsl */`precision highp float; precision highp int; precision highp sampler2DArray; precision highp sampler2DShadow;
uniform float uTime,uWet,uNight,uSig,uRain,uSnow; uniform vec3 uCam,uSun,uSunC,uSkyT,uSkyH,uGnd,uFogC,uKeyC,uWarm; uniform vec4 uFog,uKeyP,uGO; uniform vec4 uFL[${FOGL}]; uniform vec4 uFC[${FOGL}]; uniform mat4 uKeyM; uniform sampler2DShadow tShadow; uniform sampler2D tL,tG,tMat,tN; uniform sampler2DArray tCol,tNrm;
float sat(float x){ return clamp(x,0.,1.); } float hash(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
/* light that fog scatters toward the eye along a ray, for a lamp at l: exact for thin fog */
float glow(vec3 o,vec3 d,float t,vec3 l){ vec3 q=o-l; float b=dot(q,d), h=sqrt(max(dot(q,q)-b*b,.02)); return (atan((t+b)/h)-atan(b/h))/h; }
vec3 lampFog(vec3 o,vec3 d,float t,int n){ vec3 s=vec3(0.); for(int i=0;i<n;i++){ vec4 l=uFL[i]; if(l.w<=0.) break; float g=glow(o,d,t,l.xyz); vec3 v=l.xyz-o; float far=length(v); g*=exp(-uFog.x*far*.55); g*=.55+.75*pow(sat(dot(normalize(v),d)),6.); s+=uFC[i].rgb*g; } return s*uFog.x; }
float fogDepth(vec3 o,vec3 d,float t){ float k=uFog.y, y=max(o.y-4.,0.), e=d.y*t/k; float f=abs(e)<.001?1.:(1.-exp(-e))/e; return uFog.x*exp(-y/k)*t*f; }
vec3 sky(vec3 d){ float u=max(d.y,0.); vec3 c=mix(uSkyH,uSkyT,pow(u,.42)); float m=max(dot(d,uSun),0.); c+=uWarm*exp(-u*4.)*(.10+m*m*.9); c+=uSunC*(pow(m,900.)*18.+pow(m,40.)*.12+pow(m,6.)*.05); return c; }
vec3 env(vec3 p,vec3 d,int n){ float T=exp(-fogDepth(p,d,260.)*(d.y>.0?1.:1.4)); return mix(uFogC,sky(d),T)+lampFog(p,d,140.,n); }
float ggx(float nh,float r){ float a=r*r; a*=a; float d=nh*nh*(a-1.)+1.; return a/(3.14159*d*d+1e-5); }
vec3 brdf(vec3 n,vec3 v,vec3 l,vec3 alb,vec3 f0,float r){ vec3 h=normalize(v+l); float nl=max(dot(n,l),0.), nh=max(dot(n,h),0.), vh=max(dot(v,h),0.), nv=max(dot(n,v),.03); vec3 F=f0+(1.-f0)*pow(1.-vh,5.); float k=(r+1.)*(r+1.)*.125, g=.25/((nl*(1.-k)+k)*(nv*(1.-k)+k)); return (alb/3.14159*(1.-F)+F*min(ggx(nh,r),160.)*g)*nl; }
float shadow(vec3 p,vec3 n,float soft){ vec4 q=uKeyM*vec4(p+n*.05,1.); if(q.w<=0.) return 0.; vec3 s=q.xyz/q.w; vec2 e=abs(s.xy); if(max(e.x,e.y)>1.||s.z>1.) return uKeyP.w>.5?0.:1.; s=s*.5+.5; s.z-=uKeyP.w>.5?.00012:.0006; if(soft<.5) return texture(tShadow,s); float a=0.; vec2 px=vec2(1./2048.)*1.4; a+=texture(tShadow,s+vec3(-.6,-1.3,0.)*vec3(px,0.)); a+=texture(tShadow,s+vec3(1.3,-.6,0.)*vec3(px,0.)); a+=texture(tShadow,s+vec3(.6,1.3,0.)*vec3(px,0.)); a+=texture(tShadow,s+vec3(-1.3,.6,0.)*vec3(px,0.)); return a*.25; }
vec3 keyAt(vec3 p,out vec3 l){ if(uKeyP.w>.5){ vec3 v=uKeyP.xyz-p; float d2=dot(v,v); l=v/sqrt(d2); vec4 q=uKeyM*vec4(p,1.); vec2 e=q.xy/max(q.w,.01); return uKeyC/(d2+2.)*(q.w>0.?1.-smoothstep(.55,1.,length(e)):0.); } l=uKeyP.xyz; return uKeyC; }
vec3 lit(vec3 p,vec3 n,vec3 v,vec3 alb,vec3 f0,float r,float ao,float thin){
  vec3 kl; vec3 kc=keyAt(p,kl); float sh=shadow(p,n,1.); vec3 c=kc*sh*(brdf(n,v,kl,alb,f0,r)+thin*alb*(.12+.5*pow(max(dot(-v,kl),0.),3.)));
  c+=alb*mix(uGnd,uSkyT*1.1+uSkyH*.6,n.y*.5+.5)*ao*mix(1.7,1.,uNight);
  vec2 g=(p.xz-uGO.xy)/uGO.z; if(g.x>0.&&g.y>0.&&g.x<48.&&g.y<48.){ ivec2 k=ivec2(g); for(int s=0;s<2;s++){ vec4 ids=texelFetch(tG,ivec2(k.x+s*48,k.y),0)*255.; for(int i=0;i<4;i++){ int id=int(ids[i]+.5); if(id==0) return c; vec4 a=texelFetch(tL,ivec2(id,0),0), b=texelFetch(tL,ivec2(id,1),0), d=texelFetch(tL,ivec2(id,2),0); vec3 L=a.xyz-p; float d2=dot(L,L), f=sat(1.-d2/(a.w*a.w)); if(f<=0.) continue; L/=sqrt(d2); float cone=d.w<-.5?1.:smoothstep(d.w,mix(d.w,1.,.6),dot(-L,d.xyz)); c+=b.rgb*(f*f*cone/(d2+.35))*(brdf(n,v,L,alb,f0,max(r,.06))+thin*alb*.10); } } }
  return c; }
vec2 oct(vec3 n){ n/=abs(n.x)+abs(n.y)+abs(n.z); if(n.y<0.) n.xz=(1.-abs(n.zx))*vec2(n.x<0.?-1.:1.,n.z<0.?-1.:1.); return n.xz*.5+.5; }
/* rain on flat ground: x = damp, y = standing water */
vec2 water(vec3 p){ float a=texture(tN,p.xz*.0171).r, b=texture(tN,p.xz*.0713+.37).g, c=texture(tN,p.xz*.31).b; float h=a*.62+b*.28+c*.1; return vec2(uWet*smoothstep(.75,.35,b*.6+c*.4+.1),smoothstep(.60-.20*uWet,.655-.18*uWet,h)*step(.02,uWet)); }
`;
const VERT = /* glsl */`
#ifndef USE_SKINNING
in vec4 aP; in vec2 aU; in vec3 aN;
#else
in vec2 uv1; 
#endif
#ifdef USE_INSTANCING
in vec4 iData;
#else
uniform vec4 iData;
#endif
#include <skinning_pars_vertex>
uniform vec3 uWheel; out vec3 vP,vN; out vec2 vU; flat out vec4 vA,vB,vC; flat out vec4 vI; flat out float vWorld; flat out float vOff;
void main(){
  #ifdef USE_SKINNING
   vec3 p=position,n=normal; int id=int(uv1.x*128.); vU=uv;
   #include <skinbase_vertex>
   mat4 sm=skinWeight.x*boneMatX+skinWeight.y*boneMatY+skinWeight.z*boneMatZ+skinWeight.w*boneMatW; sm=bindMatrixInverse*sm*bindMatrix; p=(sm*vec4(p,1.)).xyz; n=mat3(sm)*n;
  #else
   vec3 p=aP.xyz/32767.,n=aN; int id=int(aP.w+.5); vU=aU/256.;
  #endif
  vA=texelFetch(tMat,ivec2(id,0),0); vB=texelFetch(tMat,ivec2(id,1),0); vC=texelFetch(tMat,ivec2(id,2),0); vWorld=texelFetch(tMat,ivec2(id,3),0).x; vOff=texelFetch(tMat,ivec2(id,3),0).z; vI=iData;
  if(uWheel.z>0.&&texelFetch(tMat,ivec2(id,3),0).y>.5){ float wx=abs(p.x-uWheel.x)<abs(p.x-uWheel.y)?uWheel.x:uWheel.y; vec2 q=vec2(p.x-wx,p.y-uWheel.z); float a=-fract(iData.w)*6.28318; mat2 R=mat2(cos(a),sin(a),-sin(a),cos(a)); q=R*q; n.xy=R*n.xy; p.x=wx+q.x; p.y=uWheel.z+q.y; }
  vec4 w=vec4(p,1.);
  #ifdef USE_INSTANCING
   w=instanceMatrix*w; n=mat3(instanceMatrix)*n;
  #endif
  w=modelMatrix*w; n=mat3(modelMatrix)*n;
  #ifdef SWAY
   if(vC.w>5.5&&vC.w<6.5){ float t=uTime*1.3+w.x*.35+w.z*.3; w.xz+=vec2(sin(t),cos(t*.83))*.035*min(1.,max(p.y,0.)*400.); }
  #endif
  vP=w.xyz; vN=n; gl_Position=projectionMatrix*viewMatrix*w; }`;
const FRAG = /* glsl */`
in vec3 vP,vN; in vec2 vU; flat in vec4 vA,vB,vC; flat in vec4 vI; flat in float vWorld; flat in float vOff; layout(location=1) out vec4 gN; uniform vec3 uCloth[3];
#ifndef GLASS
void main(){
  float kind=vC.w; vec3 n=normalize(vN), V=uCam-vP; float dist=length(V); V/=dist; if(!gl_FrontFacing) n=-n; vec3 alb=vA.rgb; float r=vB.x, metal=vB.y; vec2 uv=vWorld>.5?vP.xz:vU; int L=int(vA.w); float wetR=0.; vec3 glowC=vC.rgb*mix(1.,uNight,vOff);
  if(L>=0){ vec3 q=vec3(uv/vB.z,float(L)); vec4 c=texture(tCol,q); alb*=c.rgb*1.05; if(dist<70.){ vec4 m=texture(tNrm,q); vec3 dp1=dFdx(vP),dp2=dFdy(vP); vec2 du1=dFdx(uv),du2=dFdy(uv); vec3 a=cross(dp2,n),b=cross(n,dp1); vec3 T=a*du1.x+b*du2.x,B=a*du1.y+b*du2.y; float im=inversesqrt(max(dot(T,T),dot(B,B))+1e-20); vec2 e=(m.xy*2.-1.)*vB.w*(1.-dist/70.); r*=m.b; n=normalize(n+(T*e.x+B*e.y)*im); } else r*=.85; float st=texture(tN,vP.xz*.021+vP.y*.013).g; alb*=.72+.5*st; }
  else if(kind<.5||kind==5.){ float d=smoothstep(.35,1.,texture(tN,vU*.11+vP.y*.03).b*.7+texture(tN,vU*.47).r*.3); if(kind==5.) alb=vI.rgb; alb=mix(alb,alb*.62+.008,d*.4*(kind==5.?.5:1.)); r+=d*.12; }
  if(kind==9.){ float w=smoothstep(.42,.62,texture(tN,vP.xz*.13).g*.7+texture(tN,vP.xz*.9).b*.35); alb=mix(vA.rgb*.9,alb*.35,w); }
  else if(kind==10.) alb=alb*uCloth[0]; else if(kind==11.) alb=alb*uCloth[1]; else if(kind==12.){ float s=texture(tN,vec2(vU.x*9.,vU.y*.6)).r; alb=uCloth[2]*(.65+.7*s); r=.74; } else if(kind==7.) alb*=.9+.2*texture(tN,vU*6.).r;
  else if(kind==13.) glowC=vec3(1.,.04,.02)*22.*step(.5,abs(vI.x-uSig)); else if(kind==14.) glowC=vec3(.05,1.,.45)*14.*(1.-step(.5,abs(vI.x-uSig)));
  else if(kind==15.) glowC=vec3(1.,.03,.02)*(vI.a>=2.?14.:vI.a>=1.?3.:.0); else if(kind==16.) glowC=vec3(1.,.9,.75)*(vI.a>=1.?26.:0.); else if(kind==1.||kind==2.||kind==3.){
    /* a room behind the glass: the eye's ray is followed into a small box */
    vec3 cell=floor(vP*vec3(.37,.31,.37)+n*2.+.02); float h=hash(cell+vI.xyz); bool on=kind>1.5&&h>.18*uNight*0.+(uNight>.5?.0:.75); glowC=vec3(0.);
    if(on&&dist<140.){ vec3 dp1=dFdx(vP),dp2=dFdy(vP); vec2 du1=dFdx(vU),du2=dFdy(vU); vec3 T=normalize(cross(dp2,n)*du1.x+cross(n,dp1)*du2.x); vec3 d=vec3(dot(-V,T)*.8,-V.y*.55,dot(-V,-n)*.5); vec3 o=vec3(vU,0.); vec3 t3=(step(vec3(0.),d)-o)/(d+1e-5); float t=min(t3.x,min(t3.y,t3.z)); vec3 q=o+d*t; vec3 wall=mix(vec3(.75,.6,.42),vec3(.5,.55,.5),fract(h*7.)); float lamp=.35+1.3*exp(-6.*length(q-vec3(.3+.4*fract(h*13.),.96,.5))); if(q.y>.985) lamp*=1.6; if(q.y<.02) wall*=.4; if(q.z>.97){ float s=step(.3,fract(q.x*2.+h))*step(q.y,.25+.35*fract(h*31.)); wall=mix(wall,vec3(.12,.09,.07),s); } float cur=step(abs(vU.x-.5),.24+.2*fract(h*5.)); vec3 cl=mix(vec3(.9,.5,.25),vec3(.7,.65,.6),fract(h*3.))*(.45+.12*sin(vU.x*70.)); glowC=mix(cl*.5,wall*lamp,cur)*(kind<2.5?vec3(1.,.6,.27):vec3(.6,.86,1.))*(1.1+2.4*fract(h*17.)); }
    else if(on) glowC=(kind<2.5?vec3(.9,.5,.22):vec3(.5,.75,.9))*(.5+1.2*fract(h*17.));
    glowC*=mix(.12,1.,uNight); }
  float nl=0., up=smoothstep(.75,.95,vN.y/length(vN));
  if(uWet>.01){ if(up>.01&&vWorld>.5||kind==9.){ vec2 w=water(vP); alb*=mix(1.,.45,w.x*up); r=mix(r,r*.5,w.x*up); alb=mix(alb,alb*.4,w.y); r=mix(r,.05,w.y); vec2 rp=(texture(tN,vP.xz*.35+uTime*.013).xy+texture(tN,vP.xz*.52-uTime*.017).yx-1.)*(.012+.05*uRain); n=normalize(mix(n,vec3(rp.x,1.,rp.y),w.y)); wetR=max(w.y,w.x*.34*(1.-r))*up; } else { alb*=1.-.4*uWet*step(-.5,float(L)); r*=1.-.32*uWet; } }
  if(uSnow>.01&&vWorld<2.) { float s=smoothstep(.55,.85,vN.y/length(vN))*uSnow; alb=mix(alb,vec3(.8,.84,.9),s); r=mix(r,.8,s); }
  r=clamp(r,.045,1.); vec3 f0=mix(vec3(.04),alb,metal); vec3 dif=alb*(1.-metal); if(kind==6.){ n=normalize(n+vec3(0.,.4,0.)); f0=vec3(.012); r=.85; }
  vec3 c=lit(vP,n,V,dif,f0,r,1.,kind==6.?1.:0.); if(r<.42&&wetR<.05){ float f=pow(1.-max(dot(n,V),0.),5.); vec3 F=f0+(max(vec3(1.-r),f0)-f0)*f; c+=env(vP,reflect(-V,n),3)*F*(1.-r)*1.1; }
  c+=glowC; pc_fragColor=vec4(min(c,vec3(90.)),1.); gN=vec4(oct(n),r,wetR); }
#else
void main(){ vec3 n=normalize(vN), V=normalize(uCam-vP); if(dot(n,V)<0.) n=-n; float f=.04+.96*pow(1.-max(dot(n,V),0.),5.); vec3 c=env(vP,reflect(-V,n),5)*f; pc_fragColor=vec4(c,f*.9+.04); gN=vec4(0.); }
#endif`;
const glsl = (v, f, o = {}) => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: HEAD.replace(/precision highp int;/, 'precision highp int;') + v, fragmentShader: HEAD + 'layout(location=0) out highp vec4 pc_fragColor;\n' + f, uniforms: { ...U, ...(o.uniforms || {}) }, side: THREE.DoubleSide, defines: o.defines || {}, transparent: !!o.blend, depthWrite: !o.blend, ...(o.blend ? { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor } : {}) });
export { glsl };
const CL = () => ({ uCloth: { value: [new THREE.Color(1, 1, 1), new THREE.Color(1, 1, 1), new THREE.Color(.03, .02, .014)] }, uWheel: { value: new THREE.Vector3() }, iData: { value: new THREE.Vector4() } });
export const solid = (defines = {}) => glsl(VERT, FRAG, { defines, uniforms: CL() });
export const glass = () => glsl(VERT, FRAG, { defines: { GLASS: 1 }, uniforms: CL(), blend: true });
// depth only, for the shadow picture. Leaves keep their sway so shadows match.
export const caster = () => glsl(VERT, 'void main(){ pc_fragColor=vec4(1.); }', { uniforms: CL() });
export const LAND_V = /* glsl */`uniform highp sampler2D tH; in vec3 iC; out vec3 vP; void main(){ vec3 p=position; vec2 g=iC.xy+p.xz*iC.z; ivec2 k=clamp(ivec2(g+.5),ivec2(0),ivec2(1024)); float h=texelFetch(tH,k,0).r; vP=vec3(float(k.x)*6.-3072.,h-p.y*iC.z*1.6,3072.-float(k.y)*6.); gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.); }`;
export const LAND_F = /* glsl */`uniform sampler2D tLand; in vec3 vP; layout(location=1) out vec4 gN;
vec3 tx(int l,float s){ return texture(tCol,vec3(vP.xz/s,float(l))).rgb; }
void main(){ vec3 V=uCam-vP; float dist=length(V); V/=dist; vec4 a=texture(tLand,vec2(vP.x+3072.,3072.-vP.z)/6144.*(1024./1025.)+.5/1025.); vec3 n; n.xz=a.xy*2.-1.; n.y=sqrt(max(.02,1.-dot(n.xz,n.xz))); float w1=texture(tN,vP.xz*.0043).r-.5, w2=texture(tN,vP.xz*.031).g-.5, w3=texture(tN,vP.xz*.23).b-.5, wob=w1+w2*.6;
  vec3 g=tx(14,3.)*vec3(.62,.72,.42)*(1.+w1), c=mix(g,tx(15,4.)*vec3(.7,.72,.55),smoothstep(.12,.5,a.w+wob*.4)); vec3 sd=tx(17,5.); c=mix(c,sd*vec3(1.,.72,.5),smoothstep(.3,.6,a.z+wob*.5)); c=mix(sd,c,smoothstep(1.7,2.9,vP.y+wob*2.));
  float st=smoothstep(.86,.70,n.y+wob*.25); if(st>.01){ vec3 b=abs(n); b/=b.x+b.y+b.z; vec3 k=texture(tCol,vec3(vP.xy/16.,16.)).rgb*b.z+texture(tCol,vec3(vP.zy/16.,16.)).rgb*b.x+tx(16,16.)*b.y; vec3 k2=texture(tCol,vec3(vP.yx/71.,16.)).rgb*b.z+texture(tCol,vec3(vP.yz/71.,16.)).rgb*b.x+tx(16,71.)*b.y; k=mix(k,k2,.35+.4*sat(dist/500.)); k*=.75+.6*texture(tN,vec2(vP.x+vP.z,vP.y*3.)*.0031).r; c=mix(c,k*mix(vec3(.62,.64,.68),vec3(1.05,.62,.4),a.z),st); }
  float sn=smoothstep(235.,330.,vP.y+wob*160.)*smoothstep(.56,.74,n.y+wob*.3)*(1.-a.z); sn=max(sn,uSnow*smoothstep(.6,.8,n.y)*(1.-a.z)*.95); c=mix(c,vec3(.80,.83,.88),sn); c*=.8+.5*texture(tN,vP.xz*.0021).g; n=normalize(n+vec3(w3+w2*.5,0.,texture(tN,vP.zx*.21).r-.5)*.45*(1.-sn*.7)); float r=.95; c*=1.-.35*uWet;
  vec3 o=lit(vP,n,V,c,vec3(.03),r-.2*uWet,1.,0.); pc_fragColor=vec4(o,1.); gN=vec4(oct(n),r,0.); }`;
export const SEA_V = `out vec3 vP; void main(){ vP=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.); }`;
export const SEA_F = /* glsl */`uniform highp sampler2D tH; in vec3 vP; layout(location=1) out vec4 gN;
void main(){ vec3 V=uCam-vP; float dist=length(V); V/=dist; vec2 p=vP.xz; float t=uTime; vec2 a=texture(tN,p*.011+t*vec2(.004,.003)).xy+texture(tN,p*.027-t*vec2(.006,.002)).yz+texture(tN,p*.13+t*vec2(.012,-.01)).xy*.8*exp(-dist*.006)-1.4; vec3 n=normalize(vec3(a.x*.34,1.,a.y*.34)); vec2 k=vec2(p.x+3072.,3072.-p.y)/6.; float bed=abs(k.x-512.)<512.&&abs(k.y-512.)<512.?texelFetch(tH,ivec2(k),0).r:-40.; float dep=max(0.,-bed); vec3 c=mix(vec3(.035,.06,.048),vec3(.004,.014,.018),smoothstep(0.,7.,dep)); float foam=smoothstep(.9,.0,dep+.6*sin(t*.7+a.x*6.)*.6)*smoothstep(.1,.5,a.x+a.y+.3);
  c=mix(c,vec3(.5),foam*.7); vec3 o=lit(vP,n,V,c,vec3(.02),.12+foam*.5,1.,0.); float f=.02+.98*pow(1.-max(dot(n,V),0.),5.); vec3 R=reflect(-V,n); R.y=abs(R.y); o+=env(vP,R,6)*f*.95; pc_fragColor=vec4(o,1.); gN=vec4(oct(n),.1,0.); }`;
