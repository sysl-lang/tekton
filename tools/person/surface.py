"""Meshes: finer, smoother, cut. `A` holds everything a corner has, a row each; `F` is triangles and `Q` faces of four."""
import numpy as np

unit=lambda a:a/np.linalg.norm(a,axis=-1,keepdims=True)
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
