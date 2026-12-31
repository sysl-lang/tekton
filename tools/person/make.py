"""Makes person.bin, the body of a man and of a woman that Tekton bends, from MakeHuman's base mesh and targets (README.md).

    python3 make.py <folder with the source files> <person.bin>
"""
import sys
import numpy as np
from surface import *
from body import *

SLEEVE,SHORTS=.52,.60                    # where the hems are, along the upper arm and the thigh
HEM,NECKLINE,NECKSLOPE,NECKTOP=62.,548.,.55,606.
TIGHT=30.                                # how soon a smoothed patch forgets the shape it had
FALL=.10                                 # how far cloth comes in as it hangs, by the height it falls

def qm(R):
    """3x3 to quaternion"""
    t=np.trace(R)
    if t>0: s=np.sqrt(t+1)*2; q=[s/4,(R[2,1]-R[1,2])/s,(R[0,2]-R[2,0])/s,(R[1,0]-R[0,1])/s]
    else:
        i=int(np.argmax(np.diag(R))); j,k=(i+1)%3,(i+2)%3; s=np.sqrt(1+R[i,i]-R[j,j]-R[k,k])*2; q=[0]*4; q[0]=(R[k,j]-R[j,k])/s; q[1+i]=s/4; q[1+j]=(R[j,i]+R[i,j])/s; q[1+k]=(R[k,i]+R[i,k])/s
    return np.array(q)
# The bones as `figure/person.sysl` has them: the ground's, and each part's in the order of the skeleton, then the fingers.
UA,FA,TH=3,4,3
SIDE=['clav','sh5','ua0','ua1','ua2','el5','el','fa0','fa1','fa2','fa3','wr5','ha','hip5','th0','th1','th2','kn5','sn','fo','to']
FINGERS=[f'f{f}{k}' for f in range(1,6) for k in range(4)]
VB=CENTRE+['l_'+b for b in SIDE]+['r_'+b for b in SIDE]+['l_'+b for b in FINGERS]+['r_'+b for b in FINGERS]; VI={b:i for i,b in enumerate(VB)}
def shares(X,V,J):
    """the main bones' shares passed on to the bones that bend and turn by halves"""
    Y=np.zeros((len(X),len(VB))); X=X.copy()
    for b in CENTRE: Y[:,VI[b]]=X[:,BI[b]]
    for s in 'lr':
        x=lambda n:X[:,BI[s+'_'+n]].copy(); cl,ua,fa,ha,th,sn=x('clav'),x('uarm'),x('farm'),x('hand'),x('thigh'),x('shin')
        def pair(a,b,name,part=1.0):
            m=np.minimum(a,b)*part
            Y[:,VI[s+'_'+name]]+=2*m; a-=m; b-=m
        tu=np.clip(((V-J[s+'sh'])@J[s+'dua'])/np.linalg.norm(J[s+'el']-J[s+'sh']),0,1); tf=np.clip(((V-J[s+'el'])@J[s+'dfa'])/np.linalg.norm(J[s+'wr']-J[s+'el']),0,1); tt=np.clip(((V-J[s+'hi'])@J[s+'dth'])/np.linalg.norm(J[s+'kn']-J[s+'hi']),0,1)
        up=Y[:,VI['upper']]; pair(cl,ua,'sh5'); pair(up,ua,'sh5'); Y[:,VI['upper']]=up
        pe=Y[:,VI['pelvis']]; pair(pe,th,'hip5'); Y[:,VI['pelvis']]=pe
        pair(ua,fa,'el5'); pair(fa,ha,'wr5'); pair(th,sn,'kn5')
        def spread(w,t,name,n):
            u=np.clip(t,0,1)*(n-1); i=np.minimum(u.astype(int),n-2); f=u-i
            for k in range(n): Y[:,VI[f'{s}_{name}{k}']]+=w*((i==k)*(1-f)+(i+1==k)*f)
        spread(ua,(tu-.15)/.7,'ua',UA); spread(fa,(tf-.05)/.9,'fa',FA); spread(th,(tt-.1)/.7,'th',TH)
        for a,b in((cl,'clav'),(ha,'ha'),(sn,'sn')): Y[:,VI[s+'_'+b]]+=a
        for f,k in FING: Y[:,VI[f'{s}_f{f}{k}']]+=x(f'f{f}{k}')
        Y[:,VI[s+'_fo']]+=x('foot'); Y[:,VI[s+'_to']]+=x('toes')
    return Y
def top(Y,k=4):
    i=np.argsort(-Y,1)[:,:k]; w=np.take_along_axis(Y,i,1); w=np.maximum(w-np.sort(Y,1)[:,-k-1][:,None],0)+1e-9; return i,w/w.sum(1,keepdims=True)
def everything(source):
    """The clothes and the skin, each a closed surface with a corner's place in either body and its bones"""
    people,Q,X=weighed(source); f=[fitted(*people[w],X,w) for w in(0,1)]
    A=np.concatenate([f[0][0],f[1][0],X],1); A,q=subdivide(A,Q); a,b=[np.linalg.norm(A[q[:,k],:3]-A[q[:,k+2],:3],axis=1).round(6) for k in(0,1)]; s=(a<=b)[:,None]
    # each face split along its shorter way across, which is the same on the left and on the right
    F=np.concatenate([np.where(s,q[:,[0,1,2]],q[:,[1,2,3]]),np.where(s,q[:,[0,2,3]],q[:,[1,3,0]])])
    key={tuple(r):i for i,r in enumerate((A[:,:3]*100).round().astype(int)+0)}; twin=np.array([key.get((-r[0],r[1],r[2]),-1) for r in (A[:,:3]*100).round().astype(int)+0])
    for i in np.where(twin<0)[0]: twin[i]=np.abs(A[:,:3]*[-1,1,1]-A[i,:3]).sum(1).argmin()
    even=lambda p:(p+p[twin]*[-1,1,1])/2
    X2=A[:,6:]; E=edges(F); Js=[f[0][1],f[1][1]]; Bs=[f[0][2],f[1][2]]
    P=[A[:,:3],A[:,3:6]]
    limb=lambda n:sum(X2[:,BI[s+'_'+n]] for s in 'lr')
    trunk=np.clip(X2[:,:3].sum(1)+limb('clav')+limb('uarm')+limb('thigh'),0,1)
    arms=limb('uarm')+limb('farm')+limb('hand')+sum(limb(f'f{a}{b}') for a,b in FING); legs=limb('thigh')+limb('shin')+limb('foot')+limb('toes')
    soft=[smooth(p,E,3,.5,np.clip(1-limb('hand')-sum(limb(f'f{a}{b}') for a,b in FING),0,1)) for p in P]
    def laid(p,on,front=True):
        """What lies on these corners made new: the smoothest surface that leaves the rest as it is, whatever was there"""
        near=on.copy()
        for _ in range(3):
            g=near[E].any(1); near[E[g].ravel()]=True
        i=np.where(near)[0]; at=-np.ones(len(p),int); at[i]=np.arange(len(i)); T=at[F[near[F].all(1)]]; q=p[i]; m=len(i); L=np.zeros((m,m)); ar=np.zeros(m)
        for k in range(3):
            a,b,o=T[:,k],T[:,(k+1)%3],T[:,(k+2)%3]; L[a,b]-=.5; L[b,a]-=.5
        L[np.arange(m),np.arange(m)]=-L.sum(1); L/=np.maximum(np.diag(L),1e-9)[:,None]
        # evenly weighted: the rings round a point are drawn out to an even mesh, and the point goes with them
        g=on.copy(); g[E[on[E].any(1)].ravel()]=True; L=L[g[i]]; K=L.T@L; f=on[i]; q=q.copy(); q[f]=np.linalg.solve(K[np.ix_(f,f)],-K[np.ix_(f,~f)]@q[~f]); out=p.copy()
        if front:
            # then its height over the plane it faces, by the true lengths and areas of that even mesh
            nn=unit(np.cross(p[i][T[:,1]]-p[i][T[:,0]],p[i][T[:,2]]-p[i][T[:,0]]).sum(0)); e1=unit(np.cross(nn,[0,0,1.])); e2=np.cross(nn,e1); u=np.stack([q@e1,q@e2],1); C=np.zeros((m,m)); ma=np.zeros(m)
            for k in range(3):
                a,b,o=T[:,k],T[:,(k+1)%3],T[:,(k+2)%3]; e,h=u[a]-u[o],u[b]-u[o]; cr=np.abs(e[:,0]*h[:,1]-e[:,1]*h[:,0]); c=np.clip((e*h).sum(1)/np.maximum(cr,1e-6),-5,50)/2
                np.add.at(C,(a,b),-c); np.add.at(C,(b,a),-c); np.add.at(C,(a,a),c); np.add.at(C,(b,b),c); np.add.at(ma,a,cr/6); np.add.at(ma,b,cr/6); np.add.at(ma,o,cr/6)
            D=C.copy(); C=C[g[i]]/np.sqrt(np.maximum(ma[g[i]],1e-3))[:,None]; K=C.T@C+D/TIGHT**2; h=np.linalg.solve(K[np.ix_(f,f)],-K[np.ix_(f,~f)]@(q[~f]@nn)); q[f]+=(h-q[f]@nn)[:,None]*nn
        out[i]=q; return out
    # the places are found once, on the corners the two bodies share
    w1=P[1]; front=lambda s: np.where((trunk>.9)&(arms<.2)&(w1[:,0]*s>40)&(w1[:,2]>250)&(w1[:,2]<430),w1[:,1],1e9).argmin()
    tips=[front(1),front(-1)]; line=np.abs(P[0][:,0])<3; fine=np.linalg.norm(P[0]-smooth(P[0],E,40),axis=1)*(line&(P[0][:,2]>122)&(P[0][:,2]<175)&(P[0][:,1]<0)); navel=fine.argmax()
    def plain(p,r):
        n0=np.linalg.norm(p-p[navel],axis=1)<34
        for t in tips: p=laid(p,(np.linalg.norm(p-p[t],axis=1)<r)&(p[:,1]<0)&(arms<.2))
        if r>50:
            m=(p[tips[0]]+p[tips[1]])/2; d=np.linalg.norm((p-m)/[80,90,60],axis=1); q=laid(p,(d<1)&(p[:,1]<0)); p=p+(q-p)*.6
        p=laid(p,n0); low=np.where((np.abs(p[:,0])<3)&(p[:,2]<0),p[:,2],1e9).min(); c=np.array([0,p[(np.abs(p[:,0])<3)&(p[:,2]<low+70),1].min()+25,low+38])
        return laid(p,np.linalg.norm((p-c)/[1,1,1.15],axis=1)<74,False)
    P=[plain(p,r) for p,r in zip(P,(48,50))]; soft=[smooth(p,E,3,.5,np.clip(1-limb('hand')-sum(limb(f'f{a}{b}') for a,b in FING),0,1)) for p in P]
    cloth=[smooth(p,E,30,.5,trunk) for p in P]
    # the clothes bridge what is hollow: they are smooth, and nowhere inside the skin
    out=[]
    along=lambda p,J,a,d,L: np.where(p[:,0]>0,(p-J['l'+a])@J['l'+d],(p-J['r'+a])@J['r'+d])/L
    ta=sum(along(p,J,'sh','dua',.186*H) for p,J in zip(soft,Js))/2; tl=sum(along(p,J,'hi','dth',.245*H) for p,J in zip(soft,Js))/2; ts=sum(along(p,J,'kn','dsh',.246*H) for p,J in zip(soft,Js))/2
    ar=arms>.3; lg=legs>.5; mid=(soft[0]+soft[1])/2; z=mid[:,2]; y=mid[:,1]
    # the neckline is a slanted plane, higher behind; both in millimetres from the hips
    neck=z-(NECKLINE+(y-10)*NECKSLOPE); neck=np.where(ar,-100,neck)
    sheet=lambda N,g: N*g[:,None]
    ease=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
    def cloth_of(gap):
        r=[]
        for p,s in zip(cloth,soft):
            n=normals(p,F); under=((s-p)*n).sum(1); r.append(p+n*(np.maximum(under,0)+gap)[:,None])
        return [even(plain(smooth(x,E,4,.5),a)) for x,a in zip(r,(48,50))]
    def piece(name,under,cuts,over=None,one=False):
        """The part of a surface that is inside every cut, with how far a layer lies off it; `one` is the left side alone"""
        lift=[o-u for o,u in zip(over,under)] if over else [0*under[0]]*2
        D=np.concatenate([under[0],under[1],X2,lift[0],lift[1]]+[c[:,None] for c in cuts],1); G=F
        for k in range(len(cuts)): D,G=clip(D,G,D[:,D.shape[1]-len(cuts)+k])
        D=D[:,:D.shape[1]-len(cuts)]; lab=pieces(G,len(D)); keep=[l for l in np.unique(lab) if (lab==l).sum()>60 and not (one and D[lab==l,0].mean()<0)]
        m=np.isin(lab[G[:,0]],keep); G=G[m]; u,i=np.unique(G,return_inverse=True); D,G=D[u],i.reshape(G.shape)
        print(name,len(D),'corners',len(G),'triangles'); out.append((name,D,G,over is not None))
    big=1e3
    shirt=cloth_of(6+5*ease(.15,.5,np.where(ar,ta,0))+3*ease(120,40,z)*(~ar)+4*ease(-60,-5,neck)*(~ar))
    flatter=(trunk>.6)*(~ar)*ease(215,265,z)*ease(455,405,z)*ease(20,-25,y)*np.clip((.5-arms)/.3,0,1)
    def level(p,f,own,axis,on):
        """Drawn along to where a cut is made, so that the edge it leaves is straight; `f` is how far a corner is from the cut"""
        return p+axis*((f-own)*ease(38,6,np.abs(f))*on)[:,None]
    def way(J,d): return np.where((A[:,0]>0)[:,None],J['l'+d],J['r'+d])
    def straight(p,J):
        p=level(p,z-HEM,p[:,2]-HEM,np.array([0,0,1.]),~ar); p=level(p,neck,p[:,2]-(NECKLINE+(p[:,1]-10)*NECKSLOPE),np.array([0,0,1.]),~ar); L=.186*H
        return even(level(p,(ta-SLEEVE)*L,(along(p,J,'sh','dua',L)-SLEEVE)*L,way(J,'dua'),ar))
    def hung(p):
        """Cloth that hangs: from every height it falls nearly straight down, and it spans what is hollow, as from one breast to the other"""
        on=(trunk>.6)&(arms<.35)&(p[:,2]>HEM-60)&(p[:,2]<470); nt,nz=96,54; z0,dz=HEM-60,(530-HEM)/53.; th=np.arctan2(p[:,0],-p[:,1]); r=np.hypot(p[:,0],p[:,1]); an=(np.arange(nt)+.5)*2*np.pi/nt-np.pi
        R=np.full((nz,nt),np.nan); it=((th+np.pi)/(2*np.pi)*nt).astype(int)%nt; iz=((p[:,2]-z0)/dz).astype(int)
        for a,b,c in zip(iz[on],it[on],r[on]): R[a,b]=np.nanmax([R[a,b],c])
        full=[]
        for k in range(nz):
            g=~np.isnan(R[k]); R[k]=np.interp(an,np.r_[an[g]-2*np.pi,an[g],an[g]+2*np.pi],np.tile(R[k][g],3)) if g.sum()>12 else R[k-1]
            # the hull of this height, as the farthest line across each direction
            P2=np.stack([R[k]*np.cos(an),R[k]*np.sin(an)],1); full.append(np.array([min((max(P2@[np.cos(a+t),np.sin(a+t)]))/np.cos(t) for t in np.linspace(-1.2,1.2,49)) for a in an]))
        H0=np.array(full); D=H0.copy()
        for k in range(nz-2,-1,-1): D[k]=np.maximum(D[k],D[k+1]-FALL*dz)
        for _ in range(6): D=(np.roll(D,1,1)+np.roll(D,-1,1)+2*D)/4; e=np.vstack([D[:1],D,D[-1:]]); D=(e[:-2]+e[2:]+2*D)/4
        soft_D=D.copy()
        for _ in range(26): soft_D=(np.roll(soft_D,1,1)+np.roll(soft_D,-1,1)+2*soft_D)/4; e=np.vstack([soft_D[:1],soft_D,soft_D[-1:]]); soft_D=(e[:-2]+e[2:]+2*soft_D)/4
        up=z0+(np.arange(nz)+.5)*dz; b=(ease(150,215,up)*ease(500,440,up))[:,None]; D=D*(1-b)+(soft_D+2)*b
        fz=np.clip((p[:,2]-z0)/dz-.5,0,nz-1.001); ft=((th+np.pi)/(2*np.pi)*nt-.5)%nt; a=fz.astype(int); u=fz-a; b=ft.astype(int)%nt; v=ft-ft.astype(int); c=(b+1)%nt
        want=(D[a,b]*(1-v)+D[a,c]*v)*(1-u)+(D[a+1,b]*(1-v)+D[a+1,c]*v)*u; much=np.clip((.35-arms)/.3,0,1)*ease(460,370,p[:,2])*(trunk>.6)
        k=1+np.where(want>r,(want-r)*np.maximum(much,flatter),(want-r)*flatter)/np.maximum(r,1); out=p.copy(); out[:,:2]*=k[:,None]; return even(smooth(out,E,5,.5,trunk*(1-flatter)))
    shirt=[straight(hung(p),J) for p,J in zip(shirt,Js)]
    def beneath(p,c):
        """The skin drawn in to where the cloth lies well clear of it. It is never seen there: only the cloth is laid on it"""
        q=p
        for _ in range(3):
            n=normals(q,F); near=np.maximum(5-((c-q)*n).sum(1),0)*(trunk>.6)*np.clip((.35-arms)/.2,0,1)*ease(HEM+10,HEM+40,z)*ease(-20,-60,neck); wide=near
            for _ in range(6): wide=np.maximum(near,smooth(wide[:,None],E,2,.5)[:,0])
            q=q-n*smooth(wide[:,None],E,3,.5)
        return even(q)
    piece('shirt',[beneath(p,c) for p,c in zip(soft,shirt)],[np.where(ar,(SLEEVE-ta)*100,big),np.where(ar,big,z-HEM),-neck],shirt)
    # the legs of the shorts are full on the inside, and the seat hangs a little
    short=cloth_of(4+7*ease(.2,.55,np.where(lg,tl,0)))
    def fuller(p):
        """The seat of the shorts drawn smooth, and then their legs brought together, by what is left between them at each height"""
        n=normals(p,F); g=np.clip(-n[:,0]*np.sign(p[:,0]),0,1)*lg*(5+9*ease(.60,.3,tl)); low=np.exp(-(p[:,0]/42)**2)*ease(-20,-75,p[:,2])*(tl<.4)*24; q=p+n*g[:,None]; q[:,2]-=low; q[:,:2]*=(1-.07*ease(HEM-3,HEM+12,q[:,2]))[:,None]
        seat=np.exp(-(p[:,0]/70)**2)*ease(20,-20,p[:,2])*(tl<.5); q=smooth(smooth(q,E,4,.5),E,24,.5,seat); zs=np.arange(-250,-80,10.)
        for _ in range(4):
            n=normals(q,F); inner=np.clip(-n[:,0]*np.sign(q[:,0]),0,1)*lg; wide=[np.abs(q[(inner>.6)&(np.abs(q[:,2]-v)<14),0]).min(initial=60) for v in zs]
            left=np.interp(q[:,2],zs,np.convolve(np.pad(wide,2,'edge'),np.ones(5)/5,'valid'))-2.5; q[:,0]-=np.sign(q[:,0])*inner*np.maximum(left,0)*ease(-62,-92,q[:,2]); q=smooth(q,E,3,.5,lg*np.exp(-(q[:,0]/40)**2))
        return even(q)
    short=[even(level(p,(tl-SHORTS)*.245*H,(along(p,J,'hi','dth',.245*H)-SHORTS)*.245*H,way(J,'dth'),lg)) for p,J in zip([fuller(p) for p in short],Js)]
    piece('shorts',soft,[np.where(ar,-big,HEM+22-z),np.where(lg,(SHORTS-tl)*100,big)],short)
    def tapered(p,J):
        """Shins that narrow into the shoes"""
        q=p.copy()
        for s,sg in(('l',1),('r',-1)):
            o=(p[:,0]*sg>0)&lg; r=p-J[s+'kn']; a=(r@J[s+'dsh'])[:,None]*J[s+'dsh']; v=ease(.91,1.01,ts)[:,None]; q=np.where(o[:,None],J[s+'kn']+a+(r-a)*(1-.34*v),q)
        return q
    soft=[even(tapered(p,J)) for p,J in zip(soft,Js)]
    def rounded(p,J):
        """The last bone of every finger drawn out to a full round end, without a nail"""
        q=p.copy()
        for s in 'lr':
            for f in range(1,6):
                own=X2[:,BI[f'{s}_f{f}3']]; c,e=J[f'{s}f{f}3'],J[f'{s}f{f}4']; d=unit(e-c); L=np.linalg.norm(e-c); m=own>.5; v=p-c; x=v@d; o=v-x[:,None]*d
                g=m&(x>.2*L)&(x<.55*L); mid=o[g].mean(0); ax=np.linalg.svd(o[g]-mid)[2][:2]; ax=[unit(a-(a@d)*d) for a in ax]; h=[np.sqrt(2*np.mean(((o[g]-mid)@a)**2)) for a in ax]
                end=x[m].max()+.8; k=end-1.45*max(h); u=[(o-mid)@a/b for a,b in zip(ax,h)]; z=np.maximum(x-k,0)/(end-k); size=np.sqrt(u[0]**2+u[1]**2+z*z); w=ease(.05*L,.45*L,x)*ease(.3,.8,own)
                scale=np.where(size>1e-6,1/np.maximum(size,1e-6),1); new=c+mid+(np.where(x>k,k+(x-k)*scale,x))[:,None]*d+sum((a*b)[None]*(n*scale)[:,None] for a,b,n in zip(ax,h,u)); q+=(new-p)*w[:,None]
        on=sum(np.where(X2[:,BI[f'{s}_f{f}3']]>.4,1.,0) for s in 'lr' for f in range(1,6)); return even(smooth(q,E,2,.5,on))
    soft=[rounded(p,J) for p,J in zip(soft,Js)]
    piece('arms',soft,[np.where(ar,(ta-SLEEVE+.20)*100,-big)],one=True)
    piece('legs',soft,[np.where(lg,(tl-SHORTS+.09)*100,-big),np.where(lg,(1.045-ts)*100,-big)],one=True)
    piece('neck',soft,[np.minimum(neck+62,(92-np.abs(mid[:,0]))),NECKTOP-z])
    return out,Js,Bs
def mirrored(Y,D):
    """the shares made the same on the left and on the right, whatever the order in which they were worked out"""
    P=D[:,:6]; key={}
    for i,p in enumerate(P): key.setdefault(tuple((p*1000).round().astype(int)+0),i)
    tw=[key.get(tuple((p*[-1,1,1,-1,1,1]*1000).round().astype(int)+0),i) for i,p in enumerate(P)]; sw=[VI[('r_' if n[0]=='l' else 'l_')+n[2:]] if n[1]=='_' else k for k,n in enumerate(VB)]
    ok=np.array(tw)!=np.arange(len(P)); ok|=np.abs(P[:,0])<1e-3; return np.where(ok[:,None],(Y+Y[tw][:,sw])/2,Y)
def written(path,out,Js,Bs):
    b=bytearray(); f=lambda a:b.extend(np.asarray(a,'<f4').tobytes()); s='l'
    # the left side alone: the right one is its mirror image
    for J,B in zip(Js,Bs):
        f([J[s+n] for n in('sh','el','wr','hi','kn','an','c0')]); f([J[f'{s}f{i}{k}'] for i in range(1,6) for k in range(1,5)]); f([qm(B[s+n]) for n in('ua','fa0','fa1','ha','th','sn','fo')])
    for name,D,G,layer in out:
        # one set of shares for both builds, each worked out on its own shape
        X=D[:,6:-6]; Y=mirrored(sum(shares(X,D[:,3*w:3*w+3],Js[w]) for w in(0,1))/2,D); i,w=top(Y); q=np.round(w*65535).astype(int); q[:,0]=65535-q[:,1:].sum(1)
        b.extend(np.array([len(D),len(G)],'<u4').tobytes()); b.extend(np.round(D[:,:6]*20).astype('<i2').tobytes())
        if layer: b.extend(np.round(D[:,-6:]*20).astype('<i2').tobytes())
        b.extend(i.astype('u1').tobytes()); b.extend(q[:,:3].astype('<u2').tobytes()); b.extend(G.astype('<u2').tobytes())
    open(path,'wb').write(b); print('written',len(b),'bytes')

if __name__=='__main__': written(sys.argv[2],*everything(sys.argv[1]))
