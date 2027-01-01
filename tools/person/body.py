"""The drawn body: read from MakeHuman's files, its shares of the bones worked out, and fitted to Tekton's skeleton."""
import os
import numpy as np
from surface import *

from choices import *

def load(source):
    v=[];g='';faces={};
    for l in open(os.path.join(source,'base.obj')):
        if l.startswith('v '): v.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('g '): g=l.split()[1]
        elif l.startswith('f '): faces.setdefault(g,[]).append([int(t.split('/')[0])-1 for t in l.split()[1:]])
    return np.array(v),faces
def target(source,n,count):
    d=np.zeros((count,3))
    for l in open(os.path.join(source,n+'.target')):
        if l[0]=='#' or not l.strip(): continue
        t=l.split(); d[int(t[0])]=[float(x) for x in t[1:4]]
    return d
def person(source,woman,muscle):
    v,f=load(source); s='female' if woman else 'male'; n=len(v)
    v=v+sum(target(source,f'{e}-{s}-young',n) for e in PEOPLES)/len(PEOPLES)
    v=v+(1-muscle)*target(source,f'universal-{s}-young-averagemuscle-averageweight',n)+muscle*target(source,f'universal-{s}-young-maxmuscle-averageweight',n)
    v=np.stack([v[:,0],-v[:,2],v[:,1]],1)*100
    used=np.unique(np.concatenate([np.array(q) for q in f['body']]))
    lo,hi=v[used,2].min(),v[used,2].max()
    v[:,2]-=lo; v*=1750/(hi-lo)
    joints={k[6:]:v[np.unique(np.array(q))].mean(0) for k,q in f.items() if k.startswith('joint-')}
    return v,f,joints
def measures(w): return {k:H*v for k,v in MEASURES[w].items()}
# main bones: name -> segments
FING=[(f,s) for f in range(1,6) for s in range(1,4)]
CENTRE=['pelvis','lower','upper','neck']
LIMB=['clav','uarm','farm','hand']+[f'f{f}{s}' for f,s in FING]+['thigh','shin','foot','toes']
BONES=CENTRE+['l_'+b for b in LIMB]+['r_'+b for b in LIMB]
BI={b:i for i,b in enumerate(BONES)}
def spine_points(j,w):
    m=(j['l-upper-leg']+j['r-upper-leg'])/2; sh=(j['l-shoulder']+j['r-shoulder'])/2
    g=measures(w); k=(sh[2]-m[2])/g['collar']      # our spine's joints, at the body's own size
    at=lambda z: np.array([0, np.interp(z*k+m[2],[m[2],(m[2]+sh[2])/2,sh[2]],[m[1],m[1]*.5+sh[1]*.5+12,sh[1]+15]), m[2]+z*k])
    return m,at(g['waist']),at(g['chest']),np.array([0,j['neck'][1],m[2]+g['neck']*k])
def segments(j,w):
    m,ls,us,nk=spine_points(j,w); out={'pelvis':[(j['l-upper-leg'],j['r-upper-leg']),(m,ls)],'lower':[(ls,us)],'upper':[(us,nk)],'neck':[(nk,j['head-2'])]}
    for s in 'lr':
        J=lambda n:j[f'{s}-{n}']
        out[s+'_clav']=[(J('clavicle'),J('scapula')*.6+J('shoulder')*.4)]
        out[s+'_uarm']=[(J('shoulder'),J('elbow'))]; out[s+'_farm']=[(J('elbow'),J('hand'))]
        out[s+'_hand']=[(J('hand'),J(f'finger-{f}-1')) for f in range(2,6)]
        for f,k in FING: out[f'{s}_f{f}{k}']=[(J(f'finger-{f}-{k}'),J(f'finger-{f}-{k+1}'))]
        out[s+'_thigh']=[(J('upper-leg'),J('knee'))]; out[s+'_shin']=[(J('knee'),J('ankle'))]
        out[s+'_foot']=[(J('ankle'),J('toe-3-1'))]; out[s+'_toes']=[(J('toe-3-1'),J('toe-3-4'))]
    return out
def seg_dist(P,a,b):
    t=np.clip((P-a)@(b-a)/((b-a)@(b-a)),0,1); return np.linalg.norm(P-(a+t[:,None]*(b-a)),axis=1)
def heat(V,F,j,w,c=1.0):
    n=len(V); L=np.zeros((n,n)); area=np.zeros(n)
    for k in range(3):
        a,b,o=F[:,k],F[:,(k+1)%3],F[:,(k+2)%3]; u,q=V[a]-V[o],V[b]-V[o]; cr=np.linalg.norm(np.cross(u,q),axis=1)
        cot=np.clip((u*q).sum(1)/np.maximum(cr,1e-9),.02,20)/2; np.add.at(L,(a,b),-cot); np.add.at(L,(b,a),-cot); np.add.at(L,(a,a),cot); np.add.at(L,(b,b),cot)
        np.add.at(area,a,cr/6)
    seg=segments(j,w); D=np.stack([np.min([seg_dist(V,a,b) for a,b in seg[x]],0) for x in BONES],1)
    d=D.min(1); near=(D<=d[:,None]*1.0001).astype(float); near/=near.sum(1,keepdims=True)
    h=c*area/np.maximum(d,3)**2; L[np.arange(n),np.arange(n)]+=h
    return np.linalg.solve(L,near*h[:,None])
def paired(source,used):
    """The mirror image of each corner"""
    base,_=load(source); b=np.stack([base[used,0],-base[used,2],base[used,1]],1)*100; mir=np.empty(len(used),int)
    for i in range(0,len(b),300): mir[i:i+300]=((b[i:i+300,None]*[-1,1,1]-b[None])**2).sum(2).argmin(1)
    return mir
def faced(V,j,f,v,tri,E,keep):
    """A head whose face is laid smooth, with `keep` of its softened relief put back"""
    eye=(j['l-eye']+j['r-eye'])/2; top,low=eye[2]+FACE['up'],eye[2]-FACE['down']
    oval=lambda P: (np.abs(P[:,0]/FACE['wide'])**FACE['square']+np.abs((P[:,2]-(top+low)/2)/((top-low)/2))**FACE['square'])**(1/FACE['square'])
    on=enclosed((oval(V)<1)&(V[:,1]<eye[1]+FACE['deep']),E)
    plain=filled(V,tri,E,on,TIGHT)
    if keep==0: return plain
    eyes=np.concatenate([np.array(f[g]) for g in('helper-l-eye','helper-r-eye')]); eyes=np.concatenate([eyes[:,[0,1,2]],eyes[:,[0,2,3]]])
    was=relief([(V,tri),(v,eyes)],plain[on],BLUR); now=relief([(plain,tri)],plain[on],BLUR); out=plain.copy(); out[on,1]+=keep*(was-now)*ease(1.,.7,oval(plain[on])); return out
def weighed(source):
    """Both builds with every corner's shares of the main bones, the same on the left and on the right"""
    out=[person(source,w,MUSCLE[w]) for w in(0,1)]; f=out[0][1]
    every,all_q=np.unique(np.array(f['body']),return_inverse=True); all_q=all_q.reshape(-1,4); all_mir=paired(source,every)
    all_tri=np.concatenate([all_q[:,[0,1,2]],all_q[:,[0,2,3]]]); all_E=edges(all_tri); whole=[]
    for v,_,j in out:
        V=v[every]; V=(V+V[all_mir]*[-1,1,1])/2
        for k in list(j):
            if k.startswith('l-') and 'r'+k[1:] in j:
                p=(j[k]+j['r'+k[1:]]*[-1,1,1])/2; j[k]=p; j['r'+k[1:]]=p*[-1,1,1]
            elif not k.startswith('r-'): j[k]=j[k]*[0,1,1]
        whole.append((V,j,v))
    # the shares are worked out below the jaw, and what is above it goes with the head
    V,j,_=whole[0]; Q=all_q[V[all_q,2].min(1)<j['neck'][2]+HEAD_FROM]; used,inv=np.unique(Q,return_inverse=True); Q=inv.reshape(Q.shape); tri=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]])
    at=-np.ones(len(every),int); at[used]=np.arange(len(used)); mir=at[all_mir[used]]; swap=[BI[('r_' if x[0]=='l' else 'l_')+x[2:]] if x[1]=='_' else i for i,x in enumerate(BONES)]
    people=[]; ws=[]
    for w,(V,j,_) in enumerate(whole):
        people.append((V[used],j)); x=heat(V[used],tri,j,w,PULL); ws.append((x+x[mir][:,swap])/2)
    X=(ws[0]+ws[1])/2; E=np.unique(np.sort(np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]),1),axis=0)
    rest=np.zeros(len(X))
    for b,lo,hi in REACH:
        for s in 'lr':
            d=sum(np.min([seg_dist(P,*g) for g in segments(J,w)[s+'_'+b]],0) for w,(P,J) in enumerate(people))/2
            i=BI[s+'_'+b]; k=X[:,i]*ease(hi,lo,d); rest+=X[:,i]-k; X[:,i]=k
    X[:,:4]+=rest[:,None]*(X[:,:4]+1e-6)/(X[:,:4]+1e-6).sum(1,keepdims=True)
    body=np.clip(X[:,:4].sum(1)*4,0,1)*(1-X[:,3]); n=np.bincount(E.ravel(),minlength=len(X))[:,None]
    for _ in range(SMOOTH):
        s=np.zeros_like(X); np.add.at(s,E[:,0],X[E[:,1]]); np.add.at(s,E[:,1],X[E[:,0]]); X+=(s/n-X)*.5*body[:,None]
    X=(X+X[mir][:,swap])/2; X/=X.sum(1,keepdims=True); full=np.zeros((len(every),X.shape[1])); full[:,BI['neck']]=1; full[used]=X
    return [(faced(V,j,f,v,all_tri,all_E,RELIEF[FACES]),j) for V,j,v in whole],all_q,full
# ---------- the body made as long as our bones are, in a space whose origin is the pelvis
def fitted(V,j,X,w):
    m=measures(w); hip=(j['l-upper-leg']+j['r-upper-leg'])/2; sh=(j['l-shoulder']+j['r-shoulder'])/2
    kz=m['collar']/(sh[2]-hip[2]); shear=(.012*H-(sh[1]-hip[1]))/(sh[2]-hip[2]); kx=m['shoulder']/j['l-shoulder'][0]
    def trunk(P):
        r=P-hip; return np.stack([r[...,0]*kx,r[...,1]+shear*r[...,2],r[...,2]*np.where(r[...,2]>0,kz,1)],-1)
    out=X[:,:4].sum(1)[:,None]*trunk(V); J={}; B={}
    J['c0']=trunk(j['l-clavicle']); J['eye']=trunk((j['l-eye']+j['r-eye'])/2)
    for s,g in(('l',1),('r',-1)):
        G=np.array([g,1,1]); q=lambda n:j[f'{s}-{n}']
        sj=np.array([g*m['shoulder'],.012*H,m['collar']]); hj=np.array([g*m['hip'],0,0])
        dua=unit(q('elbow')-q('shoulder')); dfa=unit(q('hand')-q('elbow')); dth=unit(q('knee')-q('upper-leg')); dsh=unit(q('ankle')-q('knee'))
        ej=sj+dua*m['upper_arm']; wj=ej+dfa*m['forearm']; kj=hj+dth*m['thigh']; aj=kj+dsh*m['shin']
        fw=unit((q('toe-3-1')-q('ankle'))*[1,1,0])
        def limb(name,o,o2,d,long,lat):
            r=V-o; a=(r@d)[:,None]
            return X[:,BI[s+'_'+name]][:,None]*(o2+d*a*long+(r-a*d)*lat)
        L=lambda a,b:np.linalg.norm(q(a)-q(b))
        out+=X[:,BI[s+'_clav']][:,None]*(trunk(V))
        out+=limb('uarm',q('shoulder'),sj,dua,m['upper_arm']/L('shoulder','elbow'),1.0)+limb('farm',q('elbow'),ej,dfa,m['forearm']/L('elbow','hand'),1.0)
        hs=HANDS[w]
        for n in ['hand']+[f'f{a}{b}' for a,b in FING]: out+=limb(n,q('hand'),wj,dfa,hs,hs)
        out+=limb('thigh',q('upper-leg'),hj,dth,m['thigh']/L('upper-leg','knee'),1.0)+limb('shin',q('knee'),kj,dsh,m['shin']/L('knee','ankle'),1.0)
        for n in('foot','toes'): out+=limb(n,q('ankle'),aj,np.array([0,0,-1.]),1.0,1.0)
        # frames: the columns are a part's own x, y and z
        fr=lambda x,z: np.stack([x,np.cross(z,x),z],1)
        x=-unit(np.cross(dua,dfa)); ua=fr(x,-dua); fa=fr(x,-dfa)
        kn=[q(f'finger-{f}-1') for f in range(2,6)]; dh=unit(sum(kn)/4-q('hand')); th=kn[0]-kn[3]; th=unit(th-dh*(th@dh)); hy=-th; hz=-dh; ha=np.stack([np.cross(hy,hz),hy,hz],1)
        hyf=unit(hy-dfa*(hy@dfa)); fa1=np.stack([np.cross(hyf,-dfa),hyf,-dfa],1)
        ly=lambda d: -unit(fw-d*(fw@d)); lf=lambda d: np.stack([np.cross(ly(d),-d),ly(d),-d],1)
        J.update({s+'sh':sj,s+'el':ej,s+'wr':wj,s+'hi':hj,s+'kn':kj,s+'an':aj,s+'c0':J['c0']*G})
        J[s+'dua'],J[s+'dfa'],J[s+'dth'],J[s+'dsh']=dua,dfa,dth,dsh
        for f,k in FING: J[f'{s}f{f}{k}']=wj+dfa*0+hs*(q(f'finger-{f}-{k}')-q('hand'))
        for f in range(1,6): J[f'{s}f{f}4']=wj+hs*(q(f'finger-{f}-4')-q('hand'))
        B.update({s+'ua':ua,s+'fa0':fa,s+'fa1':fa1,s+'ha':ha,s+'th':lf(dth),s+'sn':lf(dsh),s+'fo':lf(np.array([0,0,-1.])) })
    return out,J,B
