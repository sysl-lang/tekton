"""Makes person.bin, the body of a man and of a woman that Tekton bends, from MakeHuman's base mesh and targets (README.md).

    python3 make.py <folder with the source files> <person.bin>
"""
import sys
import numpy as np
from surface import *
from body import *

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
SWAP=[BI[('r_' if x[0]=='l' else 'l_')+x[2:]] if x[1]=='_' else i for i,x in enumerate(BONES)]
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
    def laid(p,on,front=True): return filled(p,F,E,on,TIGHT,front)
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
    # the clothes bridge what is hollow: they are smooth, and nowhere inside the skin
    out=[]
    long=lambda J,a,b: np.linalg.norm(J['l'+a]-J['l'+b])
    along=lambda p,J,a,b,d: np.where(p[:,0]>0,(p-J['l'+a])@J['l'+d],(p-J['r'+a])@J['r'+d])/long(J,a,b)
    ta=sum(along(p,J,'sh','el','dua') for p,J in zip(soft,Js))/2; tl=sum(along(p,J,'hi','kn','dth') for p,J in zip(soft,Js))/2; ts=sum(along(p,J,'kn','an','dsh') for p,J in zip(soft,Js))/2
    ar=arms>.3; lg=legs>.5; mid=(soft[0]+soft[1])/2; z=mid[:,2]; y=mid[:,1]
    # the neckline is a slanted plane, higher behind; both in millimetres from the hips
    necks=[J['lsh'][2]+NECKLINE for J in Js]; neck=z-(sum(necks)/2+(y-10)*NECKSLOPE); neck=np.where(ar,-100,neck)
    sheet=lambda N,g: N*g[:,None]
    # cloth is smooth, but keeps close to the back of the neck that it goes round
    cloth=[smooth(p,E,30,.5,trunk*(1-ease(-80,5,neck)*ease(-15,25,y))) for p in P]
    def cloth_of(gap):
        r=[]
        for p,s in zip(cloth,soft):
            n=normals(p,F); under=((s-p)*n).sum(1); r.append(p+n*(np.maximum(under,0)+gap)[:,None])
        return [even(plain(smooth(x,E,4,.5),a)) for x,a in zip(r,(48,50))]
    def piece(whose,name,under,cuts,over=None,one=False,corners=None):
        """The left half of the part of a surface that is inside every cut, with how far a layer lies off it. `whose` body it is for; `one`
        is for what the left side has by itself; and with `corners` it is thinned to that distance between them"""
        lift=[o-u for o,u in zip(over,under)] if over else [0*under[0]]*2
        D=np.concatenate([under[0],under[1],X2,lift[0],lift[1]]+([corners[:,None]] if corners is not None else [])+[c[:,None] for c in cuts],1); G=F
        for k in range(len(cuts)): D,G=clip(D,G,D[:,D.shape[1]-len(cuts)+k])
        D=D[:,:D.shape[1]-len(cuts)]; lab=pieces(G,len(D)); keep=[l for l in np.unique(lab) if (lab==l).sum()>60 and not (one and D[lab==l,0].mean()<0)]
        m=np.isin(lab[G[:,0]],keep); G=G[m]; u,i=np.unique(G,return_inverse=True); D,G=D[u],i.reshape(G.shape)
        if not one:
            # cut where the two sides meet, every corner of that line exactly on it
            side=np.where(np.abs(D[:,0])<.05,0,D[:,0]); D,G=clip(D,G[side[G].max(1)>0],side); D[D[:,0]<.05,0]=0; on=D[:,0]==0; D[on,3]=0
            if over: L=D.shape[1]-6-(corners is not None); D[np.ix_(on,[L,L+3])]=0
        if corners is not None:
            D,G=thinned(D[:,:-1],G,D[:,-1]); n,g=len(D),len(G)
            if not one: D,G=doubled(D,G,SWAP+list(range(len(BONES),len(BONES)+6)))
            u,c=np.unique(np.sort(np.concatenate([G[:,[0,1]],G[:,[1,2]],G[:,[2,0]]]),1),axis=0,return_counts=True); inner=np.ones(len(D)); inner[u[c==1].ravel()]=0
            D[:,:6]=smooth(D[:,:6],u,EVENED,.5,inner); D,G=D[:n],G[:g]
        print(name,len(D),'corners',len(G),'triangles'); out.append((whose,name,D,G,over is not None))
    big=1e3
    shirt=cloth_of(6+5*ease(.15,.5,np.where(ar,ta,0))+3*ease(120,40,z)*(~ar))
    flatter=(trunk>.6)*(~ar)*ease(215,265,z)*ease(455,405,z)*ease(20,-25,y)*np.clip((.5-arms)/.3,0,1)
    def level(p,f,own,axis,on):
        """Drawn along to where a cut is made, so that the edge it leaves is straight; `f` is how far a corner is from the cut"""
        return p+axis*((f-own)*ease(38,6,np.abs(f))*on)[:,None]
    def way(J,d): return np.where((A[:,0]>0)[:,None],J['l'+d],J['r'+d])
    def straight(p,J,line):
        p=level(p,z-HEM,p[:,2]-HEM,np.array([0,0,1.]),~ar); p=level(p,neck,p[:,2]-(line+(p[:,1]-10)*NECKSLOPE),np.array([0,0,1.]),~ar); L=long(J,'sh','el')
        return even(level(p,(ta-SLEEVE)*L,(along(p,J,'sh','el','dua')-SLEEVE)*L,way(J,'dua'),ar))
    def hung(p,fall,rounds):
        """Cloth that hangs: from every height it falls nearly straight down, and it spans what is hollow, as from one breast to the other"""
        on=(trunk>.6)&(arms<.35)&(p[:,2]>HEM-60)&(p[:,2]<470); nz=54; z0,dz=HEM-60,(530-HEM)/53.; r=np.hypot(p[:,0],p[:,1]); D=hulls(p,on,z0,dz,nz)
        for k in range(nz-2,-1,-1): D[k]=np.maximum(D[k],D[k+1]-fall*dz)
        for _ in range(6): D=(np.roll(D,1,1)+np.roll(D,-1,1)+2*D)/4; e=np.vstack([D[:1],D,D[-1:]]); D=(e[:-2]+e[2:]+2*D)/4
        soft_D=D.copy()
        for _ in range(rounds): soft_D=(np.roll(soft_D,1,1)+np.roll(soft_D,-1,1)+2*soft_D)/4; e=np.vstack([soft_D[:1],soft_D,soft_D[-1:]]); soft_D=(e[:-2]+e[2:]+2*soft_D)/4
        up=z0+(np.arange(nz)+.5)*dz; b=(ease(150,215,up)*ease(500,440,up))[:,None]; D=D*(1-b)+(soft_D+2)*b
        want=read_hulls(D,p,z0,dz); much=np.clip((.35-arms)/.3,0,1)*ease(460,370,p[:,2])*(trunk>.6)
        k=1+np.where(want>r,(want-r)*np.maximum(much,flatter),(want-r)*flatter)/np.maximum(r,1); out=p.copy(); out[:,:2]*=k[:,None]; return even(smooth(out,E,5,.5,trunk*(1-flatter)))
    shirt=[straight(clear_of(hung(p,fall,rounds),q,F,E,CLEAR,trunk*(~ar)*ease(HEM,HEM+30,z)),J,line) for p,q,J,line,fall,rounds in zip(shirt,soft,Js,necks,FALL,DRAPE)]
    def beneath(p,c):
        """The skin drawn in to where the cloth lies well clear of it. It is never seen there: only the cloth is laid on it"""
        q=p
        for _ in range(3):
            n=normals(q,F); near=np.maximum(5-((c-q)*n).sum(1),0)*(trunk>.6)*np.clip((.35-arms)/.2,0,1)*ease(HEM+10,HEM+40,z)*ease(-20,-60,neck); wide=near
            for _ in range(6): wide=np.maximum(near,smooth(wide[:,None],E,2,.5)[:,0])
            q=q-n*smooth(wide[:,None],E,3,.5)
        return even(q)
    piece(0,'shirt',[beneath(p,c) for p,c in zip(soft,shirt)],[np.where(ar,(SLEEVE-ta)*100,big),np.where(ar,big,z-HEM),-neck],shirt)
    # the legs of the shorts are full on the inside, and the seat hangs a little
    short=cloth_of(4+7*ease(.2,.55,np.where(lg,tl,0)))
    def fuller(p):
        """The seat of the shorts drawn smooth, and then their legs brought together, by what is left between them at each height"""
        n=normals(p,F); g=np.clip(-n[:,0]*np.sign(p[:,0]),0,1)*lg*(5+9*ease(.60,.3,tl)); low=np.exp(-(p[:,0]/42)**2)*ease(-20,-75,p[:,2])*(tl<.4)*24; q=p+n*g[:,None]; q[:,2]-=low; q[:,:2]*=(1-.07*ease(HEM-3,HEM+12,q[:,2]))[:,None]
        seat=np.exp(-(p[:,0]/70)**2)*ease(20,-20,p[:,2])*(tl<.5); q=smooth(smooth(q,E,4,.5),E,24,.5,seat); zs=np.arange(-250,-80,10.)
        for _ in range(4):
            n=normals(q,F); inner=np.clip(-n[:,0]*np.sign(q[:,0]),0,1)*lg; wide=[np.abs(q[(inner>.6)&(np.abs(q[:,2]-v)<14),0]).min(initial=60) for v in zs]
            left=np.interp(q[:,2],zs,np.convolve(np.pad(wide,2,'edge'),np.ones(5)/5,'valid'))-2.5; q[:,0]-=np.sign(q[:,0])*inner*np.maximum(left,0)*ease(-62,-92,q[:,2]); q=smooth(q,E,3,.5,lg*np.exp(-(q[:,0]/40)**2))
        q=spanned(q,arms<.1,*SEAT,SEAT_SPAN*ease(SEAT[0],SEAT[0]+SEAT_FADE,q[:,2])*ease(SEAT[1],SEAT[1]-20,q[:,2]),SEAT_FALL)
        return even(smooth(q,E,SEAT_EVEN,.5,ease(SEAT[0]-20,SEAT[0]+40,q[:,2])*np.exp(-(q[:,0]/70)**2)))
    short=[even(level(p,(tl-SHORTS)*long(J,'hi','kn'),(along(p,J,'hi','kn','dth')-SHORTS)*long(J,'hi','kn'),way(J,'dth'),lg)) for p,J in zip([fuller(p) for p in short],Js)]
    piece(0,'shorts',soft,[np.where(ar,-big,HEM+22-z),np.where(lg,(SHORTS-tl)*100,big)],short)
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
    piece(0,'arms',soft,[np.where(ar,(ta-SLEEVE+.20)*100,-big)],one=True)
    piece(0,'legs',soft,[np.where(lg,(tl-SHORTS+.09)*100,-big),np.where(lg,(1.045-ts)*100,-big)],one=True)
    # the head with its neck, which reaches into the shirt; then the hair, which is the head's own skin lifted and cut out
    high=z>(necks[0]+necks[1])/2+70; head=[np.where(high,big,np.minimum(neck+62,92-np.abs(mid[:,0])))]
    hair=[within(rounded_line(k['line']),p[:,1]-J['eye'][1],p[:,2]-J['eye'][2]) for k,p,J in zip(HAIR,soft,Js)]
    def grown(p,k,f):
        """Skin lifted into hair: full a little way from its edge, and thinner at the sides than on top"""
        n=normals(smooth(p,E,12,.5,ease(0,12,f)),F); return even(p+n*(1+(k['sides']+(k['top']-k['sides'])*ease(.1,.8,n[:,2]))*ease(-.25*k['edge'],k['edge'],f))[:,None])
    gaps=np.where(np.minimum(*hair)>25,HEAD_CORNERS['under_hair'],HEAD_CORNERS['face']); ear=(np.abs(mid[:,0])>70)&(np.abs(mid[:,2]-(Js[0]['eye'][2]+Js[1]['eye'][2])/2+15)<45)&high; gaps=np.where(ear,HEAD_CORNERS['ear'],gaps)
    piece(0,'head',soft,head,corners=gaps)
    for w in(0,1): piece(w,'hair',[grown(p,HAIR[w],hair[w]) for p in soft],[np.where(high,hair[w],-big)],corners=np.full(len(z),HEAD_CORNERS['face']))
    # her clothes are her own skin, drawn even where cloth spans what is hollow, moved out by their thickness, and cut
    def stretched(p,thick):
        """Cloth that is stretched over a body"""
        q=smooth(p,E,STRETCH['even'],.5,trunk*(~ar)*ease(-.2,.1,-tl+.5))
        for low,high,fade,amount,fall in STRETCH['spans']: q=spanned(q,arms<.1,low,high,amount*ease(low,low+fade,q[:,2])*ease(high,high-fade,q[:,2]),fall)
        q=smooth(smooth(q,E,STRETCH['seat'],.5,np.exp(-(q[:,0]/70)**2)*ease(-150,-90,q[:,2])*ease(160,90,q[:,2])),E,STRETCH['after'],.5,trunk*(~ar)); return even(clear_of(q+normals(q,F)*thick,p,F,E,thick,np.ones(len(p))))
    tops,tights=[[stretched(p,k['thick']) for p in soft] for k in(TANK,LEGGINGS)]; her=tops[1]; x,y,z=np.abs(her[:,0]),her[:,1],her[:,2]; before=y<Js[1]['lsh'][1]; hers=along(her,Js[1],'kn','an','dsh')
    top=np.where(before,within(rounded_line(TANK['front']),x,z),within(rounded_line(TANK['back']),x,z)); top=np.where(arms>.75,-50,top)
    waist=np.where(ar,-big,TANK['under']-z); coarse=np.full(len(z),STRETCH['corners'])
    piece(1,'top',soft,[top],tops,corners=coarse)
    piece(1,'leggings',soft,[waist,np.where(lg,(LEGGINGS['end']-hers)*100,big)],tights,corners=coarse)
    piece(1,'upper',soft,[TANK['hidden']-top,np.where(ar,big,z-TANK['low'])],corners=np.where(high,gaps,np.where(arms>.5,0,STRETCH['corners'])))
    piece(1,'legs',soft,[np.where(lg,(hers-LEGGINGS['end']+.035)*100,-big),np.where(lg,(1.045-hers)*100,-big)],one=True)
    return out,Js,Bs
def written(path,out,Js,Bs):
    """Every body by itself: where its joints are, and its surfaces in this order"""
    b=bytearray(); f=lambda a:b.extend(np.asarray(a,'<f4').tobytes()); s='l'; order=[['shirt','shorts','hair','arms','legs','head'],['top','leggings','hair','upper','legs']]
    swap=[VI[('r_' if n[0]=='l' else 'l_')+n[2:]] if n[1]=='_' else k for k,n in enumerate(VB)]
    for who,(J,B) in enumerate(zip(Js,Bs)):
        f([J[s+n] for n in('sh','el','wr','hi','kn','an','c0')]); f([J[f'{s}f{i}{k}'] for i in range(1,6) for k in range(1,5)]); f([qm(B[s+n]) for n in('ua','fa0','fa1','ha','th','sn','fo')])
        for name in order[who]:
            D,G,layer=next(o[2:] for o in out if o[:2]==(who,name)); P=D[:,3*who:3*who+3]; Y=shares(D[:,6:-6],P,J); on=P[:,0]==0; Y[on]=(Y[on]+Y[on][:,swap])/2
            i,w=top(Y); q=np.round(w*65535).astype(int); q[:,0]=65535-q[:,1:].sum(1)
            b.extend(np.array([len(D),len(G)],'<u4').tobytes()); b.extend(np.round(P*20).astype('<i2').tobytes())
            if layer: b.extend(np.round(D[:,-6+3*who:][:,:3]*20).astype('<i2').tobytes())
            b.extend(i.astype('u1').tobytes()); b.extend(q[:,:3].astype('<u2').tobytes()); b.extend(G.astype('<u2').tobytes())
    open(path,'wb').write(b); print('written',len(b),'bytes')

if __name__=='__main__': written(sys.argv[2],*everything(sys.argv[1]))
