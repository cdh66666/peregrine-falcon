import cadquery as q,math
from pathlib import Path
D=Path('V17');D.mkdir(exist_ok=True)
def save(n,m):
 m=m.clean()
 assert m.isValid() and len(m.Solids())==1,(n,len(m.Solids()))
 print(n,round(m.Volume()),flush=True)
 m.exportStep(str(D/(n+'.step')));m.exportStl(str(D/(n+'.stl')),tolerance=.01,angularTolerance=.11)
def zc(x,y,z,r,h):return q.Solid.makeCylinder(r,h,(x,y,z))
def box(x,y,z,a,b,h):return q.Workplane('XY',origin=(x,y,z)).box(a,b,h,centered=(True,True,False)).val()
def wing(n,pts,z,face,holes):
 m=q.Workplane('XY',origin=(0,0,z)).polyline(pts).close().extrude(2.2).edges('|Z').fillet(4).edges('<Z').fillet(.8).edges('>Z').chamfer(.42).val()
 for x,y in holes:
  pad=zc(x,y,face,3.85,z-face+.3)
  m=m.fuse(pad)
 def rib(x,y,X,Y,w,h):
  nonlocal m
  p=q.Workplane('XY',origin=((x+X)/2,(y+Y)/2,z-h)).slot2D(math.hypot(x-X,y-Y)+w,w,math.degrees(math.atan2(Y-y,X-x))).extrude(h+.1).edges('<Z').fillet(.7).val()
  m=m.fuse(p)
 if n=='root':
  rib(88,-43,73,24,3,2);rib(109,-48,140,14,3,2)
  rib(93,-45.83,105,-49.17,2.9,7)
 else:
  rib(196,4,269,-26,3,1.4);rib(196,4,231,26,2.8,1.3);rib(190,5,164,25,2.8,1.3)
  for x,y,l in [(255,2,40),(266,0,36),(278,-2,29)]:
   m=m.cut(q.Workplane('XY',origin=(x,y,23)).slot2D(l,3.6,-49).extrude(5).val())
 for x,y in holes:
  if n=='root':m=m.cut(zc(x,y,5,1.2,30),zc(x,y,10.6,2.28,24))
  else:m=m.cut(zc(x,y,face-1,.85,8))
 save(n,m);save(n+'L',m.mirror('YZ'))
def wings():
 clamp=q.Workplane('XY',origin=(99,-47.5,2.15)).slot2D(27,8,-15.524).extrude(2.85).edges('<Z').chamfer(.32).val()
 for x,y in [(90,-45),(108,-50)]:clamp=clamp.cut(zc(x,y,1,.85,5))
 save('clamp',clamp);save('clampL',clamp.mirror('YZ'))
 wing('root',[(60,38),(96,44),(136,45),(171,37),(176,-35),(152,-54),(115,-56),(87,-50),(66,-39),(59,-20)],29.6,6.2,[(90,-45),(108,-50)])
 wing('tip',[(156,29),(168,43),(204,43),(241,34),(274,17),(309,-27),(313,-46),(271,-41),(233,-42),(201,-40),(165,-39),(156,-32)],24.2,14.2,[(196,4),(269,-26)])
def symmetric(a):return a+[(-x,y) for x,y in a[::-1]]
def loft(rows):
 return q.Solid.makeLoft([q.Wire.makePolygon([q.Vector(x,y,z) for x,y in symmetric(a)],close=True) for z,a in rows],ruled=True)
def upper():
 # Print from dorsal plane down. Ruled faces expand by less than one mm per layer-mm.
 a=[(23,-48),(41,-27),(56,9),(56,47),(48,70),(25,126),(21.4,131)]
 b=[(16,-37),(30,-18),(43,10),(43,45),(36,65),(16,113),(11,118)]
 def inset(p,k):return [(x-2.6,y+3 if i==0 else y-3 if i>=5 else y) for i,(x,y) in enumerate(p)]
 m=loft([(-20,a),(36,a),(55,b)]).cut(loft([(-21,inset(a,0)),(35,inset(a,0)),(52.5,inset(b,0))]))
 m=m.cut(box(0,-44,-23,150,122,55.8),box(0,56,-23,150,78,17),box(0,120,-25,36,41,64))
 m=m.cut(q.Workplane('YZ',origin=(-70,0,0)).polyline([(75,-26),(140,-26),(140,10),(75,-17)]).close().extrude(140).val())
 for y in [50,59,68,77]:
  for s in [-1,1]:
   m=m.cut(q.Workplane('XY',origin=(s*12,y,50)).slot2D(17,4,-s*16).extrude(8).val())
 for y in [-22,-13,-4]:
  m=m.cut(q.Workplane('XY',origin=(0,y,50)).slot2D(45+y*.65,4).extrude(8).val())
 for s in [-1,1]:
  x=s*49.8
  m=m.fuse(q.Workplane('XY',origin=(s*50.3,30,-6)).box(9.6,20,61,centered=(True,True,False)).edges('|Z').fillet(3).val())
  for y in [24.8,35.2]:
   m=m.cut(zc(x,y,-7,1.32,64),zc(x,y,-1.6,2.65,60))
  m=m.fuse(box(s*21,126,10,5.8,10,25.9)).cut(q.Solid.makeCylinder(.87,10,(21*s,122,22),(0,1,0)))
 n=q.Vector(56,23,0).normalized();u=q.Vector(-n.y,n.x,0);o=q.Vector(48-23*28/56,98,24)
 def eye(x,d,r,l):return q.Solid.makeCylinder(r,l,o+u*x+n*d,n)
 mask=q.Workplane(q.Plane(o,xDir=u,normal=n)).polyline([(-23,10),(-6,10),(12,7),(19,3),(15,-3),(6,-8),(-11,-15),(-7,-6),(-16,-3)]).close().extrude(2.5).edges(q.selectors.ParallelDirSelector(n)).fillet(1.7).val()
 for x in [-13,5]:
  mask=mask.cut(eye(x,-1,1.23,6))
  hole=eye(x,-5,.87,7)
  m=m.cut(hole,hole.mirror('YZ'))
 mask=mask.cut(eye(5,1.8,6.2,2))
 save('eye',mask);save('eyeL',mask.mirror('YZ'))
 iris=eye(5,1.8,6,2).cut(eye(5,1,1.25,5))
 save('iris',iris);save('irisL',iris.mirror('YZ'))
 def disc(x,z,r):return q.Solid.makeCylinder(r,3,(x,131,z),(0,1,0))
 ring=disc(0,22,22).fuse(disc(21,22,3.4),disc(-21,22,3.4)).cut(disc(0,22,16.5),disc(21,22,1.25),disc(-21,22,1.25))
 beak=q.Workplane('XZ',origin=(0,134,0)).polyline([(-8,3),(8,3),(4,-5),(0,-10),(-4,-5)]).close().extrude(3).edges('|Y').fillet(1.4).val()
 save('beak',ring.fuse(beak))
 save('hood',m)
def lower():
 a=[(26,-59),(34,-44),(45,-5),(45,15),(42,19)]
 b=[(23,-54),(28,-40),(36,-4),(36,12),(34,15)]
 def inset(p):return [(x-2.6,y+3 if i==0 else y-3 if i==4 else y) for i,(x,y) in enumerate(p)]
 m=loft([(-41,b),(-26,a),(-11,a)]).cut(loft([(-38.4,inset(b)),(-25,inset(a)),(-9,inset(a))]))
 m=m.cut(box(0,-57,-45,48,19,40),box(0,17,-44,48,11,36))
 for s in [-1,1]:
  for y in [-5,12]:
   x=39*s
   m=m.fuse(zc(x,y,-41,4.7,30.6)).cut(zc(x,y,-42,1.32,34),zc(x,y,-42,2.6,27.2))
 save('belly',m)
if __name__=='__main__':wings();upper();lower()
