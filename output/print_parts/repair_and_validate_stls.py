import glob,struct,collections,math,json,os,tempfile
from pathlib import Path
P=Path(__file__).resolve().parent
report={}
for path in sorted(glob.glob(str(P/'试制STL'/'*'/'*.stl'))):
 b=Path(path).read_bytes(); n=struct.unpack_from('<I',b,80)[0]; triangles=[]; seen=set(); removed=0
 low=[float('inf')]*3; high=[float('-inf')]*3; edges=collections.Counter(); signed_volume=0.0
 for i in range(n):
  vals=struct.unpack_from('<12fH',b,84+i*50)
  pts=[tuple(round(vals[k+j],4) for j in range(3)) for k in (3,6,9)] # 0.0001mm tolerance
  if len(set(pts))!=3: removed+=1; continue
  key=tuple(sorted(pts))
  if key in seen: removed+=1; continue
  u=tuple(pts[1][j]-pts[0][j] for j in range(3)); v=tuple(pts[2][j]-pts[0][j] for j in range(3))
  cross=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]); mag=math.sqrt(sum(q*q for q in cross))
  if mag<1e-10: removed+=1; continue
  seen.add(key); normal=tuple(q/mag for q in cross); triangles.append((normal,pts))
  for a,c in ((0,1),(1,2),(2,0)): edges[tuple(sorted((pts[a],pts[c])))] += 1
  for p in pts:
   for j in range(3): low[j]=min(low[j],p[j]); high[j]=max(high[j],p[j])
  p,q,r=pts; signed_volume+=(p[0]*(q[1]*r[2]-q[2]*r[1])-p[1]*(q[0]*r[2]-q[2]*r[0])+p[2]*(q[0]*r[1]-q[1]*r[0]))/6
 bad=sum(v!=2 for v in edges.values()); info={'size_mm':[round(high[i]-low[i],3) for i in range(3)],'triangles':len(triangles),'removed_submicron_or_duplicate_faces':removed,'edges_not_shared_by_two_faces':bad,'volume_cm3':round(abs(signed_volume)/1000,3)}
 if bad: print('FAIL',os.path.basename(path),info); raise RuntimeError('Non-manifold after cleanup: '+path)
 result=bytearray(b'Cleaned print trial; coordinates in millimetres'.ljust(80,b'\0')); result+=struct.pack('<I',len(triangles))
 for normal,pts in triangles: result+=struct.pack('<12fH',*(normal+pts[0]+pts[1]+pts[2]),0)
 tmp=Path(path+'.tmp'); tmp.write_bytes(result); os.replace(tmp,path)
 report[str(Path(path).relative_to(P))]=info; print('STL OK',os.path.basename(path),info)
(P/'STL尺寸与闭合检查.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
