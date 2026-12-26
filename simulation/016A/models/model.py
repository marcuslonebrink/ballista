"""Fresh 014A circuit deck. No design edits. All IC substitutes clearly marked.
BBD open-loop independent double output source or continuous-delay analog approximation."""
from pathlib import Path
import csv, json, xml.etree.ElementTree as ET, re, subprocess, sys, numpy as np
P=Path(__file__).resolve().parents[1]; E=P/'evidence'; D=P/'results'; M=P/'models'; C=M/'generated'; C.mkdir(exist_ok=True)
parts={r['ref']:r for r in csv.DictReader(open(E/'parts.csv')) if r['kind']!='FLAG'}
r=ET.parse(E/'current_014A.net.xml').getroot()
components={c.get('ref'):(c.findtext('value'),c.findtext('footprint')) for c in r.findall('components/comp')}
assert set(parts)==set(components)
assert all((p['value'],p['footprint'])==components[k] for k,p in parts.items())
net_names=[n.get('name') for n in r.findall('nets/net')]
leaf=lambda s:s.split('/')[-1].lower()
assert len(set(map(leaf,net_names)))==len(net_names)
pins={(a.get('ref'),a.get('pin')):leaf(n.get('name')) for n in r.findall('nets/net') for a in n.findall('node')}
assert len(pins)==687
parents={}
def root(x):
 while x in parents:x=parents[x]
 return x
for a,b in [('J7','J8'),('J9','J10')]:
 for k in range(1,17):
  aa,bb=root(pins[a,str(k)]),root(pins[b,str(k)])
  if aa!=bb:parents[aa]=bb
def n(ref,k):
 name=root(pins[ref,str(k)])
 return '0' if name=='gnd' else re.sub('[^a-z0-9_]','_',name)
with (E/'pin_to_sim_node.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['ref','pin','net_leaf','sim_node']);w.writerows((ref,pin,x,n(ref,pin)) for (ref,pin),x in sorted(pins.items()))
assert n('U30',1)=='vplus' and n('U30',2)=='0' and n('U30',3)=='v5'
for i in range(1,5):
 assert n(f'U1{i}',2)==n(f'U2{i}',2) and n(f'U1{i}',6)==n(f'U2{i}',4)
 assert n(f'U1{i}',4)==n(f'U2{i}',8) and n(f'U1{i}',5)==n(f'U2{i}',1)=='v5'
trims={int(r['channel']):r for r in csv.DictReader(open(E/'clock_trims.csv'))}
MODELS={
 'weak':'.model QN NPN(IS=1e-13 BF=100 BR=1)',
 'generic2p42':'.model QN NPN(IS=1e-14 BF=500 BR=2.42 VAF=100 CJE=10p CJC=4p TF=.5n)',
 'generic5':'.model QN NPN(IS=1e-14 BF=500 BR=5 VAF=100 CJE=10p CJC=4p TF=.5n)',
 'archive548':'.model QN NPN(IS=1.95e-14 ISE=1.31e-15 ISC=1e-13 XTI=3 BF=466 BR=2.42 IKF=.18 IKR=1 XTB=1.5 VAF=91.7 VAR=24.7 VJE=.632 VJC=.339 RE=1 RC=1.73 RB=26.5 RBM=10 IRB=10 CJE=13.3p CJC=5.17p FC=.9 NF=.993 NR=1.2 NE=1.32 NC=2 MJE=.326 MJC=.319 TF=.652n TR=0 ITF=1.03 VTF=1.65 XTF=100 EG=1.11)',
 'archive547':'.model QN NPN(IS=4.679e-14 NF=1.01 ISE=2.642e-15 NE=1.581 BF=458.7 VAF=52.64 NR=1.019 ISC=1.164e-14 NC=1.164 BR=11.57 IKR=.1144 VAR=364.5 RB=1 IRB=1e-6 RBM=1 RE=.2598 RC=1 EG=1.11 XTI=3 CJE=1.229e-11 VJE=.5591 MJE=.3385 TF=4.689e-10 XTF=160 VTF=2.828 ITF=.8842 PTF=0 CJC=4.42e-12 VJC=.2782 XCJC=.6193 TR=1e-32 CJS=0 VJS=.75 MJS=.333 FC=.7936)'}
def val(s):
 v=s.split()[0].replace('M','meg').replace('uF','u').replace('nF','n').replace('pF','p')
 return v[:-1] if v.endswith('R') else v
F0=np.array([float(trims[i]['target_ratio'])*24.7e3 for i in range(1,5)])
def deck(room=1.,decay=.5,dcv=0.,rcv=0.,cvlevel=1.,vcatrim=.5,model='generic2p42',bbd_ma=2,inject=0,audio=1.,rack=12.,ampma=1.4,tone=.5,ingain=.5,mix=.5,freqs=F0,feedback=True,mode='open',loss_db=0,bw_ratio=.30,bias=2.4,source='PULSE(0 .5 5m 10u 10u 100u 10)',temperature=27,clock_trim_values=None):
 # inject 0: audio source; 1..4 = each BBD pair, input AC 0. Output Z assumed 1k.
 assert all(0<=a<=1 for a in (room,decay,cvlevel,tone,ingain,mix))
 l=['BALLISTA 014A checked netlist; IC PROXIES; not hardware certification',
    f'Vpos raw_plus 0 {rack}',f'Vneg raw_minus 0 {-rack}',f'Va audio_in 0 DC 0 AC {audio if inject==0 else 0} {source}',f'Vdcv decay_jack 0 {dcv}',f'Vrcv room_size_cv 0 {rcv}','Rwetload wet_out 0 100k','Rmixload mix_out 0 100k',
    MODELS[model],'.model QP PNP(IS=1e-14 BF=500 VAF=80 CJE=12p CJC=5p)','.model Dsmall D(IS=2.5n N=1.75 RS=.6 CJO=2p)','.model Dsch D(IS=5u N=1.1 RS=.08 CJO=100p)',
    '.subckt op p m o vp vm','Eg x 0 p m 100000','Rp x y 1k','Cp y 0 5.305u',
    'Blim o 0 V=(v(vp)+v(vm))/2+((v(vp)-v(vm))/2-1.5)*tanh((v(y)-(v(vp)+v(vm))/2)/((v(vp)-v(vm))/2-1.5))','.ends op']
 for ref,p in parts.items():
  t=p['kind'];v=val(p['value'])
  if t in ['R','C','CP']:
   if not feedback and re.fullmatch(r'R6(0[1-9]|1[0-6])',ref):
    # Diagnostic only: ground drive of each summing resistor, retain source load.
    l += [f'{ref} {n(ref,2)} 0 {v}',f'{ref}load {n(ref,1)} 0 {v}'];continue
   l.append(f'{ref} {n(ref,1)} {n(ref,2)} {v}')
  elif t=='D':l.append(f'{ref} {n(ref,2)} {n(ref,1)} '+('Dsch' if p['value']=='1N5819' else 'Dsmall'))
  elif t in ('NPN_CBE','PNP_CBE'):l.append(f'{ref} {n(ref,1)} {n(ref,2)} {n(ref,3)} '+('QN' if t=='NPN_CBE' else 'QP'))
  elif t in ('TRIM','POT_CASE'):
   a={'RV1':room,'RV2':ingain,'RV3':tone,'RV4':decay,'RV5':mix,'RV6':cvlevel}.get(ref,.5)
   if t=='TRIM':
    i=int(ref[2:])//100; typ=int(ref[2:])%100
    if typ==2:a=float(trims[i]['offset_fraction']) if clock_trim_values is None else clock_trim_values[2*(i-1)]
    elif typ==3:a=float(trims[i]['gain_fraction']) if clock_trim_values is None else clock_trim_values[2*(i-1)+1]
    elif typ==4:a=vcatrim if np.isscalar(vcatrim) else vcatrim[i-1]
   if n(ref,1)!=n(ref,2):l.append(f'R{ref}a {n(ref,1)} {n(ref,2)} {{{v}*{max(a,1e-6)}}}')
   if n(ref,2)!=n(ref,3):l.append(f'R{ref}b {n(ref,2)} {n(ref,3)} {{{v}*{max(1-a,1e-6)}}}')
  elif t in ('TL072','TL074'):
   units=[(3,2,1),(5,6,7)] if t=='TL072' else [(3,2,1),(5,6,7),(10,9,8),(12,13,14)]
   vp,vm=(8,4) if t=='TL072' else (4,11)
   for i,(a,b,c) in enumerate(units):l.append(f'X{ref}_{i} {n(ref,a)} {n(ref,b)} {n(ref,c)} {n(ref,vp)} {n(ref,vm)} op')
   l.append(f'I{ref} {n(ref,vp)} {n(ref,vm)} {ampma*len(units)}m')
  elif t=='V3208D':
   i=int(ref[1:])-10;freq=float(freqs[i-1])
   if mode=='open':
    for k in (7,8):
     l += [f'Vbb{i}_{k} stub{i}_{k} 0 DC 2.5 AC {1 if i==inject else 0}',f'Rbb{i}_{k} stub{i}_{k} {n(ref,k)} 1k']
   elif mode=='delay':
    # 2048 stages, two stages/CP1 cycle: lossless delay approximation. Analog bandwidth pole
    # follows clock rate, chosen to bracket specified 10kHz at 40kHz; no sampling noise.
    # BBD bias is a fixed reference for the model. DC output is not manufacturer-specified.
    l += [f'Bbs{i} bbs{i} 0 V={10**(loss_db/20)}*(v({n(ref,3)})-{bias})',f'Rbpf{i} bbs{i} bpf{i} 1k',f'Cbpf{i} bpf{i} 0 {1/(2*np.pi*1000*bw_ratio*freq):.12g}']
    for k in (7,8):
     td=(1024+(k-7)*.5)/freq
     l += [f'EBBdrv{i}_{k} drv{i}_{k} 0 bpf{i} 0 2',f'RBBsrc{i}_{k} drv{i}_{k} tl_i{i}_{k} 1000',f'TBB{i}_{k} tl_i{i}_{k} 0 tl_o{i}_{k} 0 Z0=1000 TD={td:.12g}',f'RBBterm{i}_{k} tl_o{i}_{k} 0 1000',
           f'Bbb{i}_{k} stub{i}_{k} 0 V=2.5+v(tl_o{i}_{k})',f'Rbb{i}_{k} stub{i}_{k} {n(ref,k)} 1k']
   else:raise ValueError(mode)
   l.append(f'Ibb{i} {n(ref,5)} {n(ref,1)} {bbd_ma}m')
  elif t=='V3102D':
   i=int(ref[1:])-20;cap_ma=2*2800e-12*5*float(freqs[i-1])*1e3
   l += [f'Icl{i} {n(ref,1)} {n(ref,3)} {(.5+cap_ma)}m',f'Egg{i} {n(ref,8)} 0 {n(ref,1)} 0 {14/15}',
    f'Erc{i} {n(ref,7)} 0 {n(ref,1)} 0 .5',f'Ercb{i} {n(ref,6)} 0 {n(ref,1)} 0 .5',f'Erc3{i} {n(ref,5)} 0 {n(ref,1)} 0 .5',
    f'Vcp1_{i} {n(ref,2)} 0 0',f'Vcp2_{i} {n(ref,4)} 0 0']
  elif t=='L7805ABV':
   # Actual re-pinned 014A regulator. Ideal 5V constrained below nominal if Vin insufficient,
   # conservatively approximate 2.5V headroom; 4.4mA assumed Iq not manufacturer worst case.
   l += [f'Breg {n(ref,3)} {n(ref,2)} V=max(0,min(5,v({n(ref,1)})-2.5))',f'Freg {n(ref,1)} {n(ref,2)} Breg -1',f'Ireg {n(ref,1)} {n(ref,2)} 4.4m']
  elif t not in ('TP','IDC10','HEADER16','SOCKET16','JACK_TS_SW'):raise ValueError((ref,t))
 if not feedback:l += ['.nodeset v(vplus)=11.2 v(vminus)=-11.4 v(v5)=5']
 l += [f'.temp {temperature}', '.options reltol=1e-5 abstol=1e-12 method=gear','.end']
 return '\n'.join(l)+'\n'
def run(name,settings,commands):
 path=C/(name+'.cir');path.write_text(deck(**settings))
 cmd=[sys.executable,str(M/'run_ngspice.py'),f'source {path}',*commands]
 q=subprocess.run(cmd,capture_output=True,text=True,timeout=160)
 (D/(name+'.log')).write_text(q.stdout+q.stderr)
 if q.returncode or 'Error:' in q.stdout or 'fatal' in q.stdout.lower() or 'run simulation(s) aborted' in q.stdout.lower():raise RuntimeError(name+q.stdout[-1400:])
def data(name):return np.loadtxt(D/name,skiprows=1,ndmin=2)
def wr(name,vs):return f'wrdata {D/name} '+' '.join(vs)
def v(s):return f'v({s})'
VEC=['vplus','vminus','v5','decay_ctrl','room_size_w','dry_buf','wet_out','mix_out']+[f'{s}{i}' for s in ['bbd_in','bbd_tp','rest_out','vca_raw','vca_ac','clk_e','vgg'] for i in range(1,5) if not(s=='rest_out' and i==4)]+['wet_core']
# Use distinct names; fourth restored output is wet_core.
