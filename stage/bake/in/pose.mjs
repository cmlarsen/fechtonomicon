const K=(()=>{const module={exports:{}};
// Oscar's joints in the browser: the same as fk(), headrot() and proj() in solve.py, frames() in frames.py and com(), margin() in tools/balance.py. test.py compares them.
// Metres, Z up, the figure faces -Y, his left is +X. A matrix is three rows.
(function(root){
const HIP_X=.098,THIGH=.425,SHIN=.41,J=[.095,.185,.275],CLAV=[.035,-.005,.50],SHO=[.185,0,.515],NECK=.565,HEADJ=.635,HEADC=.742,UARM=.285,FARM=.25,BLADE=.96,POMMEL=.325,TOE_Y=.118,TOE_Z=-.0535,TOE_F=.0265,EL=Math.PI/18;
const N={pel:3,py:1,pt:2,sp:3,clR:2,clL:2,sw:3,sd:3,roll:1,phi:2,tau:2,eth:2,kth:2,aR:2,aL:2,fy:2,cam:3,lf:2},O={};let n_=0;for(const k in N){O[k]=n_;n_+=N[k]}
const add=(a,b)=>[a[0]+b[0],a[1]+b[1],a[2]+b[2]],sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],mul=(a,k)=>[a[0]*k,a[1]*k,a[2]*k],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],len=a=>Math.hypot(a[0],a[1],a[2]),unit=a=>mul(a,1/(len(a)+1e-12)),mix=(a,b,t)=>add(mul(a,1-t),mul(b,t));
const I3=()=>[[1,0,0],[0,1,0],[0,0,1]],mv=(M,v)=>[dot(M[0],v),dot(M[1],v),dot(M[2],v)],T=M=>[0,1,2].map(i=>[M[0][i],M[1][i],M[2][i]]),mm=(A,B)=>{const C=T(B);return A.map(r=>[dot(r,C[0]),dot(r,C[1]),dot(r,C[2])])},cols=(a,b,c)=>T([a,b,c]),col=(M,i)=>[M[0][i],M[1][i],M[2][i]];
const rz=a=>{const c=Math.cos(a),s=Math.sin(a);return[[c,-s,0],[s,c,0],[0,0,1]]},clip=(x,a,b)=>Math.min(Math.max(x,a),b),rad=d=>d*Math.PI/180,deg=r=>r*180/Math.PI;
function rv(v){const a=len(v);if(a<1e-12)return I3();const[x,y,z]=mul(v,1/a),c=Math.cos(a),s=Math.sin(a),t=1-c;return[[t*x*x+c,t*x*y-s*z,t*x*z+s*y],[t*x*y+s*z,t*y*y+c,t*y*z-s*x],[t*x*z-s*y,t*y*z+s*x,t*z*z+c]]}
function logR(R){ // rotation vector of a matrix
 const q=quat(R),w=q[3],v=[q[0],q[1],q[2]],s=len(v);if(s<1e-12)return[0,0,0];let a=2*Math.atan2(s,w);if(a>Math.PI)a-=2*Math.PI;return mul(v,a/s)}
function quat(R){const[m,n,o]=R,t=m[0]+n[1]+o[2];let q;if(t>0){const s=2*Math.sqrt(t+1);q=[(o[1]-n[2])/s,(m[2]-o[0])/s,(n[0]-m[1])/s,s/4]}else if(m[0]>n[1]&&m[0]>o[2]){const s=2*Math.sqrt(1+m[0]-n[1]-o[2]);q=[s/4,(m[1]+n[0])/s,(m[2]+o[0])/s,(o[1]-n[2])/s]}else if(n[1]>o[2]){const s=2*Math.sqrt(1+n[1]-m[0]-o[2]);q=[(m[1]+n[0])/s,s/4,(n[2]+o[1])/s,(m[2]-o[0])/s]}else{const s=2*Math.sqrt(1+o[2]-m[0]-n[1]);q=[(m[2]+o[0])/s,(n[2]+o[1])/s,s/4,(n[0]-m[1])/s]}return q}
const fromQuat=q=>{const[x,y,z,w]=q;return[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]};
function ikAxes(S,W,ref){const u=unit(sub(W,S)),p=unit(sub(ref,mul(u,dot(ref,u))));return{u,p,q:cross(u,p)}}
function ik(S,W,a,b,ref,th,EXT){const v=sub(W,S),d=len(v)+1e-9,{u,p,q}=ikAxes(S,W,ref),over=Math.max(0,d-(a+b)*EXT),dd=Math.min(Math.max(d,Math.abs(a-b)+.02),(a+b)*EXT),ca=(a*a+dd*dd-b*b)/(2*a*dd),n=add(mul(p,Math.cos(th)),mul(q,Math.sin(th)));return[add(S,mul(add(mul(u,ca),mul(n,Math.sqrt(Math.max(0,1-ca*ca)))),a)),n,over]}
function footLift(f,a){const Z=[0,0,1],x=cross(f,Z),c=Math.cos(a),s=Math.sin(a),Rf=cols(x,sub(mul(f,c),mul(Z,s)),add(mul(Z,c),mul(f,s)));return[Rf,a>=0?cols(x,f,Z):Rf]}
const swordAxes=d=>{const e0=unit(cross(d,[.31,.87,.38]));return[e0,cross(d,e0)]};
// man: {p, air, bend, headturn, grip, opp, ext}
function fk(m){const p=m.p,g=k=>p.slice(O[k],O[k]+N[k]),r={lf:g('lf')},Z=[0,0,1],E=m.ext;
 const pt=g('pt'),Rp=mm(rz(p[O.py]),rv([pt[0],pt[1],0])),P=g('pel');r.Rpel=Rp;r.pel=P;
 const st=rv(mul(g('sp'),1/3));let R=Rp,q=P,prev=0;r.Rsp=[];r.Jsp=[];J.forEach((j,i)=>{q=add(q,mv(R,[0,0,j-prev]));prev=j;R=mm(mm(R,st),rv(m.bend[i]));r.Rsp.push(R);r.Jsp.push(q)});
 const C=v=>add(q,mv(R,sub(v,[0,0,J[2]])));r.Rch=R;r.C=C;r.neck=C([0,0,NECK]);
 const d=unit(g('sd')),[e0,e1]=swordAxes(d),a=p[O.roll],ex=add(mul(e0,Math.cos(a)),mul(e1,Math.sin(a))),sw=g('sw'),Rs=cols(ex,cross(d,ex),d);r.Rs=Rs;r.cross=sw;r.tip=add(sw,mul(d,BLADE));r.pommel=sub(sw,mul(d,POMMEL));
 ['R','L'].forEach((s,i)=>{const sg=i?1:-1,M=v=>[sg*v[0],v[1],v[2]],cl=g('cl'+s),c0=C(M(CLAV)),Rc=mm(mm(R,rv([0,-sg*cl[0],0])),rv([0,0,-sg*cl[1]])),S=add(c0,mv(Rc,M(sub(SHO,CLAV)))),h=m.grip[s],W=add(sw,mv(Rs,h.w));
  r['Rcl'+s]=Rc;r['cl'+s]=c0;r['sh'+s]=S;r['Rh'+s]=mm(Rs,h.R);r['wr'+s]=W;r['ha'+s]=add(sw,mul(d,h.z));r['aref'+s]=mv(R,[sg*.5,.45,-.75]);
  [r['el'+s],r['en'+s],r['ov'+s]]=ik(S,W,UARM,FARM,r['aref'+s],p[O.eth+i],E);
  const hp=add(P,mv(Rp,[sg*HIP_X,0,0])),ft=mv(rz(p[O.fy+i]),[0,-1,0]),[Rf,Rt]=footLift(ft,r.lf[i]),ball=mv(Rf,[0,TOE_Y,TOE_Z]),ap=g('a'+s),A=[ap[0],ap[1],TOE_F-ball[2]+m.air[i]];
  r['hi'+s]=hp;r['an'+s]=A;r['ft'+s]=ft;r['Rf'+s]=Rf;r['Rt'+s]=Rt;r['ball'+s]=add(A,ball);r['to'+s]=add(add(add(A,ball),mul(ft,.15-TOE_Y)),[0,0,-(.05+TOE_Z)]);r['lref'+s]=unit(add(ft,mv(Rp,[0,-.5,0])));
  [r['kn'+s],r['kp'+s],r['kov'+s]]=ik(hp,A,THIGH,SHIN,r['lref'+s],p[O.kth+i],E)});
 // head: turned to the opponent, then the hand-made turn
 const f=unit([m.opp,-.22,-.10]),loc=mv(T(R),f),yaw=clip(Math.atan2(loc[0],-loc[1]),-rad(78),rad(78)),pit=clip(Math.asin(clip(loc[2],-1,1)),-.6,.6);r.Rhead0=mm(mm(R,rz(yaw)),rv([-pit,0,0]));const H=r.Rhead=mm(r.Rhead0,rv(m.headturn));
 r.headj=add(r.neck,mul(unit(add(mv(R,Z),mv(H,Z))),HEADJ-NECK));r.head=add(r.headj,mul(mv(H,Z),HEADC-HEADJ));return r}
const BONES=['hips','waist','ribs','chest','neck','head'];for(const s of'RL')for(const b of['clavicle','upper_arm','forearm','hand','thigh','shin','foot','toes'])BONES.push(b+'.'+s);BONES.push('feder');
const UP=[[1,0,0],[0,0,-1],[0,1,0]],limb=(d,n,leg)=>{const y=unit(d),x=unit(cross(mul(n,leg?1:-1),y));return cols(x,y,cross(x,y))};
function frames(r){const B={},S=(k,R,p)=>B[k]={R,p};S('hips',mm(r.Rpel,UP),r.pel);['waist','ribs','chest'].forEach((k,i)=>S(k,mm(r.Rsp[i],UP),r.Jsp[i]));
 const nd=unit(sub(r.headj,r.neck));let hx=unit(add(mul(col(r.Rhead,0),.5),mul(col(r.Rch,0),.5)));hx=unit(sub(hx,mul(nd,dot(hx,nd))));S('neck',cols(hx,nd,cross(hx,nd)),r.neck);S('head',mm(r.Rhead,UP),r.headj);
 for(const s of'RL'){const v=k=>r[k+s],d=unit(sub(v('sh'),v('cl'))),x=unit(cross(d,col(v('Rcl'),2)));S('clavicle.'+s,cols(x,d,cross(x,d)),v('cl'));S('upper_arm.'+s,limb(sub(v('el'),v('sh')),v('en')),v('sh'));S('forearm.'+s,limb(sub(v('wr'),v('el')),v('en')),v('el'));S('hand.'+s,v('Rh'),v('wr'));
  S('thigh.'+s,limb(sub(v('kn'),v('hi')),v('kp'),1),v('hi'));S('shin.'+s,limb(sub(v('an'),v('kn')),v('kp'),1),v('kn'));S('foot.'+s,v('Rf'),v('an'));S('toes.'+s,v('Rt'),v('ball'))}
 S('feder',r.Rs,r.cross);return B}
// ---- balance
function com(r){let M=0,c=[0,0,0];const ad=(m,p)=>{M+=m;c=add(c,mul(p,m))};ad(.0694,r.head);ad(.1117,mix(r.pel,r.Jsp[0],.2));ad(.1633,r.Jsp[1]);ad(.1596,mix(r.neck,r.Jsp[2],.45));
 for(const s of'RL'){const a=(i,j,f)=>mix(r[i+s],r[j+s],f);ad(.0271,a('sh','el',.577));ad(.0162,a('el','wr',.457));ad(.0061,r['ha'+s]);ad(.1416,a('hi','kn',.41));ad(.0433,a('kn','an',.446));ad(.0137,a('an','to',.44))}ad(.02,mix(r.cross,r.tip,.06));return mul(c,1/M)}
// how high the ankle must be for the lowest point of the foot to be on the floor, beyond what the ball of the foot asks for (only when the toes are up)
const heelAir=lf=>{if(lf>=0)return 0;const c=Math.cos(lf),s=Math.sin(lf);return Math.max(0,(s*-.055+c*.08)-(TOE_F+s*TOE_Y-c*TOE_Z))};
const lifted=(m,i)=>m.air[i]-heelAir(m.p[O.lf+i]);
function sole(m,r,i){const s='RL'[i],a=r['an'+s],f=r['ft'+s],n=[-f[1],f[0]],lf=r.lf[i],t=r['to'+s];if(lifted(m,i)>.012)return[];const p=(b,u,v)=>[b[0]+f[0]*u+n[0]*v,b[1]+f[1]*u+n[1]*v];
 if(lf<-.1)return[p(a,-.055,.028),p(a,-.055,-.028),p(a,-.01,.03),p(a,-.01,-.03)];const b=p(t,-.032,0),k=lf>.1?p(b,-.02,0):p(a,-.055,0);return[p(k,0,.03),p(k,0,-.03),p(b,0,.042),p(b,0,-.042),p(t,.02,.03),p(t,.02,-.03)]}
function hull(P){P=[...P].sort((a,b)=>a[0]-b[0]||a[1]-b[1]);const cr=(o,a,b)=>(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]),half=Q=>{const h=[];for(const p of Q){while(h.length>1&&cr(h.at(-2),h.at(-1),p)<=0)h.pop();h.push(p)}h.pop();return h};return[...half(P),...half([...P].reverse())]}
function balance(m,r){const c=com(r),a=sole(m,r,0),b=sole(m,r,1),H=hull([...a,...b]);let mar=Infinity;H.forEach((p,i)=>{const q=H[(i+1)%H.length],e=[q[0]-p[0],q[1]-p[1]],l=Math.hypot(...e);mar=Math.min(mar,((c[0]-p[0])*-e[1]+(c[1]-p[1])*e[0])/l)});return{com:c,hull:H,margin:H.length?mar:-1,feet:(a.length>0)+(b.length>0)}}
// ---- checks
function segd(a,b,c,d){const u=sub(b,a),v=sub(d,c),w=sub(a,c),A=dot(u,u),B=dot(u,v),C=dot(v,v),D=dot(u,w),E=dot(v,w),q=A*C-B*B;let s=clip(q>1e-9?(B*E-C*D)/q:0,0,1),t=clip((B*s+E)/(C||1e-9),0,1);s=clip((B*t-D)/(A||1e-9),0,1);return len(sub(add(a,mul(u,s)),add(c,mul(v,t))))}
const ell=(p,c,R,ax)=>{const q=mv(T(R),sub(p,c));return Math.hypot(q[0]/ax[0],q[1]/ax[1],q[2]/ax[2])};
function wrist(r,s){const sg=s==='R'?-1:1,f=unit(sub(r['wr'+s],r['el'+s])),Rh=r['Rh'+s],fx=mv(T(Rh),f);let h=cross(unit(sub(r['el'+s],r['sh'+s])),f);h=len(h)>.05?unit(h):mul(unit(cross(f,mul(r['en'+s],-1))),-1);
 const z=col(Rh,2),d=unit(sub(z,mul(f,dot(z,f)))),n0=mul(h,-sg);return{flex:deg(Math.atan2(fx[2],fx[1])),side:deg(Math.atan2(sg*fx[0],Math.hypot(fx[1],fx[2]))),turn:deg(Math.atan2(dot(cross(n0,d),f)*-sg,dot(n0,d)))}}
const SIDE={R:'right',L:'left'},LIMB=[['hi','kn',.076,'thigh'],['kn','an',.056,'shin'],['an','to',.045,'foot'],['sh','el',.052,'upper arm'],['el','wr',.045,'forearm']];
// every clearance that can go wrong: text -> metres to spare (negative = into each other). The editor compares it with the same list of the pose it started from.
function clearances(r){const o={},put=(k,d)=>{if(!(k in o)||d<o[k])o[k]=d},pts=(a,b,n)=>Array.from({length:n},(_,i)=>mix(a,b,i/(n-1))),cc=r.C([0,.005,.40]),body=[[r.head,r.Rhead,[.088,.11,.135],'head'],[cc,r.Rch,[.145,.11,.19],'chest'],[add(r.pel,mv(r.Rpel,[0,0,.05])),r.Rpel,[.16,.115,.13],'hips'],[r.neck,r.Rch,[.06,.06,.06],'neck']];
 for(const p of pts(r.pommel,r.tip,28))for(const[c,R,ax,n]of body)put(`The sword runs into the ${n}`,(ell(p,c,R,ax)-1)*Math.min(...ax));
 for(const s of'RL')for(const[a,b,w,n]of LIMB){const A=n==='foot'?add(r[a+s],[0,0,-.03]):r[a+s];put(`The sword runs into the ${SIDE[s]} ${n}`,segd(A,r[b+s],n==='forearm'?r.cross:r.pommel,r.tip)-w-.006);
  if(n==='forearm')for(const p of pts(r[a+s],r[b+s],6))for(const[c,R,ax,m]of body)if(m!=='neck')put(`The ${SIDE[s]} forearm runs into the ${m}`,(ell(p,c,R,ax.map(x=>x+.04))-1)*Math.min(...ax));
  if(n==='forearm')for(const q of'RL')put(`The ${SIDE[s]} forearm runs into the ${SIDE[q]} thigh`,segd(mix(r['hi'+q],r['kn'+q],.35),r['kn'+q],r[a+s],r[b+s])-.12)}
 put('The forearms run into each other',segd(r.elR,mix(r.elR,r.wrR,.85),r.elL,mix(r.elL,r.wrL,.85))-.088);for(const[s,q]of['RL','LR'])put(`The ${SIDE[q]} forearm runs into the ${SIDE[s]} upper arm`,segd(r['sh'+s],r['el'+s],mix(r['el'+q],r['wr'+q],.05),r['wr'+q])-.095);
 put('The shins run into each other',segd(r.knR,r.anR,r.knL,r.anL)-.11);put('The thighs run into each other',segd(mix(r.hiR,r.knR,.6),r.knR,mix(r.hiL,r.knL,.6),r.knL)-.14);put('The feet stand on each other',segd(r.anR,r.toR,r.anL,r.toL)-.085);
 put('The point is below the floor',r.tip[2]);put('The pommel is below the floor',r.pommel[2]-.02);for(const s of'RL')put(`The ${SIDE[s]} knee is below the floor`,r['kn'+s][2]-.055);return o}
// second man into the first man's space
const place=(v,[x,y,a])=>{const c=Math.cos(a),s=Math.sin(a);return[c*v[0]-s*v[1]+x,s*v[0]+c*v[1]+y,v[2]]};
const project=(m,pt)=>{const s=m.s*Math.exp(m.p[O.cam]);return[(m.p[O.cam+1]+pt[0])*s/m.k,-(m.p[O.cam+2]+pt[2]*Math.cos(EL)+pt[1]*Math.sin(EL))*s/m.k]};
const over=r=>({armR:r.ovR,armL:r.ovL,legR:Math.max(0,len(sub(r.hiR,r.anR))-.8215),legL:Math.max(0,len(sub(r.hiL,r.anL))-.8215),foldR:Math.max(0,.13-len(sub(r.shR,r.wrR)),.2-len(sub(r.hiR,r.anR))),foldL:Math.max(0,.13-len(sub(r.shL,r.wrL)),.2-len(sub(r.hiL,r.anL)))});      // too long, or folded further than an elbow or knee goes
const K={N,O,J,NECK,HEADJ,POMMEL,BLADE,TOE_Y,TOE_Z,SHO,CLAV,add,sub,mul,dot,cross,len,unit,mix,mv,T,mm,col,cols,rz,rv,logR,quat,fromQuat,clip,rad,deg,ikAxes,swordAxes,footLift,heelAir,lifted,fk,frames,BONES,com,balance,wrist,clearances,segd,place,project,over};
if(typeof module!=='undefined')module.exports=K;else root.K=K})(this);
return module.exports})();

const QUATS = ['Rpel', 'S0', 'S1', 'S2', 'Rhead', 'Rs', 'clR', 'clL', 'GR', 'GL'];
const VECS = ['pel', 'cross', 'offR', 'offL', 'enR', 'enL', 'kpR', 'kpL', 'anR', 'anL', 'ftR', 'ftL', 'lf'];
const WORLD = ['pel', 'cross', 'anR', 'anL'];
const SIZE = QUATS.length * 4 + VECS.length * 3, NQ = QUATS.length * 4;
const at = (name) => NQ + VECS.indexOf(name) * 3;
const HIP = 0.098, THIGH = 0.425, SHIN = 0.41, UARM = 0.285, FARM = 0.25, SPINE = [0.095, 0.185, 0.275];

const qmul = (a, b) => [
  a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1],
  a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0],
  a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3],
  a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2],
];
const conj = (q) => [-q[0], -q[1], -q[2], q[3]];

function decode(move) {
  const text = atob(move.data), bytes = Uint8Array.from(text, (c) => c.charCodeAt(0)), ints = new Int16Array(bytes.buffer), f = new Float32Array(ints.length);
  for (let i = 0; i < ints.length; i++) f[i] = i % SIZE < NQ ? ints[i] / 32767 : ints[i] / 5000;
  for (let i = SIZE; i < f.length; i += SIZE)
    for (let q = 0; q < NQ; q += 4) {
      let d = 0;
      for (let k = 0; k < 4; k++) d += f[i + q + k] * f[i - SIZE + q + k];
      if (d < 0) for (let k = 0; k < 4; k++) f[i + q + k] *= -1;
    }
  return f;
}

function sample(f, seconds, fps) {
  const last = f.length / SIZE - 1, x = Math.min(Math.max(seconds * fps, 0), last), i = Math.min(Math.floor(x), last - 1), u = x - i, out = new Float64Array(SIZE);
  const a = Math.max(i - 1, 0) * SIZE, b = i * SIZE, c = (i + 1) * SIZE, d = Math.min(i + 2, last) * SIZE;
  const wa = ((2 - u) * u - 1) * u / 2, wb = ((3 * u - 5) * u * u + 2) / 2, wc = ((4 - 3 * u) * u + 1) * u / 2, wd = (u - 1) * u * u / 2;
  for (let k = 0; k < SIZE; k++) out[k] = wa * f[a + k] + wb * f[b + k] + wc * f[c + k] + wd * f[d + k];
  return tidy(out);
}

function tidy(p) {
  for (let q = 0; q < NQ; q += 4) {
    const l = Math.hypot(p[q], p[q + 1], p[q + 2], p[q + 3]);
    for (let k = 0; k < 4; k++) p[q + k] /= l;
  }
  return p;
}

function moved(p, x, y) {
  const o = Float64Array.from(p);
  WORLD.forEach((name) => { o[at(name)] += x; o[at(name) + 1] += y; });
  return o;
}

function join(before, guard, after) {
  const o = new Float64Array(SIZE);
  for (let q = 0; q < NQ; q += 4) {
    const r = qmul(qmul([...after.slice(q, q + 4)], conj([...guard.slice(q, q + 4)])), [...before.slice(q, q + 4)]);
    for (let k = 0; k < 4; k++) o[q + k] = r[k];
  }
  for (let k = NQ; k < SIZE; k++) o[k] = before[k] + after[k] - guard[k];
  return tidy(o);
}

function bend(S, W, a, b, n) {
  const v = K.sub(W, S), d = K.len(v), u = K.mul(v, 1 / d), e = Math.min(d, (a + b) * 0.9995), c = Math.min(1, Math.max(-1, (a * a + e * e - b * b) / (2 * a * e))), p = K.unit(K.sub(n, K.mul(u, K.dot(n, u))));
  return [K.add(S, K.mul(K.add(K.mul(u, c), K.mul(p, Math.sqrt(1 - c * c))), a)), p];
}

function skeleton(p) {
  const M = {}, V = {}, r = {};
  QUATS.forEach((name, i) => { M[name] = K.fromQuat([...p.slice(i * 4, i * 4 + 4)]); });
  VECS.forEach((name, i) => { V[name] = [...p.slice(NQ + i * 3, NQ + i * 3 + 3)]; });
  r.Rpel = M.Rpel; r.pel = V.pel; r.Rsp = []; r.Jsp = [];
  let R = M.Rpel, q = V.pel, prev = 0;
  SPINE.forEach((z, i) => { q = K.add(q, K.mul(K.col(R, 2), z - prev)); prev = z; R = K.mm(R, M[`S${i}`]); r.Rsp.push(R); r.Jsp.push(q); });
  const C = (v) => K.add(q, K.mv(R, K.sub(v, [0, 0, SPINE[2]])));
  r.Rch = R; r.neck = C([0, 0, K.NECK]); r.Rhead = M.Rhead;
  r.headj = K.add(r.neck, K.mul(K.unit(K.add(K.col(R, 2), K.col(M.Rhead, 2))), K.HEADJ - K.NECK));
  r.head = K.add(r.headj, K.mul(K.col(M.Rhead, 2), 0.742 - K.HEADJ));
  r.Rs = M.Rs; r.cross = V.cross; r.tip = K.add(V.cross, K.mul(K.col(M.Rs, 2), K.BLADE)); r.pommel = K.sub(V.cross, K.mul(K.col(M.Rs, 2), K.POMMEL)); r.lf = V.lf.slice(0, 2);
  ['R', 'L'].forEach((s, i) => {
    const g = i ? 1 : -1, mirror = (v) => [g * v[0], v[1], v[2]], Rc = K.mm(R, M[`cl${s}`]), c0 = C(mirror(K.CLAV)), S = K.add(c0, K.mv(Rc, mirror(K.sub(K.SHO, K.CLAV)))), W = K.add(V.cross, K.mv(M.Rs, V[`off${s}`]));
    r[`Rcl${s}`] = Rc; r[`cl${s}`] = c0; r[`sh${s}`] = S; r[`wr${s}`] = W; r[`Rh${s}`] = K.mm(M.Rs, M[`G${s}`]); r[`ha${s}`] = K.add(W, K.mul(K.col(r[`Rh${s}`], 1), 0.085));
    [r[`el${s}`], r[`en${s}`]] = bend(S, W, UARM, FARM, K.mv(R, V[`en${s}`]));
    const ft = K.unit([V[`ft${s}`][0], V[`ft${s}`][1], 0]), [Rf, Rt] = K.footLift(ft, r.lf[i]), hip = K.add(V.pel, K.mul(K.col(M.Rpel, 0), g * HIP));
    let A = V[`an${s}`];
    const reach = K.sub(A, hip), d = K.len(reach);
    if (d > (THIGH + SHIN) * 0.9995) A = K.add(hip, K.mul(reach, (THIGH + SHIN) * 0.9995 / d));
    r[`ft${s}`] = ft; r[`an${s}`] = A; r[`Rf${s}`] = Rf; r[`Rt${s}`] = Rt; r[`hi${s}`] = hip; r[`ball${s}`] = K.add(A, K.mv(Rf, [0, K.TOE_Y, K.TOE_Z]));
    r[`to${s}`] = K.add(K.add(r[`ball${s}`], K.mul(ft, 0.15 - K.TOE_Y)), [0, 0, -(0.05 + K.TOE_Z)]);
    [r[`kn${s}`], r[`kp${s}`]] = bend(hip, A, THIGH, SHIN, V[`kp${s}`]);
  });
  return r;
}

const FLOW = 0.3, STOP = 0.5, LEAD = 0.6;

function chain(flow, start, ids, through = true) {
  const clips = [];
  let t = LEAD, x = 0, y = 0;
  ids.forEach((id, i) => {
    const m = flow.moves[id];
    m.f ??= decode(m);
    if (i) t += through ? -(flow.tight?.[`${ids[i - 1]}>${id}`] ?? FLOW) : STOP;
    clips.push({ id, m, start: t, end: t + m.length, x, y });
    t += m.length; x += m.shift[0]; y += m.shift[1];
  });
  const rest = flow.guards[start].f ??= decode(flow.guards[start]);
  return { clips, length: t, rest, end: [x, y] };
}

function numbers(c, t, fps) {
  if (!c.clips.length) return c.rest;
  const world = (k, time) => moved(sample(k.m.f, time, fps), k.x, k.y);
  let i = c.clips.findLastIndex((k) => t >= k.start);
  if (i < 0) return world(c.clips[0], 0);
  const now = c.clips[i], before = c.clips[i - 1];
  if (!before || t >= before.end) return world(now, t - now.start);
  return join(world(before, t - before.start), world(now, 0), world(now, t - now.start));
}

export default { K, decode, sample, moved, join, skeleton, chain, numbers, SIZE, FLOW };
