import sys,os,itertools,numpy as np
from PIL import Image
from scipy.ndimage import maximum_filter
h=lambda s:np.array([int(s[i:i+2],16) for i in (0,2,4)],float)
B={'1f3bd1':'2A339C','e9f25a':'FFDD57','ff7ab6':'EE6AA4','8ee6c4':'FFDD57','f4f2ec':'FBF6EE','111111':'1A1E45','ffffff':'FFFFFF'}
X={'infographic-van-ambon-1605-tot-gim':{'ff4d2e':'EE6AA4','333333':'3A3E60'},
'kaart-banda-kora-kora-v4':{'eddcb8':'EDDCB8','d2bb8c':'D2BB8C','ff4d2e':'FF4D2E','333333':'3A3E60'},
'races-banda-kora-kora-v3':{'333333':'3A3E60'},
'infographic-bosfonds-tfff-v2':{'2f8f4e':'2F8F4E','d6d3cb':'D6D3CB','ff4d2e':'FF4D2E','c4321a':'C4321A','333333':'3A3E60'},
'moza-tijdlijn-vervolg-excuses':{'555555':'575A78'},
'motie-ceder-stand-van-zaken':{'333333':'3A3E60','ff4d2e':'C4321A'},
'infographic-bevingen-23-november-2026':{'c9d3f5':'B9C3F5','ff4d2e':'FF4D2E','fc5438':'FC5438'},
'kaart-tananahu-masohi':{'dce2f7':'D9DCF5','8fa2ea':'8F95C9','9a9a9a':'9A9DB8','ff4d2e':'FF4D2E','b0306a':'B0306A'},
'infographic-tussenstand-peiling-75-jaar':{'ff4d2e':'EE6AA4','9a9a9a':'9A9DB8'},
'infographic-bodewes-zorggebruik-molukkers-hd':{'333333':'3A3E60'},
'kabar-bos-2015':{'ff4d2e':'D93A1C'},
'branden-ambon-telling-stadsbestuur-2026':{'eddcb8':'EDDCB8','444444':'474B6C','555555':'575A78','000000':'1A1E45'},
'backpay-achterstallige-soldij-moza':{'4d4d4d':'50547A'}}
X['infographic-tussenstand-peiling-75-jaar-v2']=X['infographic-tussenstand-peiling-75-jaar']
uit=sys.argv[1]
for f in sys.argv[2:]:
  n=os.path.basename(f)[:-4];a=np.asarray(Image.open(f).convert('RGB'));H,W,_=a.shape
  m={**B,**X.get(n,{})};O=np.array([h(k) for k in m]);N=np.array([h(v) for v in m.values()])
  code=a.astype(np.int32)@np.array([65536,256,1]);lab=np.full((H,W),-1)
  for i,k in enumerate(m): lab[code==int(k,16)]=i
  r=lab<0;ys,xs=np.nonzero(r);P=a[ys,xs].astype(float)
  M=np.stack([maximum_filter((lab==i).astype(np.uint8),9)[ys,xs]>0 for i in range(len(m))],1)
  M2=np.stack([maximum_filter((lab==i).astype(np.uint8),31)[ys,xs]>0 for i in range(len(m))],1)
  best=np.full(len(P),1e9);res=np.zeros((len(P),3));echt=best.copy()
  for i,j in itertools.combinations(range(len(m)),2):
    d=O[j]-O[i];t=np.clip(((P-O[i])@d)/(d@d),0,1);e=np.linalg.norm(P-O[i]-t[:,None]*d,axis=1)
    s=e+np.where(M[:,i]&M[:,j],0,np.where(M2[:,i]&M2[:,j],3,40));k=s<best
    best[k]=s[k];echt[k]=e[k];res[k]=(N[i]+t[:,None]*(N[j]-N[i]))[k]
  # drie kleuren door elkaar (hoeken): alleen waar twee kleuren niet passen
  sl=np.nonzero(echt>5)[0]
  for i,j,l in itertools.combinations(range(len(m)),3):
    if not len(sl):break
    D=np.stack([O[j]-O[i],O[l]-O[i]],1)
    if np.linalg.matrix_rank(D)<2:continue
    T=(P[sl]-O[i])@np.linalg.pinv(D).T;T=np.clip(T,0,1);S=T.sum(1,keepdims=True);T=T/np.maximum(S,1)
    e=np.linalg.norm(P[sl]-O[i]-T@D.T,axis=1);s=e+4+np.where(M[sl][:,[i,j,l]].all(1),0,np.where(M2[sl][:,[i,j,l]].all(1),3,40));k=s<best[sl]
    q=sl[k];best[q]=s[k];echt[q]=e[k];res[q]=(N[i]+T@np.stack([N[j]-N[i],N[l]-N[i]]))[k]
  u=np.zeros((H,W,3),np.uint8);u[~r]=N[lab[~r]].astype(np.uint8);u[ys,xs]=np.clip(res.round(),0,255)
  Image.fromarray(u).save(f'{uit}/{n}-2027.png')
  w=echt>12;print(n,a.shape[:2],'mengpunten %.2f%%'%(100*r.mean()),'rest>12:',w.sum(),[(int(xs[q]),int(ys[q]),'%02x%02x%02x'%tuple(int(v) for v in P[q])) for q in np.nonzero(w)[0][:3]],flush=True)
