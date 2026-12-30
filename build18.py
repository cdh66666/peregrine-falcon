from falcon17 import q,box,zc,symmetric
from pathlib import Path
import math,sys
D=Path('V18')
def original(i):return q.importers.importStep(str(D/f'raw{i}.step')).solids().val()
def save(k,m,pair=False):
 m=m.clean()
 assert m.isValid() and len(m.Solids())==1,(k,len(m.Solids()))
 print(k,round(m.Volume()),flush=True)
 for name,b in [(k,m)]+([(k+'L',m.mirror('YZ'))] if pair else []):
  b.exportStep(str(D/f'{name}.step'));b.exportStl(str(D/f'{name}.stl'),tolerance=.012,angularTolerance=.14)
def slot(x,y,X,Y,r,z,h):
 return q.Workplane('XY',origin=((x+X)/2,(y+Y)/2,z)).slot2D(math.hypot(X-x,Y-y)+2*r,2*r,math.degrees(math.atan2(Y-y,X-x))).extrude(h).val()
def links():
 for k,i,x,y,X,Y,z in [('elbow',1,36.715,7.33,125.284,-35.368,-7.2),('wrist',5,101.331,-36.197,160.777,.789,21.4)]:
  f=10/math.hypot(X-x,Y-y);g=f*3.2 if i==1 else f
  m=original(i).fuse(slot(x+(X-x)*g,y+(Y-y)*g,X-(X-x)*f,Y-(Y-y)*f,4.45,z,2.4))
  save(k,m,True)
 for k,i,x,y,angles in [('fore',2,125.284,-35.368,[154.26,48.26]),('outer',4,160.777,.789,[211.89,326.84])]:
  m=original(i)
  for a,side in zip(angles,[1,-1] if i==2 else [-1,1]):
   t=math.radians(a);l=21 if i==4 and side>0 else 14 if i==2 and side>0 else 16;h=(7.6 if i==2 and side>0 else 8.55)*side
   X=x+l*math.cos(t)-h*math.sin(t);Y=y+l*math.sin(t)+h*math.cos(t)
   print(k,round(X,3),round(Y,3))
   if i==4:
    if side<0:m=m.fuse(slot(x-2,y,X,Y,4.15,13,4.4)).cut(zc(x,y,12,1.37,7))
    m=m.fuse(zc(X,Y,16,3.4,6))
   else:
    m=m.fuse(zc(X,Y,-4.65,2.4 if side>0 else 3.4,5.6))
  save(k,m,True)
def wing(k,rows,z,holes):
 def wire(row):
  x,f,b,H=row;c=f-b
  def pt(t,h):return q.Vector(x,f-c*t,z+h)
  A=pt(0,0);B=pt(0,2);C=pt(.30,H);E=pt(1,2);F=pt(1,0)
  line=q.Edge.makeLine;curve=q.Edge.makeBezier
  return q.Wire.assembleEdges([line(A,B),curve([B,pt(0,H*.84),pt(.13,H),C]),curve([C,pt(.57,H),pt(.86,3.1),E]),line(E,F),line(F,A)])
 m=q.Solid.makeLoft([wire(r) for r in rows],ruled=True)
 for x,y in holes:
  m=m.cut(zc(x,y,z-1,1.25,20),zc(x,y,z+2.8,2.24,16))
 save(k,m,True)
def wings():
 wing('root',[(70,31,-28,7),(77,40,-41,9),(94,44,-51,11),(115,45,-56,11.6),(151,42,-54,11),(170,35,-36,8),(174,31,-26,6.8)],35.8,[(94,-34),(118,-38)])
 wing('tip',[(157,28,-29,7),(168,43,-39,9.2),(201,43,-40,10),(233,36,-42,9.7),(268,22,-41,8.4),(290,3,-43,6.5),(307,-24,-45,4.5),(312,-37,-43,3)],24.5,[(196,4),(269,-26)])
 m=slot(90,-45,108,-50,3.75,6.2,29.6)
 for x,y in [(90,-45),(108,-50)]:m=m.cut(zc(x,y,5,1.2,32),zc(x,y,10.6,2.25,27))
 m=m.fuse(slot(90,-45,94,-34,3.7,30,5.8),slot(108,-50,118,-38,3.7,30,5.8))
 for x,y in [(90,-45),(108,-50)]:m=m.cut(zc(x,y,20,2.25,18))
 for x,y in [(94,-34),(118,-38)]:m=m.cut(zc(x,y,30.6,.85,6))
 save('saddle',m,True)
 for i,(x,y) in enumerate([(196,4),(269,-26)]):
  m=zc(x,y,14.2,4.4,10.3).cut(zc(x,y,13,.85,14))
  save('post'+str(i),m,True)
def tails():
 m=original(15).cut(box(0,-282,20,200,180,30))
 p=q.Workplane('XY',origin=(0,0,29)).polyline(symmetric([(22.8,-191),(31,-208),(56,-229),(78,-254),(89,-275),(86,-283),(66,-294),(35,-301),(5,-304)])).close().extrude(2.2).edges('|Z').fillet(4).edges('>Z').chamfer(.55).val()
 m=m.fuse(p)
 for s in [-1,1]:
  m=m.fuse(slot(s*13.5,-191,s*28,-274,1.5,30.6,2.8))
 save('fan',m)
 m=original(90).cut(box(0,-160,64,50,230,140))
 p=q.Workplane('YZ',origin=(-1.2,0,0)).polyline([(-126,63.6),(-137,86),(-170,138),(-190,160),(-202,163),(-243,163),(-249,157),(-239,122),(-215,87),(-187,63.6)]).close().extrude(2.4).edges('|X').filter(lambda e:e.Center().z>70).fillet(6).val()
 save('rudder',m.fuse(p))
if __name__=='__main__':
 for n in sys.argv[1:]:globals()[n]()
