import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np,gmsh as g,skfem as sk
from skfem.models.elasticity import linear_elasticity,lame_parameters
from scipy.sparse.linalg import spsolve
g.initialize();g.option.setNumber('General.Terminal',0)
import sys
for i in sys.argv[1:] or ['raw1','elbow','raw5','wrist','fore','outer','fan','rudder','saddle','post0','root','tip']:
 for h in ([1.5,1.05] if i in ['raw1','raw5','elbow','wrist'] else [6,4.4] if i in ['root','tip','fan','rudder','outer','fore'] else [3.2,2.3]):
  g.clear();g.model.occ.importShapes('V18/'+i+'.step');g.model.occ.synchronize()
  g.option.setNumber('Mesh.MeshSizeMax',h);g.option.setNumber('Mesh.MeshSizeMin',h*.2);g.option.setNumber('Mesh.MeshSizeFromCurvature',12)
  g.model.mesh.generate(3)
  tags,p,_=g.model.mesh.getNodes();p=p.reshape(-1,3)[np.argsort(tags)]
  t=g.model.mesh.getElementsByType(4)[1].reshape(-1,4).astype(int)-1
  vol=abs(np.linalg.det(p[t[:,1:]]-p[t[:,0:1]]))
  assert vol.min()>1e-11
  m=sk.MeshTet(p.T.copy(),t.T.copy());basis=sk.Basis(m,sk.ElementVector(sk.ElementTetP1()),intorder=1)
  la,mu=lame_parameters(1600,.36)
  K=sk.asm(linear_elasticity(la,mu),basis)
  x,y,z=p.T;f=np.zeros_like(p)
  def near(a,b,r):return np.hypot(x-a,y-b)<r
  if i=='stand':
   fixed=(z<-10.39)&(np.hypot(abs(x)-5,y+83)<4)
   load=z>46;v=[2,0,0]
  elif i=='carrier':
   fixed=(z>-14.41)&(np.hypot(x,abs(y+126.5)-4.9)<4)
   load=(abs(z+23.8)<.001)&(np.hypot(x,y+126.5)<7);v=[0,0,4]
   l=(abs(z+31)<.01)&(x>28);f[l,0]=2/l.sum()
  elif i=='front':
   fixed=z>-10.41;load=z<-47.59;v=[0,0,6]
   for s in [-1,1]:
    l=load&near(21+s*7,30,4);f[l,2]+=s*258/14/l.sum()
  elif i in ('raw1','elbow','raw5','wrist'):
   a,b,c,d=(36.715,7.33,125.284,-35.368) if i in ('raw1','elbow') else (101.331,-36.197,160.777,.789)
   fixed=near(a,b,2.2)|near(c,d,2.2);load=near((a+c)/2,(b+d)/2,5);v=[0,0,-2.]
  elif i in ('fore','outer'):
   if i=='fore':
    fixed=near(125.284,-35.37,2.2)|near(114.72,-37.46,2);load=near(142.316,-29.121,3.6)&(z<-2);v=[-1.49,1.33,0]
   else:
    fixed=near(160.78,.79,2)|near(173.43,.66,2.2);load=near(142.675,-.404,3.6)&(z>19);v=[1.06,-1.696,0]
  elif i=='fan':
   fixed=(abs(abs(x)-18)<2)&((abs(y+148)<2)|(abs(y+171)<2));load=y<-293;v=[0,0,1]
  elif i=='rudder':
   fixed=(z<64)&(np.hypot(abs(x)-12,y+119)<2);load=z>154;v=[.5,0,0]
  elif i=='post0':
   fixed=z<14.21;load=z>24.49;v=[1,0,0]
  elif i=='saddle':
   fixed=z<6.21;load=z>35.79;v=[0,1,0]
  elif i in ('root','tip'):
   fixed=(near(196,4,3.7)|near(269,-26,3.7))&(z<24.51) if i=='tip' else (near(94,-34,3.7)|near(118,-38,3.7))&(z<35.81)
   load=x>(297 if i=='tip' else 161);v=[0,0,-1]
  elif i=='clamp':
   a,b,c,d=(196,4,269,-26) if i=='tip' else (90,-45,108,-50)
   dist=np.minimum(np.hypot(x-a,y-b),np.hypot(x-c,y-d))
   fixed=(dist<3.9)&(abs(z-dict(root=6.2,tip=14.2,clamp=5)[i])<.001)
   load=x>dict(root=161,tip=297,clamp=107)[i]
   if i=='clamp':fixed=(dist<1.1);load=(dist>5)
   v=[0,0,-1.]
  elif i in ('hood','belly'):
   X,Y,H=(49.8,[24.8,35.2],-6) if i=='hood' else (39,[-5,12],-10.4)
   fixed=(abs(z-H)<.001)&(np.minimum(*[np.hypot(abs(x)-X,y-b) for b in Y])<4.4)
   load=y>121 if i=='hood' else y<-46
   v=[0,0,-3.]
  elif i=='beak':
   fixed=np.hypot(abs(x)-21,z-22)<2.5;load=z<-5;v=[0,-.5,0]
  else:
   u=(-(x-36.5)*23+(y-98)*56)/np.hypot(23,56)
   fixed=np.minimum(np.hypot(u+13,z-24),np.hypot(u-5,z-24))<2
   load=u<(-17 if i=='eye' else 1);v=[-.5,0,0]
  assert fixed.sum()>=3 and load.sum()>0
  f[load]+=np.array(v)/load.sum()
  D=np.repeat(fixed,3);u=np.zeros(K.shape[0]);u[~D]=spsolve(K[~D][:,~D],f.ravel()[~D])
  res=K@u-f.ravel()
  grad=basis.interpolate(u).grad[:,:,:,0];sig=mu*(grad+grad.swapaxes(0,1))+la*np.eye(3)[:,:,None]*np.trace(grad)
  vm=np.sqrt(1.5*np.sum((sig-np.eye(3)[:,:,None]*np.trace(sig)/3)**2,axis=(0,1)))
  print(i,h,len(t),round(np.linalg.norm(u.reshape(-1,3),axis=1).max(),5),round(vm.max(),3),round(np.percentile(vm,99),3),np.linalg.norm((res+f.ravel()).reshape(-1,3).sum(0)),np.linalg.norm(res[~D]),flush=True)
g.finalize()
