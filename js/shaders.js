// Morceaux GLSL partagés. Les couleurs sont calculées directement telles qu'affichées ; l'alpha vaut 0 là où le trait d'encre se dessine, .3 là où il est interdit, plus de .42 là où ça luit.
export const COMMUN = /* glsl */`
#define masque(l) ((l)<.02?0.:.36+.64*(l))
uniform vec3 uSol, uSolC, uCielH, uCielB, uBrumeC, uBrumeS, uCam; uniform vec4 uBrume; uniform float uT, uNuit; uniform vec4 uVent; uniform vec4 uJoueur;
uniform highp sampler2DShadow uOmb0, uOmb1; uniform mat4 uOM0, uOM1; uniform vec4 uLP[NLUM]; uniform vec4 uLC[NLUM]; uniform vec2 uOmbK;
uniform sampler2DArray uMat; uniform sampler2D uH, uTeinte, uSolT, uNorT;
float hach(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float brt(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hach(i),hach(i+vec2(1,0)),f.x),mix(hach(i+vec2(0,1)),hach(i+vec2(1,1)),f.x),f.y); }
float hautF(ivec2 i){ return texelFetch(uH,clamp(i,ivec2(0),ivec2(768)),0).r; }
float haut(vec2 p){ vec2 q=(p+768.)*.5; vec2 f=floor(q); vec2 t=q-f; ivec2 i=ivec2(f); return mix(mix(hautF(i),hautF(i+ivec2(1,0)),t.x),mix(hautF(i+ivec2(0,1)),hautF(i+ivec2(1,1)),t.x),t.y); }
vec2 uvS(vec2 p){ return (p+769.)/1538.; }
float ombre(vec3 p, vec3 n){
  float nu=brt(p.xz*.0075+uT*.012)*.65+brt(p.xz*.021-uT*.009)*.35; nu=mix(1.,.52,smoothstep(.58,.70,nu)*(1.-uNuit));
  if(uOmbK.y<.01) return nu; vec4 a=uOM0*vec4(p+n*.045,1.); vec3 q=a.xyz*.5+.5; float r=1.; vec2 e=abs(q.xy-.5);
  if(max(e.x,e.y)<.485&&q.z<1.){ q.z-=.0007; float t=uOmbK.x; r=.25*(texture(uOmb0,q+vec3(-.6,-1.3,0)*t)+texture(uOmb0,q+vec3(1.3,-.6,0)*t)+texture(uOmb0,q+vec3(.6,1.3,0)*t)+texture(uOmb0,q+vec3(-1.3,.6,0)*t)); }
  else { a=uOM1*vec4(p+n*.22,1.); q=a.xyz*.5+.5; e=abs(q.xy-.5); if(max(e.x,e.y)<.49&&q.z<1.){ q.z-=.0012; float t=uOmbK.x; r=.5*(texture(uOmb1,q+vec3(.7,.4,0)*t)+texture(uOmb1,q-vec3(.7,.4,0)*t)); r=mix(r,1.,smoothstep(.40,.49,max(e.x,e.y))); } }
  return mix(1.,r,uOmbK.y)*nu; }
vec3 epaule(vec3 c){ return min(c,.66)+max(c-.66,0.)*.42; }
vec3 lampes(vec3 p, vec3 n){ vec3 c=vec3(0); for(int i=0;i<NLUM;i++){ vec4 l=uLP[i]; if(l.w<=0.) continue; vec3 d=l.xyz-p; float r=length(d); if(r<l.w){ float a=1.-r/l.w; a*=a; float k=.35+.65*smoothstep(-.1,.25,dot(n,d/max(r,.01))); c+=uLC[i].rgb*a*k; } } c*=mix(.22,1.,uNuit); return c/(1.+.6*max(c.r,max(c.g,c.b))); }
vec3 lumiere(vec3 alb, vec3 n, vec3 p, float ao, float br, float s){
  float d=dot(n,uSol)+(br-.5)*.55; float k=smoothstep(.0,.15,d)*s; vec3 amb=mix(uCielB,uCielH,n.y*.5+.5)*mix(.5,1.,ao);
  vec3 c=alb*(amb+uSolC*k*(.88+.18*smoothstep(.5,.62,d))+lampes(p,n)); return epaule(c); }
vec3 brume(vec3 c, vec3 p, float k){ vec3 v=p-uCam; float d=length(v); v/=max(d,.001); float f=1.-exp(-pow(d*uBrume.x*k,1.35)); float hb=uBrume.y*exp(-max(p.y-uBrume.z,0.)*.22)*(1.-exp(-d*.028)); f=clamp(max(f,hb),0.,1.); vec3 b=mix(uBrumeC,uBrumeS,pow(max(dot(v,uSol),0.),5.)*.75); return mix(c,b,f); }
vec4 matiere(vec2 uv, float l){ return texture(uMat,vec3(uv,l)); }
vec2 axe(vec3 p, vec3 n){ vec3 a=abs(n); return a.y>a.x&&a.y>a.z*1.0? p.xz : (a.x>a.z? p.zy*vec2(sign(n.x),1.) : p.xy*vec2(sign(n.z),1.)); }
`;
const V0 = `out vec3 vP; out vec3 vN;`;
export const TERRAIN_V = `${V0} in float jupe; void main(){ vec3 p=(modelMatrix*vec4(position,1.)).xyz; ivec2 i=ivec2(floor((p.xz+768.)*.5+.5)); p.y=hautF(i)-jupe;
#ifdef BAS
 p.y-=.9;
#endif
 vP=p; vec4 q=texelFetch(uNorT,clamp(i,ivec2(0),ivec2(768)),0); vec2 e=q.xy*2.-1.; vN=vec3(e.x,sqrt(max(.02,1.-dot(e,e))),e.y); gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`;
export const TERRAIN_F = `in vec3 vP; in vec3 vN; out vec4 o; uniform sampler2D uFiss; void main(){
  vec2 u=uvS(vP.xz); vec4 t=texture(uTeinte,u), s=texture(uSolT,u), q=texture(uNorT,u); vec2 e=q.xy*2.-1.; vec3 n=normalize(vec3(e.x,sqrt(max(.02,1.-dot(e,e))),e.y)); float d=distance(vP,uCam);
  vec4 b=matiere(vP.xz*.11,0.), b2=matiere(vP.zx*.027,0.); float g=(b.g-.5)+(b2.g-.5)*.8;
  vec3 h=matiere(vP.xz*.21,8.).rgb*2.; vec3 alb=t.rgb*mix(vec3(1),h,.55)*(1.+(b2.g-.5)*.5); alb=mix(alb,alb*vec3(.86,1.03,.9),smoothstep(.1,-.1,b2.g-.5));
  float rt=smoothstep(.40,.62,s.r+g*.55); vec3 tc=mix(vec3(.66,.52,.37),vec3(.38,.32,.42),s.a); tc=mix(tc,vec3(.52,.47,.33),smoothstep(120.,190.,distance(vec2(0),vec2(0))*0.)); vec3 te=matiere(vP.xz*.17,7.).rgb*2.*tc; float li=smoothstep(.0,.12,s.r+g*.55-.40)*(1.-smoothstep(.12,.3,s.r+g*.55-.40)); te*=1.-li*.22; alb=mix(alb,te,rt);
  float pv=smoothstep(.45,.55,s.g+g*.3); if(pv>.0) alb=mix(alb,matiere(vP.xz*.21,2.).rgb*2.*vec3(.74,.70,.70),pv);
  float ro=smoothstep(.80,.70,n.y+g*.16)*(1.-pv); if(ro>.0){ vec3 a=abs(n); vec2 uv=(a.x>a.z?vP.zy:vP.xy); vec3 rc=mix(vec3(.70,.62,.52),vec3(.52,.55,.68),smoothstep(-180.,-300.,vP.z)); rc=mix(rc,vec3(.44,.36,.56),s.a); rc=mix(rc,rc*vec3(1.06,.93,.78),smoothstep(200.,320.,vP.x)*(1.-s.a)); vec3 r=mix(matiere(uv*vec2(.075,.1),6.).rgb,matiere(uv*vec2(.017,.023),6.).rgb,smoothstep(25.,120.,d)*.8+.12)*2.*rc; r=mix(r,t.rgb*h,smoothstep(.62,.85,n.y+g*.5)*.4); alb=mix(alb,r,ro); }
  float ng=smoothstep(.42,.58,s.b+g*.4+(n.y-.86)*1.6*s.b); if(ng>.0) alb=mix(alb,mix(matiere(vP.xz*.09,10.).rgb,matiere(vP.xz*.018,10.).rgb,.5)*2.*vec3(.74,.82,.95),ng);
  float mo=q.a; alb*=mix(1.,.72,smoothstep(.75,1.,mo)*rt*(1.-ng)*smoothstep(2.4,1.,vP.y));
  if(vP.y<0.) alb=mix(alb,vec3(.18,.36,.42),smoothstep(0.,-2.2,vP.y)*.8);
  float so=ombre(vP,n); vec3 c=lumiere(alb,n,vP,q.b,b.g,so); float lu=0.;
  if(s.a>.3){ float f=texture(uFiss,vP.xz*.045).a*smoothstep(.55,.75,brt(vP.xz*.03)+s.a*.12)*(1.-ro*.7)*smoothstep(.3,.8,s.a); float pu=.65+.35*sin(uT*1.4+vP.x*.2+vP.z*.13); c=mix(c,vec3(.82,.36,1.)*1.15,f*pu); lu=f*pu*.7; }
  o=vec4(brume(c,vP,1.),masque(lu)); }`;
export const EAU_V = `out vec3 vP; void main(){ vec4 p=modelMatrix*vec4(position,1.); vP=p.xyz; gl_Position=projectionMatrix*viewMatrix*p; }`;
export const EAU_F = `in vec3 vP; out vec4 o; void main(){ float h=haut(vP.xz); if(abs(vP.x)>767.||abs(vP.z)>767.) h=-14.; float pr=-h; if(pr<-.12) discard; vec3 v=normalize(uCam-vP); float mar=smoothstep(250.,185.,distance(vP.xz,vec2(-75.,475.)));
  vec2 q=vP.xz; float n1=matiere(q*.035+vec2(uT*.012,uT*.007),0.).g, n2=matiere(q*.06-vec2(uT*.016,-uT*.01),0.).g, w=n1+n2-1.; vec3 n=normalize(vec3(w*.9,1.,(n1-n2)*.9)); float d=distance(vP,uCam);
  vec3 hc=mix(vec3(.40,.80,.80),vec3(.50,.56,.36),mar), fc=mix(vec3(.10,.38,.58),vec3(.22,.30,.26),mar); vec3 c=mix(hc,fc,smoothstep(.0,2.4,pr+w*.8)); c*=(uCielH*1.1+uSolC*.55*ombre(vP+vec3(0,.05,0),vec3(0,1,0)));
  float fr=pow(1.-max(dot(v,n),0.),3.); c=mix(c,uBrumeC*1.02,fr*.6); vec3 r=reflect(-v,n); float sp=smoothstep(.965,.985,dot(r,uSol)+w*.03); c+=uSolC*sp*.7;
  float ec=smoothstep(.05,.0,abs(fract(pr*1.6-uT*.16+w*1.1)-.5)-.33+pr*.35)*step(pr,.95); float bo=smoothstep(.16,.10,pr+w*.12); float tr=smoothstep(.10,.13,w)*smoothstep(90.,20.,d)*.35; c=mix(c,vec3(.93,.98,1.)*(uCielH+uSolC*.55),clamp(max(bo,ec*.75)+tr,0.,1.)*(1.-mar*.55)); c+=lampes(vP,vec3(0,1,0))*.5;
  float a=mix(.72,.97,smoothstep(.0,1.5,pr)); a=max(a,bo); c=brume(c,vP,1.); o=vec4(c*a,a); }`;
// brins d'herbe : posés sur une trame qui suit la caméra
export const HERBE_V = `in vec4 iB; out vec3 vC; out float vA; uniform vec3 uTrame; void main(){ vec2 b=iB.xy*uTrame.x; vec2 c=uTrame.yz; vec2 w=b+floor((c-b)/uTrame.x+.5)*uTrame.x; float dc=distance(w,c)/(uTrame.x*.5); vec4 t=textureLod(uTeinte,uvS(w),0.); float vis=step(iB.z*.92+.02,t.a)*step(dc,1.);
  float y=haut(w), k=vis*(1.-smoothstep(.72,1.,dc)); vec3 av=vec3(-viewMatrix[0][2],-viewMatrix[1][2],-viewMatrix[2][2]); if(dot(normalize(vec2(av.x,av.z)),w-uCam.xz)<-1.5-abs(uCam.y-y)*.8) k=0.; if(k<=0.){ gl_Position=vec4(2.,2.,2.,1.); vC=vec3(0); vA=0.; return; } float am=smoothstep(.30,.44,t.r-t.g+.35)*.0;
  float hh=(.24+.32*iB.w*iB.w+.16*brt(w*.12))*k*mix(.7,1.2,t.a); vec3 p=position; float a=iB.z*61.; float ca=cos(a),sa=sin(a); p.xz=mat2(ca,-sa,sa,ca)*p.xz; float e=p.y; p.xz*=.8+.5*iB.w; p.y*=hh;
  float ve=sin(uT*1.7+w.x*.22+w.y*.17)*.5+sin(uT*3.1+w.x*.6-w.y*.4)*.22+.35; vec2 vd=uVent.xy*ve*uVent.z*e*e*hh*.75; vec3 pw=vec3(w.x,y,w.y)+p; pw.xz+=vd; vec2 dj=pw.xz-uJoueur.xy; float r=length(dj); float po=smoothstep(uJoueur.w,.2,r)*step(abs(uJoueur.z-y),1.2); pw.xz+=dj/max(r,.05)*po*.55*e; pw.y-=po*hh*.55*e; 
  vec4 q=textureLod(uNorT,uvS(w),0.); vec2 ne=q.xy*2.-1.; vec3 n=normalize(vec3(ne.x,1.,ne.y)); float s=ombre(vec3(w.x,y+.12,w.y),n); float ndl=smoothstep(.0,.2,dot(n,uSol)); vec3 al=t.rgb*mix(.62,1.22,e)*(.88+.22*iB.w)*mix(vec3(1),vec3(1.12,1.04,.78),e*.8); 
  vC=al*(mix(uCielB,uCielH,.8)*mix(.65,1.,e)*q.b+uSolC*ndl*s*(1.+.18*e)+lampes(pw,vec3(0,1,0))); vC=brume(epaule(vC),pw,1.); vA=1.; gl_Position=projectionMatrix*viewMatrix*vec4(pw,1.); }`;
export const HERBE_F = `in vec3 vC; in float vA; out vec4 o; void main(){ o=vec4(vC,.3); }`;
// touffes lointaines et fleurs : cartes tournées vers la caméra
export const TOUFFE_V = `in vec4 iB; out vec2 vU; out vec3 vC; out vec3 vL; uniform vec3 uTrame; uniform vec4 uTouf; void main(){ vec2 b=iB.xy*uTrame.x; vec2 c=uTrame.yz; vec2 w=b+floor((c-b)/uTrame.x+.5)*uTrame.x; float dc=distance(w,c)/(uTrame.x*.5); vec4 t=textureLod(uTeinte,uvS(w),0.); vec4 so=textureLod(uSolT,uvS(w),0.); float y=haut(w); float k=step(.22+iB.z*.6,t.a)*(1.-smoothstep(.8,1.,dc)); float cel=7.; vec3 col=t.rgb*1.75; float ta=.58; vL=vec3(0);
  if(uTouf.x>.5){ float f=brt(w*.045+7.); float g=brt(w*.03+31.); k*=smoothstep(.50,.62,f)*step(.3,t.a); float amb=step(.62,t.r)*step(t.b,.40); float bo=smoothstep(.30,.20,t.r)*step(t.r,t.g); cel=g<.36?4.:g<.58?5.:6.; ta=.46+.2*iB.w; col=cel==4.?vec3(1.):cel==5.?mix(vec3(.80,.62,1.),vec3(1.,.62,.86),step(.5,iB.w)):mix(vec3(1.,.36,.30),vec3(1.,.80,.32),step(.6,brt(w*.02))); if(amb>.5){ cel=6.; col=vec3(1.,.50,.22); } if(so.a>.4){ cel=5.; col=vec3(.95,.5,1.4); vL=vec3(.5); } if(t.a<.2) k=0.; }
  else { k*=smoothstep(uTouf.y,uTouf.y*1.35,distance(w,c)); }
  if(k<=.01){ gl_Position=vec4(2.,2.,2.,1.); return; } float si=ta*(.75+.6*iB.w)*k; vec3 r=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]); r=normalize(vec3(r.x,0.,r.z)); float ve=(sin(uT*1.8+w.x*.3+w.y*.2)*.5+.3)*uVent.z*position.y*position.y*.16; vec3 p=vec3(w.x,y-.04,w.y)+r*(position.x*si)+vec3(0,position.y*si*1.05,0)+vec3(uVent.x,0,uVent.y)*ve; vec2 dj=p.xz-uJoueur.xy; float rd=length(dj); float po=smoothstep(uJoueur.w,.2,rd)*step(abs(uJoueur.z-y),1.2); p.xz+=dj/max(rd,.05)*po*.4*position.y; p.y-=po*.25*position.y;
  vec2 u=vec2(position.x+.5,1.-position.y); u=u*.96+.02; vU=(vec2(mod(cel,4.),floor(cel/4.))+u)*.25; float s=ombre(vec3(w.x,y+.2,w.y),vec3(0,1,0)); vec4 q=textureLod(uNorT,uvS(w),0.); vec2 ne=q.xy*2.-1.; float ndl=smoothstep(.0,.2,dot(normalize(vec3(ne.x,1.,ne.y)),uSol)); vC=col*(uCielH*.95+uSolC*s*ndl+lampes(p,vec3(0,1,0))); vC=mix(vC,vC*.78,1.-position.y); vC=brume(epaule(vC),p,1.); vL.x*=1.; vL.yz=vec2(distance(p,uCam),0.); vec3 br=brume(vec3(0),p,1.); vL.y=0.; vC=vC; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`;
export const TOUFFE_F = `in vec2 vU; in vec3 vC; in vec3 vL; out vec4 o; uniform sampler2D uDec; void main(){ vec4 t=texture(uDec,vU); if(t.a<.45) discard; o=vec4(t.rgb*1.12*vC,.3+.7*vL.x); }`;
// feuillages : cartes qui font face à la caméra, éclairées comme une boule
export const FEUILLE_V = `in vec4 iP; in vec4 iR; in vec4 coin; out vec2 vU; out vec3 vP, vN, vC; out float vO; uniform vec3 uPal[8]; void main(){ float a=iR.x, ca=cos(a), sa=sin(a); mat2 m=mat2(ca,-sa,sa,ca); vec3 c=position*iP.w; c.xz=m*c.xz; vec3 n=normal; n.xz=m*n.xz; vec3 w=iP.xyz+c; float ph=iP.x*.31+iP.z*.17; vec2 v=uVent.xy*uVent.z*(sin(uT*1.3+ph+position.y*.35)*.5+.5*sin(uT*2.3+position.x*1.7+ph)+.4)*.045*iP.w*max(position.y,0.)*.55; w.xz+=v;
  vec3 r=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]), u=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]); float ro=coin.z+sin(uT*1.6+position.x*3.+ph)*.05*uVent.z, cr=cos(ro), sr=sin(ro); vec2 k=mat2(cr,-sr,sr,cr)*coin.xy*coin.w*0.; k=vec2(coin.x*cr-coin.y*sr,coin.x*sr+coin.y*cr); float s=abs(coin.w)*iP.w; w+=(r*k.x+u*k.y)*s;
  #ifndef OMBRE
  w+=normalize(uCam-w)*s*.25;
  #endif
  vec2 q=vec2(coin.x+.5,.5-coin.y); float cel=coin.w<0.?2.:mod(floor(position.x*7.+position.z*3.),2.); vU=(vec2(mod(cel,4.),floor(cel/4.))+q*.97+.015)*.25; vP=w; vN=n; int ip=int(iR.y+.5); vec3 co=uPal[ip]; vC=co*(.86+.28*hach(iP.xz+position.xz)); vO=iR.z; gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); }`;
export const FEUILLE_F = `in vec2 vU; in vec3 vP, vN, vC; in float vO; uniform sampler2D uDec; out vec4 o; void main(){ vec4 t=texture(uDec,vU,-.5); if(t.a<.42) discard;
  #ifndef OMBRE
  vec3 n=normalize(vN); float ao=smoothstep(-.9,.7,n.y); float s=ombre(vP+n*.5,n); vec3 al=vC*t.rgb*1.38; float d=dot(n,uSol)+(t.g-.6)*.9; float k=smoothstep(-.05,.22,d)*mix(.35,1.,s); vec3 c=al*(mix(uCielB,uCielH,ao)*mix(.62,1.,ao)+uSolC*k*(.92+.22*smoothstep(.45,.6,d))+lampes(vP,n)); float tr=pow(max(dot(normalize(vP-uCam),uSol),0.),4.)*s; c+=al*uSolC*tr*.35; c=mix(c,vec3(.93,.96,1.)*(uCielH+uSolC*k),vO*smoothstep(.30,.62,n.y+(t.g-.6)*1.2)); o=vec4(brume(epaule(c),vP,1.),.3);
  #endif
  }`;
// décors sculptés et bâtiments
export const SOLIDE_V = `
#ifdef INST
in vec4 iP; in vec4 iR;
#endif
in vec4 col; in vec4 nor; in float couche; in vec2 uv1; out vec3 vP, vN, vC, vOP, vON; out vec4 vI; out vec2 vU; flat out float vK; uniform vec3 uPal[8]; void main(){ vec3 p=position, n=nor.xyz; vOP=p; vON=n; vC=col.rgb; vec4 ex=vec4(0);
#ifdef INST
  float a=iR.x, ca=cos(a), sa=sin(a); mat2 m=mat2(ca,-sa,sa,ca); p*=iP.w; p.xz=m*p.xz; n.xz=m*n.xz; vOP*=iP.w; vOP+=iP.xyz*.37*step(couche,6.5)*step(5.5,couche); vC*=uPal[int(iR.y+.5)]; ex=iR; vec3 w=iP.xyz+p;
#else
  vec3 w=(modelMatrix*vec4(p,1.)).xyz; n=mat3(modelMatrix)*n;
#endif
  vP=w; vN=n; vK=couche; vU=uv1; vI=vec4(nor.w,col.a,ex.z,ex.w); gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); }`;
export const SOLIDE_F = `in vec3 vP, vN, vC, vOP, vON; in vec4 vI; in vec2 vU; flat in float vK; uniform vec4 uEffet; out vec4 o; void main(){
  #ifndef OMBRE
  vec3 n=normalize(vN); float ech=vK<.5?.45:vK<1.5?.36:vK<2.5?.3:vK<3.5?.30:vK<4.5?.55:vK<5.5?.3:vK<6.5?.16:vK<9.5&&vK>8.5?.32:.3; vec2 uv=vU.x<-900.?axe(vOP,normalize(vON))*ech:vU; vec3 t=matiere(uv,vK).rgb*2.; vec3 al=vC*mix(vec3(1),t,vK<.5?.55:.95); float br=matiere(axe(vOP,normalize(vON))*.23,0.).g; float ng=vI.z*smoothstep(.45,.75,n.y+(br-.5)*.7); al=mix(al,vec3(.92,.95,1.),ng); float mo=uEffet.y*smoothstep(.6,.9,n.y+(br-.5)*.9); 
  float l=vI.y; if(l>.45&&l<.55) al=mix(al*vec3(.34,.50,.85),al,uNuit); float s=ombre(vP,n); vec3 c=lumiere(al,n,vP,vI.x,br,s); if(l>.01){ float nu=l>.45&&l<.55?uNuit:1.; float pu=.86+.14*sin(uT*2.2+vP.x+vP.y*2.); c=mix(c,vC*1.12*pu,min(l*1.6,1.)*nu); l*=nu; } c+=uEffet.x*vec3(1.,.9,1.); o=vec4(brume(c,vP,uEffet.z),masque(l*.8)); 
  #endif
  }`;
// acteurs : squelettes lus dans une texture
export const ACTEUR_V = `in vec4 nor; in vec4 col; in vec4 os; in vec4 pds; in vec4 iA; in vec4 iT; uniform sampler2D uOs; out vec3 vP, vN, vC, vOP; out vec4 vI; out vec4 vT;
mat4x3 osM(float b){ int x=int(b+.5)*3, y=int(iA.x+.5); vec4 a=texelFetch(uOs,ivec2(x,y),0), c=texelFetch(uOs,ivec2(x+1,y),0), d=texelFetch(uOs,ivec2(x+2,y),0); return mat4x3(a.x,c.x,d.x, a.y,c.y,d.y, a.z,c.z,d.z, a.w,c.w,d.w); }
void main(){ mat4x3 m=osM(os.x)*pds.x; if(pds.y>.0) m+=osM(os.y)*pds.y; if(pds.z>.0) m+=osM(os.z)*pds.z; if(pds.w>.0) m+=osM(os.w)*pds.w; vec3 w=m*vec4(position,1.); vec3 n=mat3(m[0],m[1],m[2])*nor.xyz; vP=w; vN=n; vOP=position; vC=col.rgb; vI=vec4(nor.w,col.a,iA.y,iA.z); vT=iT; gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); }`;
export const ACTEUR_F = `in vec3 vP, vN, vC, vOP; in vec4 vI; in vec4 vT; out vec4 o; void main(){ float ds=0.; if(vI.w>0.){ float b=brt(vOP.xy*9.+vOP.z*7.)*.7+brt(vOP.zy*23.)*.3; ds=b-vI.w*1.15+.05; if(ds<0.) discard; }
  #ifndef OMBRE
  vec3 n=normalize(gl_FrontFacing?vN:-vN); float br=matiere(axe(vOP,n)*1.1,0.).g; vec3 al=vC*mix(1.,br*2.,.34)*mix(vec3(1),vT.rgb,min(vT.a,1.)*step(vI.y,.3)); float s=ombre(vP,n); vec3 c=lumiere(al,n,vP,vI.x,br,s); vec3 v=normalize(uCam-vP); float f=1.-max(dot(n,v),0.); float ri=smoothstep(.62,.78,f+(br-.5)*.2)*smoothstep(-.4,.6,n.y+.2); c+=ri*(uCielH*.30+uSolC*.20)*(.4+al);
  float l=vI.y; vec3 le=mix(vC,(vC*.35+.65*max(vC.r,max(vC.g,vC.b)))*vT.rgb,step(1.01,vT.a)); if(l>.3) c=mix(c,le*1.2,l*(.88+.12*sin(uT*5.+vP.y*4.))); else l=0.; float fl=vI.z; c=mix(c,vec3(1.,.97,.9),clamp(fl,0.,1.)*.85); if(fl<0.) c=mix(c,vec3(1.,.25,.12),-fl*.6); if(vI.w>0.&&ds<.09){ c=mix(vec3(.86,.45,1.),vec3(1.,.9,1.),smoothstep(.05,.0,ds)); l=.8; } o=vec4(brume(c,vP,1.),masque(l*.75)); 
  #endif
  }`;
export const CIEL_V = `out vec3 vD; void main(){ vD=position; vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.); gl_Position=p.xyww; }`;
export const CIEL_F = `in vec3 vD; out vec4 o; uniform vec3 uZen, uHor, uLune; uniform float uFract; float mont(float a, float f, float s){ vec2 x=vec2(cos(a),sin(a))*f; return brt(x+s)*.55+brt(x*2.3+s+3.)*.27+brt(x*5.1+s+7.)*.12+brt(x*12.+s+9.)*.06; }
  void main(){ vec3 d=normalize(vD); float y=d.y; vec3 c=mix(uHor,uZen,pow(clamp(y*1.25+.02,0.,1.),.62)); float sd=dot(d,uSol); vec3 sc=mix(uBrumeS,vec3(1.,.97,.86),.5); c=mix(c,uBrumeS,pow(max(sd,0.),6.)*.5*(1.-uNuit*.8)); float lu=0.;
  if(uNuit<.95){ float k=smoothstep(.9985,.9990,sd)*(1.-uNuit); c=mix(c,vec3(1.,.98,.88),k); lu=k*.8; c+=vec3(1.,.85,.55)*pow(max(sd,0.),180.)*.35*(1.-uNuit); }
  if(uNuit>.02){ vec2 g=d.xz/(abs(y)+.35)*42.; vec2 i=floor(g); float h=hach(i); vec2 f=fract(g)-.5-(vec2(hach(i+3.),hach(i+9.))-.5)*.7; float st=step(.88,h)*smoothstep(.09*h,.0,length(f))*(.6+.4*sin(uT*2.+h*90.)); c+=vec3(.85,.9,1.)*st*uNuit*smoothstep(.0,.25,y); lu=max(lu,st*uNuit*.5); vec3 r=normalize(cross(uLune,vec3(0,1,0))), u=cross(r,uLune); vec2 m=vec2(dot(d,r),dot(d,u))/.055; if(dot(d,uLune)>0.){ float a=smoothstep(1.02,.98,length(m)), b=smoothstep(.98,1.02,length(m-vec2(.42,.22))); float cr=a*b; c=mix(c,vec3(.93,.96,1.),cr*uNuit); lu=max(lu,cr*uNuit*.75); c+=vec3(.4,.5,.9)*exp(-length(m)*.6)*.35*uNuit; } }
  // la Fracture : une déchirure violette au nord-est
  { float a=atan(d.x,-d.z)-.78; float yy=y-.02; float w=.018*smoothstep(.62,.05,yy)*smoothstep(-.05,.1,yy); float j=(brt(vec2(yy*22.,1.))-.5)*.10+(brt(vec2(yy*70.,4.))-.5)*.03; float e=abs(a-j-yy*.12); float k=smoothstep(w,w*.35,e)*step(.0,yy)*uFract; float g=exp(-e*22.)*smoothstep(.65,.0,yy)*uFract; vec3 fc=mix(vec3(.62,.25,1.),vec3(1.,.85,1.),smoothstep(w*.5,.0,e)); c=mix(c,fc,k); c+=vec3(.42,.16,.7)*g*(.22+.25*uNuit)*(.8+.2*sin(uT*1.3)); lu=max(lu,k*.7);
    float b2=abs(a-.05-(brt(vec2(yy*30.,8.))-.5)*.12-yy*.9); float k2=smoothstep(.006,.001,b2)*step(.12,yy)*step(yy,.38)*uFract; c=mix(c,vec3(.8,.5,1.),k2); }
  // chaînes de montagnes au loin
  float az=atan(d.x,d.z); float m1=mont(az,3.2,5.)*.20-.035, m2=mont(az,5.1,15.)*.135-.03, m3=mont(az,8.3,25.)*.075-.022; float e1=brt(vec2(az*60.,y*90.)), sh=step(.5,brt(vec2(az*26.+y*46.,2.)));
  vec3 mc=mix(uHor,uZen*.8+uHor*.15,.42); if(y<m1){ c=mix(mc*(.97+.05*sh),uHor,smoothstep(m1,-.02,y)*.75); lu=0.; } if(y<m2){ c=mix(mix(uHor,uZen*.62+uHor*.2,.6)*(.95+.07*sh),uHor,smoothstep(m2,-.02,y)*.8); lu=0.; } if(y<m3){ c=mix(mix(uHor,uZen*.5+uHor*.2,.68),uHor,smoothstep(m3,-.03,y)*.85); lu=0.; }
  if(y<.0) c=mix(c,uBrumeC,smoothstep(.0,-.03,y)); o=vec4(c,.3+.7*lu); }`;
export const NUAGE_V = `in vec4 iP; in vec4 iR; out vec2 vU; out float vY, vB; void main(){ vec3 c=vec3(sin(iP.x+uT*iR.w)*iP.y,iP.z,cos(iP.x+uT*iR.w)*iP.y); vec3 f=normalize(vec3(-c.x,0.,-c.z)), r=vec3(f.z,0.,-f.x); vec3 p=uCam*vec3(1.,.0,1.)+c+r*position.x*iP.w*iR.y+vec3(0,(position.y-.18)*iP.w*.5,0); float ce=iR.x; vU=(vec2(mod(ce,2.),floor(ce/2.))+vec2(position.x+.5,1.-position.y))*.5; vY=position.y; vB=iR.z; vec4 q=projectionMatrix*viewMatrix*vec4(p,1.); gl_Position=q; gl_Position.z=q.w*.99999; }`;
export const NUAGE_F = `in vec2 vU; in float vY, vB; out vec4 o; uniform sampler2D uNua; uniform vec3 uHor, uNuaL, uNuaO; void main(){ vec4 t=texture(uNua,vU); if(t.a<.02) discard; vec3 c=mix(uNuaO,uNuaL,smoothstep(.66,1.,t.r)); c=mix(c,uHor,vB*.55+(1.-vY)*.35); float a=t.a*.96; o=vec4(c*a,a); }`;
// particules et chiffres
export const PART_V = `in vec4 iP; in vec4 iC; in vec4 iD; out vec2 vU; out vec4 vC; uniform float uAt; void main(){ vec4 q=viewMatrix*vec4(iP.xyz,1.); vec2 k=position.xy; float c=cos(iD.x), s=sin(iD.x); k.x*=iD.z; k=mat2(c,-s,s,c)*k; q.xy+=k*iP.w; float ce=iD.y; vU=(vec2(mod(ce,uAt),floor(ce/uAt))+vec2(position.x+.5,.5-position.y))/uAt; vC=iC; vec4 w=vec4(iP.xyz,1.); float f=iD.w; vec3 b=brume(vC.rgb,iP.xyz,1.); vC.rgb=mix(vC.rgb,b,.8); if(f>.5) vC.rgb*=min(uCielH+uSolC*.8,vec3(1.1)); gl_Position=projectionMatrix*q; }`;
export const PART_F = `float bri(float a){ return a>.2?max(a,.52):0.; } in vec2 vU; in vec4 vC; out vec4 o; uniform sampler2D uDec; uniform float uAdd; void main(){ vec4 t=texture(uDec,vU); float a=t.a*vC.a; if(a<.01) discard; vec3 c=t.rgb*vC.rgb; if(uAdd>.5){ c=mix(c,vec3(1.,.98,.90),smoothstep(.62,1.,a)*.5); o=vec4(c*a*.94,a*.70); } else o=vec4(c*a,a); }`;
export const BARRE_V = `in vec4 iP; in vec4 iR; out vec2 vU; out vec4 vR; void main(){ vec4 q=viewMatrix*vec4(iP.xyz,1.); q.xy+=position.xy*vec2(iP.w,.13+iP.w*.02); vU=position.xy+.5; vR=iR; gl_Position=projectionMatrix*q; gl_Position.z-=.02*gl_Position.w*.02; }`;
export const BARRE_F = `in vec2 vU; in vec4 vR; out vec4 o; void main(){ vec3 c=vec3(.10,.07,.14); vec2 b=abs(vU-.5); if(b.x<.485&&b.y<.36){ c=vU.x<vR.x?mix(vec3(.93,.26,.22),vec3(1.,.72,.30),vR.z)*(.8+.4*vU.y):vU.x<vR.y?vec3(1.,.93,.75):vec3(.20,.14,.24); } o=vec4(c*vR.w,vR.w); }`;
export const POST_V = `out vec2 vU; void main(){ vU=uv; gl_Position=vec4(position.xy,0.,1.); }`;
export const FLOU_F = `in vec2 vU; out vec4 o; uniform sampler2D uTex; uniform vec2 uD; uniform float uMode; void main(){ if(uMode>.5){ vec4 s=vec4(0); for(int i=0;i<4;i++){ vec2 q=vU+uD*(vec2(i&1,i>>1)*2.-1.); vec4 t=texture(uTex,q); float g=max(0.,(t.a-.42)/.58); vec3 c=t.rgb*g; s.rgb+=c; } o=vec4(s.rgb*.25,1.); return; } vec3 c=texture(uTex,vU).rgb*.227; c+=(texture(uTex,vU+uD*1.385).rgb+texture(uTex,vU-uD*1.385).rgb)*.316; c+=(texture(uTex,vU+uD*3.23).rgb+texture(uTex,vU-uD*3.23).rgb)*.0703; o=vec4(c,1.); }`;
export const FINAL_F = `in vec2 vU; out vec4 o; uniform sampler2D uTex, uProf, uB1, uB2; uniform vec2 uPx; uniform vec4 uCine; uniform vec4 uVoile; uniform float uNear, uEnc, uTps, uNui;
float hh(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float P(vec2 u){ return 1.-texture(uProf,u).r; } float L(vec3 c){ return dot(c,vec3(.299,.587,.114)); }
void main(){ vec2 u=vU; if(uCine.w>.001){ vec2 d=u-.5; u=.5+d*(1.-uCine.w*.06); } vec4 t=texture(uTex,u); vec3 c=t.rgb;
  // lissage des bords
  vec3 a1=texture(uTex,u+vec2(-.5,-.5)*uPx).rgb, a2=texture(uTex,u+vec2(.5,-.5)*uPx).rgb, a3=texture(uTex,u+vec2(-.5,.5)*uPx).rgb, a4=texture(uTex,u+vec2(.5,.5)*uPx).rgb; float l0=L(c),l1=L(a1),l2=L(a2),l3=L(a3),l4=L(a4); float mi=min(l0,min(min(l1,l2),min(l3,l4))), ma=max(l0,max(max(l1,l2),max(l3,l4))); if(ma-mi>.06){ vec2 d=vec2(-((l1+l2)-(l3+l4)),(l1+l3)-(l2+l4)); d=d/(min(abs(d.x),abs(d.y))+.03); d=clamp(d,-6.,6.)*uPx; vec3 b=.5*(texture(uTex,u+d*(-.1667)).rgb+texture(uTex,u+d*.1667).rgb); vec3 b2=b*.5+.25*(texture(uTex,u-d*.5).rgb+texture(uTex,u+d*.5).rgb); float lb=L(b2); c=(lb<mi||lb>ma)?b:b2; }
  vec3 bl=texture(uB1,u).rgb*.6+texture(uB2,u).rgb*.75;
  // trait d'encre
  float p=P(u); if(uEnc>0.&&t.a<.26){ vec2 e=uPx*uEnc; float iz=p/uNear; float n=max(0.,2.*p-P(u+vec2(e.x,0))-P(u-vec2(e.x,0)))+max(0.,2.*p-P(u+vec2(0,e.y))-P(u-vec2(0,e.y))); n/=max(p,1e-6); float z=1./max(iz,1e-5); float k=smoothstep(.018,.05,n)*(1.-smoothstep(35.,150.,z)); c=mix(c,c*vec3(.16,.12,.24),k*.86*(1.-smoothstep(.04,.26,t.a))*(1.-smoothstep(.22,.5,L(bl)))); }
  c+=bl*(1.-min(c,vec3(1.))*.65)*mix(.55,1.,uNui); float mx=max(c.r,max(c.g,c.b)); if(mx>.86){ float e=(mx-.86)/(1.+(mx-.86)*1.2); vec3 h=c/mx; c=mix(h*min(1.,.86+e*.35),vec3(1.),smoothstep(.7,2.6,mx-.86)*.55); }
  c=mix(vec3(L(c)),c,1.04+uCine.y); c=mix(c,c*c*(3.-2.*c),.20); c=pow(max(c,0.),vec3(.96,1.,1.02)); vec2 q=vU-.5; float v=dot(q,q); c*=1.-v*(.42+uCine.z); c=mix(c,uVoile.rgb,uVoile.a*smoothstep(.02,.42,v)+max(0.,uVoile.a-1.)); if(uCine.x>0.){ float g=L(c); c=mix(c,vec3(g*.75,g*.72,g*1.05),uCine.x*.75); }
  c+=(hh(gl_FragCoord.xy+uTps)-.5)/170.; o=vec4(c,1.); }`;
// décalcomanies posées sur le relief : zones de danger, runes, fissures, ombres rondes
export const DECAL_V = `out vec2 vU; out vec3 vP; uniform vec4 uPos; uniform vec4 uDim; void main(){ vec2 k=position.xy; vU=k; float c=cos(uPos.w), s=sin(uPos.w); vec2 q=vec2(k.x*uDim.x,k.y*uDim.y); vec2 w=uPos.xz+vec2(q.x*c+q.y*s,-q.x*s+q.y*c); float y=max(haut(w),uPos.y); vP=vec3(w.x,y+.07,w.y); gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.); gl_Position.z-=max(.0006*gl_Position.w,.14/max(gl_Position.w,.5)); }`;
export const DECAL_F = `float bri(float a){ return a>.2?max(a,.52):0.; } in vec2 vU; in vec3 vP; out vec4 o; uniform vec4 uDim, uCol, uPar; uniform sampler2D uDec; vec4 cel(float c, vec2 u){ return texture(uDec,(vec2(mod(c,4.),floor(c/4.))+clamp(u*.5+.5,.01,.99))*.25); }
void main(){ float r=length(vU), a=0., l=0.; vec3 c=uCol.rgb; float m=uPar.x, p=uPar.y; float b=brt(vP.xz*3.)*.12;
  if(m<.5){ if(r>1.) discard; float e=.045+.05/uDim.x; a=.20+.10*b; a=max(a,smoothstep(1.-e,1.-e*.6,r)*.95); a=max(a,step(r,p)*.42); a=max(a,smoothstep(.03,.0,abs(r-p))*.8); }
  else if(m<1.5){ vec2 q=abs(vU); if(max(q.x,q.y)>1.) discard; vec2 e=.12/uDim.xy; a=.22; a=max(a,step(1.-e.x,q.x)*.9); a=max(a,step(1.-e.y,q.y)*.9); a=max(a,step(vU.y*.5+.5,p)*.40); float ch=step(.5,fract(vU.y*uDim.y*.5-uT*1.5+abs(vU.x)*.8))*.16; a+=ch; }
  else if(m<2.5){ float an=atan(vU.x,vU.y); if(r>1.||abs(an)>uPar.z) discard; float e=.05; a=.22; a=max(a,smoothstep(1.-e,1.-e*.6,r)*.9); a=max(a,step(uPar.z-.03/max(r,.1),abs(an))*.9); a=max(a,step(r,p)*.42); }
  else if(m<3.5){ if(r>1.||r<uPar.z) discard; a=.22; a=max(a,smoothstep(.95,.97,r)*.9); a=max(a,smoothstep(uPar.z+.04,uPar.z+.02,r)*.9); a=max(a,step((r-uPar.z)/(1.-uPar.z),p)*.42); }
  else if(m<4.5){ if(r>1.) discard; float an=uPar.z; vec2 q=mat2(cos(an),-sin(an),sin(an),cos(an))*vU; a=cel(14.,q).a*p; a+=exp(-r*2.5)*.35*p*(1.-r); l=1.; }
  else if(m<5.5){ if(r>1.) discard; a=cel(15.,vU).a*p; l=uPar.z; }
  else if(m<6.5){ a=smoothstep(1.,.25,r)*p; }
  else if(m<7.5){ if(r>1.) discard; float f=brt(vP.xz*1.4-uT*.5)*.6+brt(vP.xz*3.1+uT*.8)*.4; a=smoothstep(1.,.6,r+f*.35-.1)*p*(.55+.45*step(.52,f)); c*=.7+.6*step(.52,f); l=uPar.z; }
  else { if(r>1.) discard; float w=smoothstep(.96,1.,r)+smoothstep(.72,1.,r)*.10; float an=atan(vU.x,vU.y); float d=step(.5,fract(an*3.8197-uT*.25)); a=(w*(.45+.55*d))*uCol.a; a=max(a,step(r,p)*.16+smoothstep(.02,.0,abs(r-p))*.6*step(.01,p)); l=1.; }
  a*=uCol.a; if(a<.01) discard; c=brume(c,vP,1.); if(l>.0) o=vec4(c*a*.9,a*.70); else o=vec4(c*a,a); }`;
export const ARC_V = `out vec2 vU; out vec3 vP; void main(){ vU=uv; vec4 w=modelMatrix*vec4(position,1.); vP=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`;
export const ARC_F = `in vec2 vU; in vec3 vP; out vec4 o; uniform vec4 uCol; uniform vec4 uCo2; uniform vec3 uAv; void main(){ float t=uAv.x, x=vU.x, y=vU.y; float tete=clamp(t*2.3,0.,1.), queue=clamp(t*1.7-.62,0.,1.); float u=(x-queue)/max(tete-queue,.001); if(u<0.||u>1.) discard;
  float l=.80*sin(3.1416*pow(u,1.75))*mix(1.,.55,smoothstep(.45,1.,t)); float k=(y-(.97-l))/max(l,.001); if(k<0.) discard;
  float g=matiere(vec2(x*.55+uAv.z,y*2.4),0.).g*.65+matiere(vec2(x*1.3-uAv.z,y*6.),9.).g*.35; float usure=smoothstep(.35,1.,t)*.75; float a=smoothstep(.10+usure,.62+usure,k*.95+(g-.5)*1.25+.08)*smoothstep(1.,.955,y)*smoothstep(0.,.10,u)*smoothstep(1.,.97,u); a*=mix(.62,1.,smoothstep(.45,.85,k))*(1.-smoothstep(.82,1.,t)); if(a<.02) discard;
  float coeur=smoothstep(.80,.97,k+(g-.5)*.2)*smoothstep(.12,.5,u); vec3 c=mix(uCol.rgb*.92,uCo2.rgb,smoothstep(.45,.95,k)*.55); c=mix(c,vec3(1.),coeur*.9); o=vec4(c*a,a*uAv.y); }`;
export const RUBAN_V = `in vec4 cl; out vec4 vC; out vec2 vU; void main(){ vC=cl; vU=uv; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }`;
export const RUBAN_F = `float bri(float a){ return a>.2?max(a,.52):0.; } in vec4 vC; in vec2 vU; out vec4 o; void main(){ float d=abs(vU.y*2.-1.); float a=smoothstep(1.,.1,d)*vC.a; vec3 c=mix(vC.rgb,vec3(1.),smoothstep(.42,.08,d)*.75); o=vec4(c*a,a*.72); }`;
export const BULLE_V = `out vec3 vN, vP; void main(){ vec4 w=modelMatrix*vec4(position,1.); vN=normalize(mat3(modelMatrix)*normal); vP=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`;
export const BULLE_F = `in vec3 vN, vP; out vec4 o; uniform vec4 uCol; uniform vec3 uAv; void main(){ vec3 v=normalize(uCam-vP); float d=abs(dot(normalize(vN),v)); float f=pow(1.-d,2.2); float g=matiere(vP.xy*.12+vec2(uT*.03,uT*.05),0.).g; float a=(f*.85+.05+smoothstep(.56,.62,g)*.10+smoothstep(.08,.0,abs(vP.y-haut(vP.xz)))*.6)*uCol.a; vec3 c=mix(uCol.rgb,vec3(1.),smoothstep(.62,.95,f)*.7+uAv.x); o=vec4(c*a,a*.5); }`;
