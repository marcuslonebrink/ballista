"""RFQ-only copperless faceplate CAM. Black in outlined SVG = positive white ink.
Source art from 015C, exact 101.30 x 128.50 mm. 20 um raster regions, no thickening.
Gerber at origin top-left, +X right, -Y down, Excellon matches."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as ndi
import csv, subprocess, json, re
P=Path(__file__).resolve().parents[1]; F=P/'mechanical'; A=P/'build/faceplate'; C=A/'CAM'; C.mkdir(parents=True,exist_ok=True)
W,H=101.3,128.5; pix=.02; nx,ny=round(W/pix),round(H/pix)
png=A/'front_ink_20um.png'
subprocess.run(['inkscape',str(F/'artwork/front_ink_path.svg'),f'--export-width={nx}',f'--export-height={ny}','--export-background-opacity=0',f'--export-filename={png}'],check=True,capture_output=True)
im=Image.open(png).convert('RGBA'); assert im.size==(nx,ny)
z=np.asarray(im)[:,:,3]>=128
# Binary mask exact after 50% coverage threshold. Merge identical horizontal runs on consecutive rows.
ongoing={};rect=[]
for y,row in enumerate(z):
 a=np.flatnonzero(np.diff(np.r_[False,row,False].astype(np.int8)))
 runs=set(zip(a[::2],a[1::2]))
 for k,y0 in ongoing.items():
  if k not in runs:rect.append((*k,y0,y))
 ongoing={k:ongoing.get(k,y) for k in runs}
for k,y0 in ongoing.items():rect.append((*k,y0,ny))
def head(fn):
 return f'G04 BALLISTA 017 RFQ ONLY - not fabrication release*\n%TF.FileFunction,{fn}*%\n%FSLAX46Y46*%\n%MOMM*%\n%LPD*%\nG01*\n'
def xy(x,y,op):return f'X{round(x*1e6)}Y{round(-y*1e6)}D{op:02d}*\n'
def save(name,s):(C/('BALLISTA_IMPETUS_017.'+name)).write_text(s+'M02*\n')
ink=head('Legend,Top')+'%ADD10C,0.010000*%\nD10*\n'
for x0,x1,y0,y1 in rect:
 x0,x1,y0,y1=[v*pix for v in (x0,x1,y0,y1)]
 ink+='G36*\n'+xy(x0,y0,2)+xy(x1,y0,1)+xy(x1,y1,1)+xy(x0,y1,1)+xy(x0,y0,1)+'G37*\n'
save('gto',ink)
# Copperless substrate and no soldermask openings (requested black mask on both sides).
for ext,fn in [('gtl','Copper,L1,Top'),('gbl','Copper,L2,Bot'),('gts','Soldermask,Top'),('gbs','Soldermask,Bot')]:
 save(ext,head(fn)+'%ADD10C,0.010000*%\n')
save('gm1',head('Profile,NP')+'%ADD10C,0.050000*%\nD10*\n'+xy(0,0,2)+xy(W,0,1)+xy(W,H,1)+xy(0,H,1)+xy(0,0,1))
holes=list(csv.DictReader(open(F/'faceplate_drill_013.csv')))
assert len(holes)==15
ds=sorted(set(float(h['hole_mm']) for h in holes))
s='M48\n; BALLISTA IMPETUS 017 - RFQ only, all 15 finished holes NPTH\n; #@! TF.FileFunction,NonPlated,1,2,NPTH\nFMAT,2\nMETRIC\n'
for i,d in enumerate(ds,1):s+=f'T{i:02d}C{d:.3f}\n'
s+='%\nG90\nG05\n'
for i,d in enumerate(ds,1):
 s+=f'T{i:02d}\n'
 for h in holes:
  if float(h['hole_mm'])==d:s+=f"X{float(h['x_mm']):.3f}Y{-float(h['y_mm']):.3f}\n"
(C/'BALLISTA_IMPETUS_017-NPTH.drl').write_text(s+'M30\n')
# Reparse generated silk regions and confirm identical ink pixels.
encoded=(C/'BALLISTA_IMPETUS_017.gto').read_text(); vs=re.findall(r'G36\*\n(.*?)G37\*',encoded,re.S)
recon=np.zeros(z.shape,bool)
for v in vs:
 coords=np.array(re.findall(r'X(-?\d+)Y(-?\d+)D\d+\*',v),dtype=int);xx=coords[:,0]/1e6/pix;yy=-coords[:,1]/1e6/pix
 recon[round(yy.min()):round(yy.max()),round(xx.min()):round(xx.max())]=True
assert np.array_equal(recon,z)
# Silkscreen clearance to hole edges and board outline based on actual ink geometry.
yy,xx=np.nonzero(z);xx=(xx+.5)*pix;yy=(yy+.5)*pix
clear=[]
for h in holes:
 x,y,d=[float(h[k]) for k in ('x_mm','y_mm','hole_mm')]
 c=float(np.min(np.hypot(xx-x,yy-y))-d/2);clear.append(dict(ref=h['ref'],minimum_ink_to_hole_edge_mm=round(c,4)))
with open(A/'faceplate_ink_hole_clearance.csv','w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(clear[0]));w.writeheader();w.writerows(clear)
edge=min(xx.min(),W-xx.max(),yy.min(),H-yy.max())
# Screen 0.15 mm line guidance by opening circular radius 0.075 mm.
rad=.075/pix;rr=int(np.ceil(rad));Y,X=np.mgrid[-rr:rr+1,-rr:rr+1];opened=ndi.binary_opening(z,structure=(X**2+Y**2)<=rad**2)
und=z&~opened
# This is a conservative raster screen, flags corner tips too, not a print process guarantee.
report=dict(width_mm=W,height_mm=H,holes=len(holes),ink_raster_pitch_mm=pix,ink_region_count=len(rect),exact_bitmap_roundtrip=True,ink_pixel_count=int(z.sum()),min_outline_clearance_mm=round(float(edge),4),min_hole_clearance_mm=min(r['minimum_ink_to_hole_edge_mm'] for r in clear),ink_pixel_fraction_removed_by_0p15mm_opening=float(und.sum()/z.sum()),warning='Small serif tips and other features flagged; factory print DFM and actual proof required. Black positive SVG means white ink. No automatic artwork modification.')
(A/'faceplate_CAM_audit.json').write_text(json.dumps(report,indent=2))
# assemble clear dark appearance without illustrative knobs; holes actual nominal centres.
a=Image.fromarray(np.uint8(z)*255);v=Image.new('RGB',(nx,ny),(31,33,34));v.paste((241,240,235),(0,0,nx,ny),a)
d=ImageDraw.Draw(v)
for h in holes:
 x,y,r=[float(h[n])/pix for n in ('x_mm','y_mm','hole_mm')];r/=2
 d.ellipse((x-r,y-r,x+r,y+r),fill=(234,235,237),outline=(10,10,10),width=2)
v.thumbnail((1120,1420),Image.Resampling.LANCZOS);v.save(A/'FR4_candidate_front_with_holes.png')
print(json.dumps(report,indent=2))
