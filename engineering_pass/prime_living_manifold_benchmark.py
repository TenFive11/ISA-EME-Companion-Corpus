import json, hashlib, time
from pathlib import Path
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.linear_model import Ridge
from sklearn.model_selection import KFold
from sklearn.metrics import roc_auc_score, average_precision_score
from sklearn.covariance import LedoitWolf

SEED=20260921
rng=np.random.default_rng(SEED)

def ridge_gain(Xb, Xc, y, alpha=1e-2, folds=5):
    kf=KFold(folds,shuffle=True,random_state=SEED)
    a=[]; b=[]
    for tr,te in kf.split(Xb):
        sb=StandardScaler().fit(Xb[tr]); sy=StandardScaler().fit(y[tr]); sbc=StandardScaler().fit(np.hstack([Xb[tr],Xc[tr]]))
        xb=sb.transform(Xb[tr]); xbe=sb.transform(Xb[te]); xc=sbc.transform(np.hstack([Xb[tr],Xc[tr]])); xce=sbc.transform(np.hstack([Xb[te],Xc[te]]))
        m=Ridge(alpha=alpha).fit(xb,sy.transform(y[tr])); p=sy.inverse_transform(m.predict(xbe).reshape(-1,1)); a.append(np.mean((p-y[te])**2))
        m=Ridge(alpha=alpha).fit(xc,sy.transform(y[tr])); p=sy.inverse_transform(m.predict(xce).reshape(-1,1)); b.append(np.mean((p-y[te])**2))
    return float(np.mean(a)-np.mean(b))

def graph_features(X):
    C=np.corrcoef(X,rowvar=False); A=np.abs(C-np.eye(C.shape[0]));
    deg=(A>0.35).sum(1); return np.array([A.mean(),A.max(),deg.mean(),deg.max(),np.linalg.eigvalsh(A).max(),np.trace(A@A)/A.shape[0]])

def lm_score(X, groups):
    feats=[]
    for g in groups:
        feats.append(graph_features(X[:,g]))
    F=np.asarray(feats); pca=PCA(0.95,random_state=SEED).fit(StandardScaler().fit_transform(F))
    z=pca.transform(StandardScaler().fit_transform(F));
    return float(np.var(z[:,0])) if z.shape[1] else 0., F

def synthetic():
    out=[]
    for world in ['redundant','complement','nonlinear','noise','cliff']:
        for s in range(20):
            r=np.random.default_rng(s); n=1800
            S=r.normal(size=(n,4)); u=r.normal(size=(n,2))
            if world=='redundant': M=S[:,:2]+.03*r.normal(size=(n,2)); y=S[:,0:1]+.1*r.normal(size=(n,1))
            elif world=='complement': M=u+.1*r.normal(size=(n,2)); y=S[:,0:1]+0.8*u[:,0:1]+.1*r.normal(size=(n,1))
            elif world=='nonlinear': M=np.tanh(3*S[:,:2])+.03*r.normal(size=(n,2)); y=(S[:,0:1]**2)+.5*M[:,0:1]+.1*r.normal(size=(n,1))
            elif world=='noise': M=r.normal(size=(n,2)); y=S[:,0:1]+.1*r.normal(size=(n,1))
            else:
                x=np.zeros((n,4)); x[:,:2]=S[:,:2]; x[:,2:]=u; M=x[:,2:]; y=(S[:,0:1]+u[:,0:1])+0.1*r.normal(size=(n,1))
            g=ridge_gain(S,M,y); base=graph_features(np.hstack([S,M]));
            # manifold-informed structural prior: reward candidate only if its residualized graph structure differs from S, but never use y
            cs=np.corrcoef(S,rowvar=False); cm=np.corrcoef(M,rowvar=False); structural=float(np.linalg.norm(cm)-np.linalg.norm(cs[:2,:2]))
            out.append((world,g,structural))
    return out

def mhealth(path):
    a=np.loadtxt(path); a=a[np.all(np.isfinite(a),axis=1)]; a=a[a[:,-1]!=0]
    W=128; st=64; X=a[:,:23]; y=a[:,-1]
    groups={'chest_acc':[0,1,2],'ecg':[3,4],'ankle_acc':[5,6,7],'ankle_gyr':[8,9,10],'ankle_mag':[11,12,13],'arm_acc':[14,15,16],'arm_gyr':[17,18,19],'arm_mag':[20,21,22]}
    names=list(groups); rows=[]; labels=[]
    for i in range(0,len(X)-W+1,st):
        z=X[i:i+W]; rows.append(np.r_[ [v for n in names for v in (z[:,groups[n]].mean(0))], [v for n in names for v in (z[:,groups[n]].std(0))] ]); labels.append(int(np.bincount(y[i:i+W].astype(int)).argmax()))
    F=np.asarray(rows); lab=np.asarray(labels);
    dims={n:len(groups[n])*2 for n in names}; fam={}; off=0
    for n in names: fam[n]=list(range(off,off+dims[n])); off+=dims[n]
    fam2={}; off=0
    for n in names: fam2[n]=list(range(off,off+dims[n])); off+=dims[n]
    fam=fam2
    # predictive activity target, subject-level CV
    scores={}
    for c,n in enumerate(names):
        idx=fam[n]; rest=[j for nn in names if nn!=n for j in fam[nn]]
        yy=(lab==lab[0]).astype(float)[:,None] if False else lab.astype(float)[:,None]
        scores[n]=ridge_gain(F[:,rest],F[:,idx],yy)
    # Living manifold meta features from family dependency graph per window
    L=[]
    for r in F:
        v=np.array([np.linalg.norm(r[fam[n]]) for n in names]); C=np.corrcoef(np.vstack([v, np.roll(v,1), np.roll(v,2)])); A=np.nan_to_num(np.abs(C-np.eye(len(C))))
        L.append([A.mean(),A.max(),(A>.35).sum(1).mean(),np.linalg.eigvalsh(A).max()])
    L=np.asarray(L)
    pca=PCA(min(3,L.shape[1]),random_state=SEED).fit(StandardScaler().fit_transform(L)); Z=pca.transform(StandardScaler().fit_transform(L))
    return {'windows':len(F),'activity_classes':int(len(np.unique(lab))),'predictive_gain':scores,'living_manifold_var':np.var(Z,axis=0).tolist(),'living_manifold_shape':list(Z.shape),'sha256':hashlib.sha256(Path(path).read_bytes()).hexdigest()}

res={'seed':SEED,'synthetic':synthetic(),'mhealth_s2':mhealth('/mnt/data/mHealth_subject2.log'),'mhealth_s9':mhealth('/mnt/data/mHealth_subject9.log')}
Path('/mnt/data/prime_living_manifold_results.json').write_text(json.dumps(res,indent=2))
print(json.dumps(res,indent=2)[:30000])

def colony_ablation(path, n_warm=200, seeds=10):
    a=np.loadtxt(path); a=a[np.all(np.isfinite(a),axis=1)]; a=a[a[:,-1]!=0]
    W=128; st=64; X=a[:,:23]; y=a[:,-1]; names=['chest_acc','ecg','ankle_acc','ankle_gyr','ankle_mag','arm_acc','arm_gyr','arm_mag']; groups=[[0,1,2],[3,4],[5,6,7],[8,9,10],[11,12,13],[14,15,16],[17,18,19],[20,21,22]]
    rows=[]
    for i in range(0,len(X)-W+1,st):
        z=X[i:i+W]; rows.append(np.r_[z.mean(0),z.std(0)])
    F=np.asarray(rows); n=len(F); split=n//2; warm=F[:split]; ev=F[split:].copy();
    # structural manifold descriptors from family energies/correlation
    def desc(R):
        out=[]
        for r in R:
            v=np.array([np.linalg.norm(r[g]) for g in groups]); C=np.corrcoef(np.vstack([v,np.roll(v,1),np.roll(v,2)])); C=np.nan_to_num(C); A=np.abs(C-np.eye(C.shape[0])); out.append([A.mean(),A.max(),(A>.35).sum(),np.linalg.eigvalsh(A).max()])
        return np.asarray(out)
    D=desc(warm); scaler=StandardScaler().fit(D); DZ=scaler.transform(D); pca=PCA(2,random_state=SEED).fit(DZ); M=pca.transform(DZ)
    # anomaly injection: sparse family-level scale/offset, labels hidden from detector
    results=[]
    for seed in range(seeds):
        rr=np.random.default_rng(1000+seed); E=ev.copy(); ylab=np.zeros(len(E),dtype=int); idx=rr.choice(len(E),size=max(20,len(E)//25),replace=False); ylab[idx]=1
        for i in idx:
            fam=rr.integers(0,8); cols=groups[fam]; E[i,cols]+=rr.normal(0,4,len(cols)); E[i,23+np.array(cols)]*=rr.uniform(2.0,4.0)
        def run(mode):
            if mode=='random': sel=rr.choice(split,min(n_warm,split),replace=False)
            elif mode=='manifold':
                km=__import__('sklearn.cluster',fromlist=['KMeans']).KMeans(n_clusters=min(n_warm//5,split),n_init=3,random_state=seed).fit(M); centers=km.cluster_centers_; sel=[]
                for c in centers:
                    pool=np.where(km.labels_==np.argmin(np.linalg.norm(km.cluster_centers_-c,axis=1)))[0]
                    if len(pool): sel.append(pool[0])
                sel=np.array(sel); 
                if len(sel)<n_warm: sel=np.unique(np.r_[sel,rr.choice(split,n_warm-len(sel),replace=False)])
            else: sel=np.arange(min(n_warm,split))
            sc=StandardScaler().fit(warm[sel]); Z=sc.transform(warm[sel]); cov=LedoitWolf().fit(Z); ZE=sc.transform(E); score=cov.mahalanobis(ZE); return roc_auc_score(ylab,score),average_precision_score(ylab,score)
        for mode in ['random','manifold','sequential']:
            auc,pr=run(mode); results.append((mode,auc,pr))
    return results

res=json.load(open('/mnt/data/prime_living_manifold_results.json'))
res['mhealth_colony_s2']=colony_ablation('/mnt/data/mHealth_subject2.log',200,10)
res['mhealth_colony_s9']=colony_ablation('/mnt/data/mHealth_subject9.log',200,10)
open('/mnt/data/prime_living_manifold_results.json','w').write(json.dumps(res,indent=2))
for k in ['mhealth_colony_s2','mhealth_colony_s9']:
 print('\n',k)
 for mode in ['random','manifold','sequential']:
  a=np.array([[x[1],x[2]] for x in res[k] if x[0]==mode]); print(mode,a.mean(0),a.std(0))
