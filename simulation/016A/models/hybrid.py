"""Hybrid sampled BBD / 014A ngspice small-signal complex transfer simulation.
Causal convolution, explicit sample/hold and 1024 CP1-cycle delay. Not device emulation.
No extra damping in actual schematic: bandwidth pole is a stated BBD model assumption.
"""
from pathlib import Path
import numpy as np, csv,json,math
from scipy import signal,fft,interpolate
from model import P,E,D,M,F0
FS=96000
K=16384 # 170.7 ms kernel; verify discarded impulse
NGRID=2*K
NAMES=[f'bbd_in{i}' for i in range(1,5)]+['dry_buf','wet_out','mix_out']+[f'vca_raw{i}' for i in range(1,5)]+[f'bbd_tp{i}' for i in range(1,5)]+['rest_out1','rest_out2','rest_out3','wet_core']
FB=slice(0,4)
def fit(key):
 d=np.load(D/f'transfer_{key}.npz');f=d['frequencies']; names=list(d['names']);h=d['transfer'][:,[names.index(i) for i in NAMES],:]
 # Tustin transform: target continuous f = fs/pi*tan(pi*k/N), stable causal mapping
 # ordinary sampled audio frequency differs at high f; quantify truncation.
 ff=np.fft.rfftfreq(NGRID,1/FS)
 analog=FS/np.pi*np.tan(np.pi*ff/FS)
 analog=np.clip(analog,f[0],f[-1])
 spl=interpolate.CubicSpline(np.log(f),h,axis=0)
 hz=spl(np.log(analog))
 hz[0]=hz[0].real;hz[-1]=hz[-1].real
 full=np.fft.irfft(hz,n=NGRID,axis=0)
 k=full[:K].copy()
 err=np.linalg.norm(full[K:],axis=0)/np.maximum(np.linalg.norm(full,axis=0),1e-18)
 # Causal/truncation fidelity at modeled discrete freq; separate actual Tustin warping.
 test=np.fft.rfft(k,n=NGRID,axis=0)
 mask=(ff>=20)&(ff<=10000)
 rms=np.sqrt(np.sum(abs(test[mask]-hz[mask])**2,axis=0)/np.maximum(np.sum(abs(hz[mask])**2,axis=0),1e-30))
 return k,dict(max_discarded_energy_ratio=float(np.max(err[np.linalg.norm(full,axis=0)>1e-8])),max_weighted_band_relative_rms=float(np.max(rms[np.linalg.norm(full,axis=0)>1e-8])),max_feedback_band_relative_rms=float(np.max(rms[:4,1:])),tustin_warp_10k_percent=float((FS/np.pi*np.tan(np.pi*10000/FS)/10000-1)*100))
def convolve_all(k,x,q):
 N=len(x);F=fft.next_fast_len(N+len(k)-1)
 H=fft.rfft(k,n=F,axis=0);u=np.column_stack([x,q]);U=fft.rfft(u,n=F,axis=0)
 return fft.irfft(np.einsum('foi,fi->fo',H,U,optimize=True),n=F,axis=0)[:N]
def sample_delay_block(y_filtered,ns,f,loss,active):
 # x at previous integer clock samples, linear interpolation on 96kHz model grid.
 # Both BBD taps assumed balanced, output of adjacent half-phase separated by 0.5/fcp.
 # Phase is fixed for time-invariant test; relative phase shifts not measured.
 out=np.zeros((len(ns),4))
 for i,fc in enumerate(f):
  if not active[i]:continue
  # delayed sampled time in seconds; interpolate filtered input samples
  # first tap held from clock phase 0, second delayed by another half period.
  for phase in (0.,.5):
   it=(np.floor(ns*fc/FS-phase)-1024)*FS/fc
   a=np.floor(it).astype(int);b=it-a
   valid=a>=0
   av=a[valid];out[valid,i]+=.5*loss[i]*((1-b[valid])*y_filtered[av,i]+b[valid]*y_filtered[av+1,i])
 return out
def run_sim(k,x,f,loss_db=0,bw_ratio=.30,two=False,loop_scale=None,stop=True):
 f=np.asarray(f,float);assert len(f)==4 and min(f)>0 and max(f)<FS
 N=len(x);gain=np.broadcast_to(10**(np.array(loss_db)/20),(4,));active=np.array([1,0,0,1] if two else [1,1,1,1],bool)
 kk=k.copy()
 if two:
  # Reduced *architecture comparison*, not Klein circuit: active {1,4}, H2 submatrix,
  # rescale only surviving feedback coefficients to old 100k vs 143k; keep four-load VCA responses.
  kk[:,:4,1:]*=143/100
 if loop_scale is not None:kk[:,:4,1:]*=loop_scale
 # All other analog response (including dry/wet blend, inverting stages) exact SPICE.
 base=convolve_all(kk[:,:4,:],x,np.zeros((N,4)))
 B=max(128,min(1024,int(FS*1024/max(f)/2)));Lf=len(k)
 F=fft.next_fast_len(B+Lf-1)
 hf=fft.rfft(kk[:,:4,1:],n=F,axis=0)
 future=np.zeros((N+B+Lf,4));future[:N]=base
 q=np.zeros((N,4));yfil=np.zeros((N+1,4))
 # Combined BBD input LP + hold. At 40kHz one-pole 12kHz + ZOH ~3dB attenuation around 10k.
 # Pole ratio is explicitly an uncertain model; exact silicon magnitude/group delay not supplied.
 sos=[signal.butter(1,min(bw_ratio*fc,FS*.45),fs=FS,output='sos') for fc in f]
 state=[np.zeros((1,2)) for i in range(4)]
 stop_sample=N;why=''
 for st in range(0,N,B):
  en=min(st+B,N)
  qpart=sample_delay_block(yfil,np.arange(st,en),f,gain,active);q[st:en]=qpart
  Q=fft.rfft(qpart,n=F,axis=0)
  yy=fft.irfft(np.einsum('foi,fi->fo',hf,Q,optimize=True),n=F,axis=0)[:en-st+Lf-1]
  future[st:st+len(yy)]+=yy
  for i in range(4):
   yfil[st:en,i],state[i]=signal.sosfilt(sos[i],future[st:en,i],zi=state[i])
  # Linear proxy invalid if extreme internal voltages; do not make a loud meaningless audio file.
  # 0.36 Vrms at 2.5% THD is a typical 1kHz swing, not hard clipping. 2 Vpeak used only numerical stop.
  if stop and np.max(np.abs(future[st:en]))>2:
   stop_sample=en;why='linear BBD input >2 Vpeak; model outside plausible range; no audio';break
 if stop_sample<N:
  q=q[:stop_sample];x=x[:stop_sample]
 out=convolve_all(kk,x,q)
 # Independent verification: block convolution BBD inputs vs full convolution evaluated on aggregate q.
 err=float(np.max(abs(out[:,:4]-future[:len(x)])))
 assert err<1e-6*max(1,np.max(abs(out[:,:4]))),err
 return out,q,dict(stop_sample=stop_sample,reason=why,convolution_error=err,block=B)
def input_signal(kind,duration=3):
 N=int(FS*duration);x=np.zeros(N);tt=np.arange(N)/FS;start=.05; i=int(start*FS)
 if kind=='pulse':
  # 100 us with rounded edges, .5 V peak
  m=int(.0001*FS);x[i:i+m]=.5*np.hanning(m)
 elif kind=='burst':
  m=int(.002*FS);t=np.arange(m)/FS;x[i:i+m]=.5*np.sin(2*np.pi*1000*t)*np.hanning(m)
 elif kind=='noise':
  m=int(.025*FS);rng=np.random.default_rng(16);a=rng.normal(size=m)
  a=signal.sosfilt(signal.butter(2,[160,6000],fs=FS,btype='bandpass',output='sos'),a)
  x[i:i+m]=.5*a/max(abs(a))*np.hanning(m)
 elif kind=='music':
  # Fully synthetic original stabs, not a sample of an existing song.
  # Four repeated chordal plucks, short hand-percussion transients. End ~1.55s, subsequent tail.
  rng=np.random.default_rng(160)
  for when,notes,velocity in [(.05,[130.81,164.81,196,293.66],1),(.42,[146.83,174.61,220,329.63],.85),(.8,[110,164.81,196,261.63],.9),(1.18,[130.81,155.56,196,293.66],1)]:
   t=np.arange(int(.22*FS))/FS;xx=np.zeros_like(t)
   for freq in notes:
    xx+=sum((1/j**1.4)*np.sin(2*np.pi*j*freq*t+0.12*j) for j in (1,2,3,4))
   xx*=np.clip(t/.003,0,1)*np.exp(-t/.048)*np.clip((.22-t)/.025,0,1)
   noise=rng.normal(size=len(t));noise=signal.sosfilt(signal.butter(2,[500,6000],btype='bandpass',fs=FS,output='sos'),noise)
   xx+=1.4*noise*np.exp(-t/.007)*np.clip(t/.0008,0,1)
   j=int(when*FS);x[j:j+len(t)]+=velocity*xx
  x*=.5/max(abs(x))
 else:raise ValueError(kind)
 return x
def envelope(y,n=9600):
 return np.array([np.sqrt(np.mean(y[i:i+n]**2)) for i in range(0,len(y)-n+1,n)])
def metrics(out,x,q,info,case,kind):
 wet=out[:,NAMES.index('wet_out')];mix=out[:,NAMES.index('mix_out')];dry=out[:,NAMES.index('dry_buf')]
 # Find last meaningful input, start of post-input analysis. Use 20ms nonoverlap RMS,
 # relative to strongest post-input window (which may occur after first arrival).
 actual=len(out);end=np.flatnonzero(abs(x)>1e-8)[-1]+1
 e=envelope(wet[end:],FS//50);peak_i=int(np.argmax(e)) if len(e) else 0
 rel=20*np.log10(np.maximum(e,1e-16)/max(e[peak_i] if len(e) else 0,1e-16))
 # Require all following windows below threshold (avoid misreporting echo gap).
 def cross(db):
  a=np.flatnonzero(np.maximum.accumulate(rel[::-1])[::-1]<=db)
  a=a[a>peak_i];return float((a[0]-peak_i)*.02) if len(a) else None
 arrival=np.flatnonzero(abs(wet)>max(1e-10,np.max(abs(wet))*1e-4))
 # Per peak above the fixed first audible-input onset threshold may not represent true propagation
 # report in seconds relative to first sample of applied waveform
 onset=np.flatnonzero(abs(x)>1e-8)[0]
 return dict(case=case,stimulus=kind,seconds=actual/FS,wet_peak_V=float(np.max(abs(wet))),dry_peak_V=float(np.max(abs(dry))),mix_peak_V=float(np.max(abs(mix))),max_BBD_ac_peak_V=float(np.max(abs(out[:,:4]))),max_VCA_ac_peak_V=float(np.max(abs(out[:,7:11]))),wet_first_detected_ms=float((arrival[0]-onset)*1e3/FS) if len(arrival) else None,wet_post_end_peak_rms_V=float(e[peak_i]) if len(e) else None,tail_to_minus20dB_s=cross(-20),tail_to_minus40dB_s=cross(-40),tail_to_minus60dB_s=cross(-60),last_window_dB=float(rel[-1]) if len(e) else None,numerical_stop=info['reason'],convolution_error=info['convolution_error']),np.column_stack([end/FS+np.arange(len(e))*.02,e,rel])
