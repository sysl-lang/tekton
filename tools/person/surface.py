"""Meshes: finer, smoother, cut. `A` holds everything a corner has, a row each; `F` is triangles and `Q` faces of four."""
import numpy as np

unit=lambda a:a/np.linalg.norm(a,axis=-1,keepdims=True)
def ease(a,b,x):
    """From 0 at `a` to 1 at `b`, smooth at both ends"""
    u=np.clip((x-a)/(b-a),0,1); return u*u*(3-2*u)
def subdivide(A,Q):
    n=len(A); m=Q.shape[1]; e=np.stack([Q,np.roll(Q,-1,1)],2).reshape(-1,2); key=np.sort(e,1); u,inv,cnt=np.unique(key,axis=0,return_inverse=True,return_counts=True); inv=inv.ravel()
    fp=A[Q].mean(1); fi=np.repeat(np.arange(len(Q)),m)
    s=np.zeros((len(u),A.shape[1])); np.add.at(s,inv,fp[fi]); mid=A[u].mean(1); inner=(cnt==2)[:,None]
    ep=np.where(inner,(A[u].sum(1)+s)/4,mid)
    val=np.bincount(Q.ravel(),minlength=n)[:,None]; F=np.zeros_like(A); np.add.at(F,Q.ravel(),fp[fi]); F/=np.maximum(val,1)
    R=np.zeros_like(A); ec=np.zeros((n,1)); 
    for k in(0,1): np.add.at(R,u[:,k],mid); np.add.at(ec,u[:,k],1)
    R/=np.maximum(ec,1); vp=(F+2*R+(val-3)*A)/np.maximum(val,1)
    bd=np.zeros(n,bool); bd[u[cnt==1].ravel()]=True; vp[bd]=A[bd]
    ei=inv.reshape(-1,m)+n; c=np.arange(len(Q))+n+len(u)
    out=np.concatenate([np.stack([Q[:,k],ei[:,k],c,ei[:,k-1]],1) for k in range(m)]); return np.concatenate([vp,ep,fp]),out
def edges(F):
    e=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); return np.unique(e,axis=0)
def smooth(P,E,n,rate=.5,amount=None):
    c=np.bincount(E.ravel(),minlength=len(P))[:,None]; P=P.copy(); amount=1 if amount is None else amount[:,None]
    for _ in range(n):
        s=np.zeros_like(P)
        for a in range(P.shape[1]): s[:,a]=np.bincount(E[:,0],P[E[:,1],a],len(P))+np.bincount(E[:,1],P[E[:,0],a],len(P))
        P+=(s/np.maximum(c,1)-P)*rate*amount
    return P
def clip(A,F,f):
    """The part of the surface where f>0, cut clean along f=0."""
    f=np.where(np.abs(f)<1e-9,1e-9,f); pos=f>0; c=pos[F].sum(1); keep=[F[c==3]]; new=[]; ed={}
    A=list(A); fs=list(f)
    def cut(a,b):
        k=(min(a,b),max(a,b))
        if k not in ed: t=fs[k[0]]/(fs[k[0]]-fs[k[1]]); t=min(max(t,.02),.98); ed[k]=len(A); A.append(A[k[0]]*(1-t)+A[k[1]]*t); fs.append(0)
        return ed[k]
    for t in F[(c==1)|(c==2)]:
        p=[pos[i] for i in t]; i=p.index(True) if sum(p)==1 else p.index(False); a,b,d=t[i],t[(i+1)%3],t[(i+2)%3]
        x,y=cut(a,b),cut(a,d)
        if sum(p)==1: new.append((a,x,y))
        else: new+= [(x,b,d),(x,d,y)]
    F=np.concatenate(keep+([np.array(new)] if new else [])); used,inv=np.unique(F,return_inverse=True); return np.array([A[i] for i in used]),inv.reshape(F.shape)
def pieces(F,n):
    p=np.arange(n)
    while True:
        q=p.copy()
        for k in range(3): np.minimum.at(q,F[:,k],p[F].min(1))
        q=q[q]
        if (q==p).all(): return p
        p=q
def normals(P,F):
    """Which way the surface faces at each corner"""
    n=np.zeros_like(P); c=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])
    for k in range(3): np.add.at(n,F[:,k],c)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)

def filled(p,F,E,on,tight,front=True):
    """What lies on the corners `on` made new: the smoothest surface that leaves the rest as it is, whatever was there"""
    near=on.copy()
    for _ in range(3):
        g=near[E].any(1); near[E[g].ravel()]=True
    i=np.where(near)[0]; at=-np.ones(len(p),int); at[i]=np.arange(len(i)); T=at[F[near[F].all(1)]]; q=p[i]; m=len(i); L=np.zeros((m,m)); ar=np.zeros(m)
    for k in range(3):
        a,b,o=T[:,k],T[:,(k+1)%3],T[:,(k+2)%3]; L[a,b]-=.5; L[b,a]-=.5
    L[np.arange(m),np.arange(m)]=-L.sum(1); L/=np.maximum(np.diag(L),1e-9)[:,None]
    # evenly weighted: the rings round a point are drawn out to an even mesh, and the point goes with them
    g=on.copy(); g[E[on[E].any(1)].ravel()]=True; f=on[i]; q=q.copy(); K=L if front else L[g[i]].T@L[g[i]]; q[f]=np.linalg.solve(K[np.ix_(f,f)],-K[np.ix_(f,~f)]@q[~f]); out=p.copy()
    if front:
        # then its height over the plane it faces, by the true lengths and areas of that even mesh
        nn=unit(np.cross(p[i][T[:,1]]-p[i][T[:,0]],p[i][T[:,2]]-p[i][T[:,0]]).sum(0)); e1=unit(np.cross(nn,[0,0,1.])); e2=np.cross(nn,e1); u=np.stack([q@e1,q@e2],1); C=np.zeros((m,m)); ma=np.zeros(m)
        for k in range(3):
            a,b,o=T[:,k],T[:,(k+1)%3],T[:,(k+2)%3]; e,h=u[a]-u[o],u[b]-u[o]; cr=np.abs(e[:,0]*h[:,1]-e[:,1]*h[:,0]); c=np.clip((e*h).sum(1)/np.maximum(cr,1e-6),-5,50)/2
            np.add.at(C,(a,b),-c); np.add.at(C,(b,a),-c); np.add.at(C,(a,a),c); np.add.at(C,(b,b),c); np.add.at(ma,a,cr/6); np.add.at(ma,b,cr/6); np.add.at(ma,o,cr/6)
        D=C.copy(); C=C[g[i]]/np.sqrt(np.maximum(ma[g[i]],1e-3))[:,None]; K=C.T@C+D/tight**2; h=np.linalg.solve(K[np.ix_(f,f)],-K[np.ix_(f,~f)]@(q[~f]@nn)); q[f]+=(h-q[f]@nn)[:,None]*nn
    out[i]=q; return out

def enclosed(on,E):
    """These corners with all that they cut off from the largest part of the rest"""
    e=E[~on[E].any(1)]; p=np.arange(len(on))
    while True:
        q=p.copy(); np.minimum.at(q,e[:,0],p[e[:,1]]); np.minimum.at(q,e[:,1],p[e[:,0]]); q=q[q]
        if (q==p).all(): break
        p=q
    return on|(p!=np.bincount(p[~on],minlength=len(on)).argmax())
def relief(parts,at,blur,cell=1.):
    """How far back each point `at` finds the surface of these parts, looked at from the front (-y) and softened by `blur`"""
    lo=at[:,[0,2]].min(0)-4*blur; n=np.ceil((at[:,[0,2]].max(0)+4*blur-lo)/cell).astype(int)+1; deep=np.full(n,np.inf)
    for P,F in parts:
        for t in P[F]:
            u=(t[:,[0,2]]-lo)/cell; a=np.maximum(np.ceil(u.min(0)).astype(int),0); b=np.minimum(np.floor(u.max(0)).astype(int)+1,n)
            if (b<=a).any(): continue
            (ax,az),(bx,bz),(cx,cz)=u; d=(bx-ax)*(cz-az)-(bz-az)*(cx-ax)
            if abs(d)<1e-9: continue
            x,z=np.meshgrid(np.arange(a[0],b[0]),np.arange(a[1],b[1]),indexing='ij'); v=((x-ax)*(cz-az)-(z-az)*(cx-ax))/d; w=((bx-ax)*(z-az)-(bz-az)*(x-ax))/d
            s=(v>=-1e-9)&(w>=-1e-9)&(v+w<=1+1e-9); y=t[0,1]+v*(t[1,1]-t[0,1])+w*(t[2,1]-t[0,1]); g=deep[a[0]:b[0],a[1]:b[1]]; g[s]=np.minimum(g[s],y[s])
    k=np.exp(-.5*(np.arange(-3*blur//cell,3*blur//cell+1)*cell/blur)**2); hit=np.isfinite(deep); q=np.where(hit,deep,0.); w=hit.astype(float)
    for axis in(0,1): q,w=[np.apply_along_axis(np.convolve,axis,m,k,'same') for m in(q,w)]
    q/=np.maximum(w,1e-9); u=(at[:,[0,2]]-lo)/cell; i=np.minimum(u.astype(int),n-2); f=u-i; (x,z),(a,b)=i.T,f.T
    return (q[x,z]*(1-b)+q[x,z+1]*b)*(1-a)+(q[x+1,z]*(1-b)+q[x+1,z+1]*b)*a
def thinned(D,F,length):
    """The same surface with fewer corners: the shortest edges are drawn together while they are shorter than `length` says at their
    ends, in both shapes that the first six columns hold, and never so that a face turns over. An open edge keeps its line."""
    import heapq
    P=D[:,:6].reshape(-1,2,3); faces=[list(t) for t in F]; of=[set() for _ in P]
    for i,t in enumerate(faces):
        for c in t: of[c].add(i)
    alive=np.ones(len(faces),bool); gone=np.zeros(len(P),bool); e=np.sort(F[:,[0,1,1,2,2,0]].reshape(-1,2),1); u,n=np.unique(e,axis=0,return_counts=True)
    rim=np.zeros(len(P),bool); rim[u[n==1].ravel()]=True; long=lambda a,b: np.linalg.norm(P[a]-P[b],axis=1).max()
    # shorter than what is asked at both ends; the order is the same on every run
    heap=[(round(long(a,b),6),int(a),int(b)) for a,b in u]; heapq.heapify(heap)
    def face(t): a,b,c=P[t[0]],P[t[1]],P[t[2]]; return np.cross(b-a,c-a)
    def straight(x):
        """Whether an open edge goes straight on at this corner, so that it can be taken away"""
        all_=[c for i in of[x] for c in faces[i] if c!=x]; ends=[c for c in all_ if all_.count(c)==1]
        return len(ends)==2 and (unit(P[x]-P[ends[0]])*unit(P[ends[1]]-P[x])).sum(1).min()>.9
    while heap:
        l,a,b=heapq.heappop(heap)
        if gone[a] or gone[b] or l>=min(length[a],length[b]) or not (of[a]&of[b]): continue
        for keep,go in((a,b),(b,a)):
            both=of[a]&of[b]; ends=[c for i in both for c in faces[i] if c not in(a,b)]; ring=lambda x:{c for i in of[x] for c in faces[i]}-{x}
            if rim[go] and not (rim[keep] and len(both)==1 and straight(go)) or len(ring(a)&ring(b))!=len(both): continue
            ok=True
            for i in of[go]-both:
                t=[keep if c==go else c for c in faces[i]]; was,now=face(faces[i]),face(t); w,m=np.linalg.norm(was,axis=1),np.linalg.norm(now,axis=1); edge=max(long(t[0],t[1]),long(t[1],t[2]),long(t[2],t[0]))
                if (m<.18*edge**2).any() or ((was*now).sum(1)<.8*w*m).any(): ok=False; break
            if not ok: continue
            for i in both:
                alive[i]=False
                for c in faces[i]: of[c].discard(i)
            for i in list(of[go]): faces[i]=[keep if c==go else c for c in faces[i]]; of[keep].add(i)
            of[go]=set(); gone[go]=True
            for c in sorted(ring(keep)): heapq.heappush(heap,(round(long(keep,c),6),min(keep,c),max(keep,c)))
            break
    F=np.array([faces[i] for i in np.where(alive)[0]]); used,inv=np.unique(F,return_inverse=True); return D[used],inv.reshape(F.shape)
def within(line,u,v):
    """How far inside a closed line drawn on a plane each point is, and less than nothing outside"""
    L=np.array(line,float); M=np.roll(L,-1,0); p=np.stack([u,v],1); best=np.full(len(p),np.inf); odd=np.zeros(len(p),bool)
    for a,b in zip(L,M):
        t=np.clip((p-a)@(b-a)/((b-a)@(b-a)),0,1); best=np.minimum(best,np.linalg.norm(p-a-t[:,None]*(b-a),axis=1))
        odd^=((a[1]>v)!=(b[1]>v))&(u<(b[0]-a[0])*(v-a[1])/(b[1]-a[1] if b[1]!=a[1] else 1)+a[0])
    return np.where(odd,best,-best)
def rounded_line(line,rounds=2):
    """A closed line with its corners cut off"""
    L=np.array(line,float)
    for _ in range(rounds): M=np.roll(L,-1,0); L=np.stack([L*.75+M*.25,L*.25+M*.75],1).reshape(-1,2)
    return L
def doubled(D,F,sides):
    """A left half with its mirror image, as one surface. Its first six columns are two places, and `sides` says which of the others change over"""
    n=len(D); seam=np.abs(D[:,0])<1e-6; to=np.where(seam,np.arange(n),np.cumsum(~seam)-1+n); R=D[~seam].copy(); R[:,[0,3]]*=-1; R[:,6:]=R[:,6:][:,sides]
    return np.concatenate([D,R]),np.concatenate([F,to[F][:,::-1]])
def hulls(p,on,low,step,rows,turns=96):
    """At each height from `low` up, how far from the middle line the hull of these points is in every direction"""
    th=np.arctan2(p[:,0],-p[:,1]); r=np.hypot(p[:,0],p[:,1]); an=(np.arange(turns)+.5)*2*np.pi/turns-np.pi; R=np.full((rows,turns),np.nan); full=[]
    it=((th+np.pi)/(2*np.pi)*turns).astype(int)%turns; iz=((p[:,2]-low)/step).astype(int)
    for a,b,c in zip(iz[on],it[on],r[on]): R[a,b]=np.nanmax([R[a,b],c])
    for k in range(rows):
        g=~np.isnan(R[k]); R[k]=np.interp(an,np.r_[an[g]-2*np.pi,an[g],an[g]+2*np.pi],np.tile(R[k][g],3)) if g.sum()>12 else R[k-1]
        P2=np.stack([R[k]*np.cos(an),R[k]*np.sin(an)],1); full.append(np.array([min((max(P2@[np.cos(a+t),np.sin(a+t)]))/np.cos(t) for t in np.linspace(-1.2,1.2,49)) for a in an]))
    return np.array(full)
def read_hulls(D,p,low,step):
    """How far out that is for each of these points"""
    rows,turns=D.shape; th=np.arctan2(p[:,0],-p[:,1]); fz=np.clip((p[:,2]-low)/step-.5,0,rows-1.001); ft=((th+np.pi)/(2*np.pi)*turns-.5)%turns
    a=fz.astype(int); u=fz-a; b=ft.astype(int)%turns; v=ft-ft.astype(int); c=(b+1)%turns; return (D[a,b]*(1-v)+D[a,c]*v)*(1-u)+(D[a+1,b]*(1-v)+D[a+1,c]*v)*u
def spanned(p,which,low,high,amount,fall,step=8.):
    """A surface that spans what is hollow: between two heights what of `which` is over half way out to their hull is drawn out to it, by `amount` at each
    corner. Below its widest place it comes in by no more than `fall` of the height it hangs"""
    on=which&(p[:,2]>low)&(p[:,2]<high); D=hulls(p,on,low,step,int((high-low)/step)+1)
    for k in range(len(D)-2,-1,-1): D[k]=np.maximum(D[k],D[k+1]-fall*step)
    r=np.maximum(np.hypot(p[:,0],p[:,1]),1); far=read_hulls(D,p,low,step)
    k=np.maximum(far/r-1,0)*ease(.35,.75,r/far)*amount*on; q=p.copy(); q[:,:2]*=(1+k)[:,None]; return q
def clear_of(p,under,F,E,gap,on):
    """A sheet brought out to where it lies no nearer than `gap` to what is under it, in the places `on`"""
    for _ in range(3):
        n=normals(p,F); short=np.maximum(((under-p)*n).sum(1)+gap,0)*on; p=p+n*np.maximum(short,smooth(short[:,None],E,3,.5)[:,0])[:,None]
    return p
