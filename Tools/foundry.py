"""Blender 5.2 geometry helpers. Work in metres, frontage faces positive Y.
The Blender mesh owns smoothing, corner normals, triangulation, UVs and paint.
"""
from pathlib import Path
from math import cos, sin, pi, atan2, ceil
from mathutils import Vector as V, Matrix, Euler
from functools import lru_cache
from contextlib import contextmanager
import struct
import bpy

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "Work" / "Kit"
FOLDER.mkdir(parents=True,exist_ok=True)
TAU = 2*pi
X,Y,Z = V((1,0,0)),V((0,1,0)),V((0,0,1))
AXES = [X,Y,Z]
BLACK = '141a21'
IRON = '43515b'
STEEL = '78828a'
ZINC = 'a6a39a'
RUST = '865038'
WOOD = '875235'
RED = 'b83434'
BONE = 'e1d8bf'
GLASS = '344859'
WHITE = 'ffffff'
AMBER = 'ffab58'
ROSE = 'ff3861'
BLUE = '4bc4ff'
COOL = 'c3eaff'


@lru_cache(maxsize=1500)
def paint(rgb,a):
    return tuple(bytes.fromhex(rgb))+(max(0,min(255,int(a))),)


class Foundry:
    def __init__(self,name,distance=.4,nanite=True):
        self.name = name
        self.df = distance
        self.nanite = nanite
        self.v = []
        self.f = []
        self.m = []
        self.uv = []
        self.rgba = []
        self.smooth = []
        self.palette = []
        self.transform = Matrix.Identity(4)

    @contextmanager
    def local(self,origin=(0,0,0),rot=(0,0,0),scale=(1,1,1)):
        original = self.transform
        self.transform = original @ Matrix.LocRotScale(V(origin),Euler(rot),V(scale))
        try:
            yield self
        finally:
            self.transform = original

    def vertices(self,pts):
        start = len(self.v)
        self.v.extend(tuple(self.transform @ V(p)) for p in pts)
        return list(range(start,len(self.v)))

    def face(self,idx,col=IRON,a=172,mat="Works",uv=None,smooth=False):
        if mat not in self.palette:
            self.palette.append(mat)
        if uv is None:
            origin = V(self.v[idx[0]])
            u = (V(self.v[idx[1]])-origin).normalized()
            n = u.cross(V(self.v[idx[-1]])-origin).normalized()
            v = n.cross(u)
            uv = [(u.dot(V(self.v[i])-origin),v.dot(V(self.v[i])-origin)) for i in idx]
        self.f.append(idx)
        self.m.append(self.palette.index(mat))
        self.uv.extend(uv)
        self.rgba.extend([paint(col,a)]*len(idx))
        self.smooth.append(smooth)

    def quad(self,c,U,W,col=WHITE,a=255,mat='Works',repeat=(1,1),offset=(0,0)):
        """Quad with horizontal U and downward W. U cross W points out."""
        p,u,v = V(c),V(U)*.5,V(W)*.5
        ids = self.vertices([p-u-v,p+u-v,p+u+v,p-u+v])
        r,s = repeat
        a0,b0 = offset
        self.face(ids,col,a,mat,[(a0,b0),(a0+r,b0),(a0+r,b0+s),(a0,b0+s)])

    def panel(self,c,w,h,mat,col=WHITE,a=255,repeat=(1,1),back=False):
        self.quad(c, X*w*(-1 if back else 1), -Z*h, col,a,mat,repeat)

    def box(self,c,sz,col=IRON,a=185,b=0,mat="Works"):
        """Chamfered corners keep small hard-surface highlights alive in rain."""
        p,h = V(c),V(sz)*.5
        b = max(0,min(b,min(h)*.85))
        if not b:
            ids = self.vertices([p+V(((1 if i&1 else -1)*h.x,(1 if i&2 else -1)*h.y,
                                      (1 if i&4 else -1)*h.z)) for i in range(8)])
            for f in [(4,5,7,6),(2,3,1,0),(6,7,3,2),(5,4,0,1),(7,5,1,3),(4,6,2,0)]:
                self.face([ids[i] for i in f],col,a,mat)
            return
        positions,groups = [],{}
        for i in range(8):
            signs = [1 if i & (1<<j) else -1 for j in range(3)]
            for j in range(3):
                pt = V([signs[k]*(h[k] if k==j else h[k]-b) for k in range(3)])
                idx = len(positions)
                positions.append(pt)
                keys = [tuple(signs),tuple(signs[k] if k==j else 0 for k in range(3))]
                keys += [tuple(signs[k] if k!=e else 0 for k in range(3)) for e in range(3) if e!=j]
                for key in keys:
                    groups.setdefault(key,[]).append(idx)
        ids = self.vertices([v+p for v in positions])
        for key,indices in groups.items():
            n = V(key).normalized()
            centre = sum((positions[i] for i in indices),V())/len(indices)
            u = (positions[indices[0]]-centre).normalized()
            v = n.cross(u)
            indices.sort(key=lambda i: atan2((positions[i]-centre).dot(v),(positions[i]-centre).dot(u)))
            self.face([ids[i] for i in indices], col,a,mat)

    def profile(self,centre,rows,col=IRON,a=185,mat="Works",n=16,smooth=True,caps=True,axis=Z):
        # Rows are (distance, radiusA, optional radiusB, optional shiftA, optional shiftB).
        norm = V(axis).normalized()
        u = norm.orthogonal().normalized()
        v = norm.cross(u).normalized()
        if norm == Z:
            u,v = X,Y
        points = []
        for row in rows:
            t,r = row[:2]
            s = row[2] if len(row)>2 else r
            ox,oy = row[3:] if len(row)>3 else (0,0)
            o = V(centre)+norm*t+u*ox+v*oy
            points.append(self.vertices([o+u*(r*cos(j*TAU/n))+v*(s*sin(j*TAU/n)) for j in range(n)]))
        for i in range(len(points)-1):
            prev,nxt = points[i:i+2]
            for j in range(n):
                k = (j+1)%n
                u0,u1 = j*TAU/n*rows[i][1],(j+1)*TAU/n*rows[i][1]
                v0,v1 = rows[i][0],rows[i+1][0]
                uv = [(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
                if v0==v1: uv = None
                self.face([prev[j],prev[k],nxt[k],nxt[j]],col,a,mat,uv,smooth)
        if caps:
            self.face(points[0][::-1],col,a,mat)
            self.face(points[-1],col,a,mat)

    def rod(self,start,end,r,col=IRON,a=195,mat="Works",n=10,r2=None):
        axis = V(end)-V(start)
        if axis.length < .0001:
            return
        self.profile(start,[(0,r),(axis.length,r if r2 is None else r2)],col,a,mat,n,True,True,axis)

    def bulb(self,c,r,col=AMBER,a=158,mat="Lamp",n=14,segments=9):
        if isinstance(r,tuple):
            rx,ry,rz = r
        else:
            rx=ry=rz=r
        angles = [-1.515+3.03*k/segments for k in range(segments+1)]
        rows = [(sin(t)*rz,cos(t)*rx,cos(t)*ry) for t in angles]
        self.profile(c,rows,col,a,mat,n)

    def tube(self,path,r,col=BLACK,a=117,mat="Works",n=7,loop=False):
        verts = [V(p) for p in path]
        rings = []
        u = (verts[1]-verts[0]).orthogonal().normalized()
        for i,p in enumerate(verts):
            nxt = verts[(i+1)%len(path)] if loop or i+1<len(path) else p
            prev = verts[i-1] if loop or i>0 else p
            axis = (nxt-prev).normalized()
            u = (u-axis*u.dot(axis)).normalized()
            if not u.length: u = axis.orthogonal().normalized()
            v = axis.cross(u).normalized()
            rings.append(self.vertices([p+r*(u*cos(k*TAU/n)+v*sin(k*TAU/n)) for k in range(n)]))
        for i in range(0 if loop else 1,len(rings)):
            before,after = rings[i-1],rings[i]
            for j in range(n):
                k = (j+1)%n
                self.face([before[j],before[k],after[k],after[j]],col,a,mat,smooth=True)

    def hoop(self,c,r,width,col=STEEL,a=210,mat="Works",axis=Z,n=28,detail=6):
        v = V(axis).normalized()
        u = v.orthogonal().normalized()
        w = v.cross(u)
        self.tube([V(c)+r*(u*cos(i*TAU/n)+w*sin(i*TAU/n)) for i in range(n)],width,col,a,mat,detail,True)

    def save(self):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.v,[],self.f)
        for key in self.palette:
            name = "M_"+key
            mesh.materials.append(bpy.data.materials.get(name) or bpy.data.materials.new(name))
        mesh.polygons.foreach_set('material_index',self.m)
        mesh.polygons.foreach_set('use_smooth',self.smooth)
        uv = mesh.uv_layers.new(name="RainUV")
        uv.data.foreach_set('uv', [v for p in self.uv for v in p])
        colour = mesh.color_attributes.new(name="Finish",type='BYTE_COLOR',domain='CORNER')
        colour.data.foreach_set('color_srgb',[v/255 for p in self.rgba for v in p])
        mesh.update()
        mesh.calc_loop_triangles()
        obj = bpy.data.objects.new(self.name,mesh)
        bpy.context.collection.objects.link(obj)
        fpath = FOLDER/(self.name+".astra")
        def write_id(f,name):
            buf = name.encode('ascii')
            f.write(struct.pack("B",len(buf))+buf)
        # Save a compact, lossless editor transfer stream. UE assets do not require it at run time.
        with fpath.open('wb') as f:
            f.write(b'AST1')
            write_id(f,self.name)
            f.write(struct.pack("<IIIfB",len(mesh.vertices),len(mesh.loop_triangles),len(self.palette),self.df,int(self.nanite)))
            for mat in mesh.materials:
                write_id(f,mat.name)
            point = struct.Struct("<3f").pack
            corner = struct.Struct("<I5f4B").pack
            for v in mesh.vertices:
                f.write(point(*(v.co*100)))
            normals = mesh.corner_normals
            verts = mesh.loops
            coords = uv.data
            cols = colour.data
            for tri in mesh.loop_triangles:
                f.write(bytes((tri.material_index,)))
                for loop in tri.loops:
                    f.write(corner(verts[loop].vertex_index,*normals[loop].vector,*coords[loop].uv,
                                   *(int(x*255+.5) for x in cols[loop].color_srgb)))
        print(f"Kit {self.name:20} {len(mesh.loop_triangles):6} triangles {len(self.palette):2} sections", flush=True)
        return obj
