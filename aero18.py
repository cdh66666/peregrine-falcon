import sys
sys.path.insert(0,'V18/deps')
import neuralfoil as nf
from pathlib import Path
import numpy as np
import trimesh as tr
def get18(k):return tr.load(Path('V18')/(k+'.stl'))
from scipy.interpolate import interp1d
from shapely.geometry import MultiPoint
g1,g2=[MultiPoint(get18(k).vertices[:,:2]).convex_hull for k in ('root','tip')]
S=2*g1.union(g2).area*1e-6
print('S',S,'AR',.624**2/S)
for k,x in [('root',114),('tip',221)]:
 m=get18(k);s=m.section([1,0,0],[x,0,0]);v=max(s.discrete,key=len)[:,1:]
 u=(v[:,0].max()-v[:,0])/np.ptp(v[:,0]);z=(v[:,1]-v[:,1].min())/np.ptp(v[:,0])
 # Normalise with blunt leading-edge midpoint and measured trailing-edge thickness.
 p=np.c_[u,z];p=p[p[:,1]>1e-5];p=p[np.argsort(p[:,0])]
 p=np.vstack([p[::-1],[0,1/np.ptp(v[:,0])],[0,0],[.25,0],[.5,0],[.75,0],[1,0]])
 print(k,np.ptp(v[:,0]),p.shape)
 a=nf.get_aero_from_coordinates(p,alpha=np.array([0.,2.1956,4.]),Re=10*np.ptp(v[:,0])/.015)
 print({k:a[k] for k in ['CL','CD','analysis_confidence']})
