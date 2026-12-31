"""The drawn body: read from MakeHuman's files, its shares of the bones worked out, and fitted to Tekton's skeleton."""
import os
import numpy as np
from surface import *

H=1750.                                  # the height everything is made for, in millimetres
MUSCLE=(.7,.4)                           # how far from average to most muscle, the man and the woman
HANDS=(.95,1.03)
THIGH_OUT=11.0                           # how far apart the hips are set, so that thighs do not run into each other
PULL=4.0                                 # how strongly a corner goes with its nearest bone
SMOOTH=8                                 # rounds of smoothing over the trunk
REACH=[('uarm',62,120),('clav',70,190),('thigh',100,165)]   # where a limb's hold on the trunk begins to end, and ends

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
    v=v+sum(target(source,f'{e}-{s}-young',n) for e in('caucasian','asian','african'))/3
    v=v+(1-muscle)*target(source,f'universal-{s}-young-averagemuscle-averageweight',n)+muscle*target(source,f'universal-{s}-young-maxmuscle-averageweight',n)
    v=np.stack([v[:,0],-v[:,2],v[:,1]],1)*100
    used=np.unique(np.concatenate([np.array(q) for q in f['body']]))
    lo,hi=v[used,2].min(),v[used,2].max()
    v[:,2]-=lo; v*=1750/(hi-lo)
    joints={k[6:]:v[np.unique(np.array(q))].mean(0) for k,q in f.items() if k.startswith('joint-')}
    return v,f,joints
def measures(w): return dict(hip=H*(.051 if w else .050),shoulder=H*(.097 if w else .107),thigh=H*.245,shin=H*.246,ankle=H*.039,ball=H*.074,toe=H*.010,ua=H*.186,fa=H*.146)
# main bones: name -> segments
FING=[(f,s) for f in range(1,6) for s in range(1,4)]
CENTRE=['pelvis','lower','upper','neck']
LIMB=['clav','uarm','farm','hand']+[f'f{f}{s}' for f,s in FING]+['thigh','shin','foot','toes']
BONES=CENTRE+['l_'+b for b in LIMB]+['r_'+b for b in LIMB]
BI={b:i for i,b in enumerate(BONES)}
def spine_points(j,w):
    m=(j['l-upper-leg']+j['r-upper-leg'])/2; sh=(j['l-shoulder']+j['r-shoulder'])/2
    k=(sh[2]-m[2])/(H*.269)               # our spine's joints, at the body's own size
    at=lambda z: np.array([0, np.interp(z*H*k+m[2],[m[2],(m[2]+sh[2])/2,sh[2]],[m[1],m[1]*.5+sh[1]*.5+12,sh[1]+15]), m[2]+z*H*k])
    return m,at(.060),at(.150),np.array([0,j['neck'][1],m[2]+.305*H*k])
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
def weighed(source):
    """Both builds with every corner's shares of the main bones, the same on the left and on the right"""
    out={}
    for w in(0,1):
        v,f,j=person(source,w,MUSCLE[w]); Q=np.array(f['body'])
        out[w]=(v,j)
    # what is above the jaw goes
    v,j=out[0]; keep=np.array([v[q,2].min()<j['neck'][2]+75 for q in Q]); Q=Q[keep]
    used,inv=np.unique(Q,return_inverse=True); Q=inv.reshape(Q.shape); tri=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]])
    # the mirror image of each corner
    mir=np.empty(len(used),int)
    base,_=load(source); b=np.stack([base[used,0],-base[used,2],base[used,1]],1)*100
    for i in range(0,len(b),1000): mir[i:i+1000]=((b[i:i+1000,None]*[-1,1,1]-b[None])**2).sum(2).argmin(1)
    ws=[]
    swap=[BI[('r_' if x[0]=='l' else 'l_')+x[2:]] if x[1]=='_' else i for i,x in enumerate(BONES)]
    people=[]
    for w in(0,1):
        v,j=out[w]; V=v[used]; V=(V+V[mir]*[-1,1,1])/2
        for k in list(j):
            if k.startswith('l-') and 'r'+k[1:] in j:
                p=(j[k]+j['r'+k[1:]]*[-1,1,1])/2; j[k]=p; j['r'+k[1:]]=p*[-1,1,1]
            elif not k.startswith('r-'): j[k]=j[k]*[0,1,1]
        people.append((V,j)); x=heat(V,tri,j,w,PULL); ws.append((x+x[mir][:,swap])/2)
    X=(ws[0]+ws[1])/2; E=np.unique(np.sort(np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]),1),axis=0)
    ease=lambda a,b,d: (lambda u:1-u*u*(3-2*u))(np.clip((d-a)/(b-a),0,1))
    rest=np.zeros(len(X))
    for b,lo,hi in REACH:
        for s in 'lr':
            d=sum(np.min([seg_dist(P,*g) for g in segments(J,w)[s+'_'+b]],0) for w,(P,J) in enumerate(people))/2
            i=BI[s+'_'+b]; k=X[:,i]*ease(lo,hi,d); rest+=X[:,i]-k; X[:,i]=k
    X[:,:4]+=rest[:,None]*(X[:,:4]+1e-6)/(X[:,:4]+1e-6).sum(1,keepdims=True)
    body=np.clip(X[:,:4].sum(1)*4,0,1)*(1-X[:,3]); n=np.bincount(E.ravel(),minlength=len(X))[:,None]
    for _ in range(SMOOTH):
        s=np.zeros_like(X); np.add.at(s,E[:,0],X[E[:,1]]); np.add.at(s,E[:,1],X[E[:,0]]); X+=(s/n-X)*.5*body[:,None]
    X=(X+X[mir][:,swap])/2; X/=X.sum(1,keepdims=True)
    return people,Q,X
# ---------- the body made as long as our bones are, in a space whose origin is the pelvis
def fitted(V,j,X,w):
    m=measures(w); hip=(j['l-upper-leg']+j['r-upper-leg'])/2; sh=(j['l-shoulder']+j['r-shoulder'])/2
    kz=.269*H/(sh[2]-hip[2]); shear=(.012*H-(sh[1]-hip[1]))/(sh[2]-hip[2]); kx=m['shoulder']/j['l-shoulder'][0]
    def trunk(P):
        r=P-hip; return np.stack([r[...,0]*kx,r[...,1]+shear*r[...,2],r[...,2]*np.where(r[...,2]>0,kz,1)],-1)
    out=X[:,:4].sum(1)[:,None]*trunk(V); J={}; B={}
    J['c0']=trunk(j['l-clavicle'])
    for s,g in(('l',1),('r',-1)):
        G=np.array([g,1,1]); q=lambda n:j[f'{s}-{n}']
        sj=np.array([g*m['shoulder'],.012*H,.269*H]); hj=np.array([g*m['hip'],0,0])
        dua=unit(q('elbow')-q('shoulder')); dfa=unit(q('hand')-q('elbow')); dth=unit(q('knee')-q('upper-leg')); dsh=unit(q('ankle')-q('knee'))
        ej=sj+dua*m['ua']; wj=ej+dfa*m['fa']; kj=hj+dth*m['thigh']; aj=kj+dsh*m['shin']
        fw=unit((q('toe-3-1')-q('ankle'))*[1,1,0])
        def limb(name,o,o2,d,long,lat,off=0*G):
            r=V-o; a=(r@d)[:,None]; t=np.clip(a/np.linalg.norm(q('knee')-q('upper-leg')),0,1)
            return X[:,BI[s+'_'+name]][:,None]*(o2+d*a*long+(r-a*d)*lat+off*(1-t))
        L=lambda a,b:np.linalg.norm(q(a)-q(b))
        out+=X[:,BI[s+'_clav']][:,None]*(trunk(V))
        out+=limb('uarm',q('shoulder'),sj,dua,m['ua']/L('shoulder','elbow'),1.0)+limb('farm',q('elbow'),ej,dfa,m['fa']/L('elbow','hand'),1.0)
        hs=HANDS[w]
        for n in ['hand']+[f'f{a}{b}' for a,b in FING]: out+=limb(n,q('hand'),wj,dfa,hs,hs)
        out+=limb('thigh',q('upper-leg'),hj,dth,m['thigh']/L('upper-leg','knee'),0.97,np.array([g*THIGH_OUT,0,0]))+limb('shin',q('knee'),kj,dsh,m['shin']/L('knee','ankle'),1.0)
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
