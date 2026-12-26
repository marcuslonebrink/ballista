"""Generate bounded sampled-BBD simulations, metrics, plots and original audio."""
from hybrid import *
from scipy.io import wavfile
import time, itertools
A=P/'audio'; A.mkdir(exist_ok=True)
short=F0
rows=list(csv.DictReader(open(D/'clock_calibrated_sweep.csv')))
long=np.array([float(r['f_proxy_Hz']) for r in rows if float(r['room_fraction'])==.4 and float(r['cv_V'])==0 and r['model']=='generic2p42' and float(r['rack_V'])==12])
assert len(long)==4 and min(long)>1e4
# Each scenario uses measured complex analog model transfer, not manually imposed loop gain.
CASES=[
('min','min',short,0,.30,False),
('mid','mid',short,0,.30,False),
('max','max',short,0,.30,False),
('weak_max','weak_max',short,0,.30,False),
('archive_max','archive_max',short,0,.30,False),
('strong_min','strong_cal_min',short,0,.30,False),
('strong_mid','strong_cal_mid',short,0,.30,False),
('strong_short','strong_cal',short,0,.30,False),
('strong_long','long_room',long,0,.30,False),
('max_CV5','max_cv5',short,0,.30,False),
('strong_untrimmed','strong_max',short,0,.30,False),
('archive547_case','archive_547_cal',short,0,.30,False),
('strong_loss_minus4','strong_cal',short,-4,.30,False),
('strong_gain_plus4','strong_cal',short,4,.30,False),
('strong_bw_low','strong_cal',short,0,.23,False),
('strong_bw_high','strong_cal',short,0,.45,False),
('matrix_open','no_matrix',short,0,.30,False),
('two_matched','strong_cal',short,0,.30,True),
]
CACHE={};FIT=[]
def KER(key):
 if key not in CACHE:
  k,e=fit(key);CACHE[key]=k;FIT.append(dict(case=key,**e))
 return CACHE[key]
def write(name,rows):
 fields=list(dict.fromkeys(k for r in rows for k in r))
 with (D/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
MET=[];ENV=[];SIG={}
for case,key,f,loss,bw,two in CASES:
 start=time.time();x=input_signal('pulse',2.5)
 out,q,info=run_sim(KER(key),x,f,loss,bw,two)
 m,env=metrics(out,x,q,info,case,'pulse');m.update(analog_case=key,clock1_kHz=f[0]/1000,clock2_kHz=f[1]/1000,clock3_kHz=f[2]/1000,clock4_kHz=f[3]/1000,bbd_gain_dB=loss,bw_ratio=bw,comparison_2=two)
 MET.append(m)
 ENV.extend([dict(case=case,time_s=t,rms_V=a,relative_dB=b) for t,a,b in env])
 if case in ('min','max','strong_short','strong_long','strong_untrimmed','matrix_open','two_matched','strong_gain_plus4'):
  SIG[case]=(x[:len(out)],out,q)
  # save 48k downsampled transient plus all selected analog nets for inspect; raw values are volts.
  np.savez_compressed(D/f'impulse_{case}.npz',fs=FS//2,x=signal.resample_poly(x[:len(out)],1,2).astype('float32'),analog=signal.resample_poly(out,1,2,axis=0).astype('float32'),names=NAMES,bbd_sources=signal.resample_poly(q,1,2,axis=0).astype('float32'))
 print(case,round(time.time()-start,1),m['tail_to_minus20dB_s'],m['tail_to_minus40dB_s'],m['last_window_dB'],info['reason'],flush=True)
 write('hybrid_metrics.csv',MET);write('hybrid_decay_curves.csv',ENV)
# Scope-compatible test noises and a new original percussive musical phrase.
for kind in ('burst','noise','music'):
 x=input_signal(kind,4.2 if kind=='music' else 2.5)
 for case,key,f,two in [('strong_short','strong_cal',short,False),('strong_long','long_room',long,False)]+([('two_matched','strong_cal',short,True),('max','max',short,False)] if kind=='music' else []):
  out,q,info=run_sim(KER(key),x,f,two=two);m,env=metrics(out,x,q,info,case,kind);m.update(analog_case=key,clock1_kHz=f[0]/1e3,clock2_kHz=f[1]/1e3,clock3_kHz=f[2]/1e3,clock4_kHz=f[3]/1e3,bbd_gain_dB=0,bw_ratio=.30,comparison_2=two)
  MET.append(m);SIG[case+'_'+kind]=(x[:len(out)],out,q)
  print(case,kind,'-20/-40',m['tail_to_minus20dB_s'],m['tail_to_minus40dB_s'],flush=True)
  write('hybrid_metrics.csv',MET)
write('FIR_validation.csv',FIT)
# Raw volts for WAV comparison use a fixed common scale. This preserves analog relative levels.
# The separate matched wet/mix files deliberately equalize wet RMS for fairer topology audition.
# No audio for runaway cases. Downsample anti-aliased to 48kHz PCM16.
fs_out=48000
names=[]
def write_wav(name,y,scale,description):
 y=signal.resample_poly(y,1,2)*scale
 assert np.max(abs(y))<1, (name,np.max(abs(y)))
 wavfile.write(A/(name+'.wav'),fs_out,(y*32767).astype(np.int16))
 names.append(dict(file=name+'.wav',digital_scale_per_V=scale,peak_dBFS=20*np.log10(max(max(abs(y)),1e-12)),description=description))
def get(sig,name):return sig[1][:,NAMES.index(name)]
s=SIG['strong_short_music']
write_wav('01_DRY_input_music',s[0],.9,'Original synthetic test phrase; common 0.9 per simulated volt.')
for n1,case in [('02','max_music'),('03','strong_short_music'),('04','strong_long_music'),('05','two_matched_music')]:
 sig=SIG[case]
 write_wav(n1+'_'+case+'_WET',get(sig,'wet_out'),.9,'Physical modeled output, common scale; not loudness normalized.')
 write_wav(n1+'_'+case+'_MIX',get(sig,'mix_out'),.9,'Actual RV5 center simulated output with common scale; no added reverb.')
# Matched wet loudness across architecture/sizes only, retain raw audio as separate A/B.
rms=lambda v:np.sqrt(np.mean(v*v))
group=['strong_short_music','two_matched_music','strong_long_music']
wet=[get(SIG[k],'wet_out') for k in group];target=min(.075,min(rms(w)/max(abs(w))*.75 for w in wet))
for i,(k,w) in enumerate(zip(group,wet),6):
 write_wav(f'{i:02d}_{k}_WET_RMS_MATCHED',w,target/rms(w),'Listening-only RMS-matched wet; not absolute device gain.')
# Noise burst and impulse to hear decay in isolation, separately matched for audible playback.
for i,case,kind in [(9,'strong_short','noise'),(10,'strong_long','noise'),(11,'strong_short','pulse'),(12,'two_matched','pulse')]:
 sig=SIG[case if kind=='pulse' else case+'_'+kind];w=get(sig,'wet_out')
 write_wav(f'{i:02d}_{case}_{kind}_WET_PEAK_MATCHED',w,.7/max(abs(w)),'Listening-only wet peak matched; raw volts in metrics/NPZ.')
write('audio_manifest.csv',names)
print('Audio files',len(names),flush=True)
