"""Generate review charts and compact CSVs from verified model outputs."""
from hybrid import *
from scipy.io import wavfile
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150})
G=P/'plots';G.mkdir(exist_ok=True)
def write(name,rows):
 with (D/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def finish(fig,name):
 fig.tight_layout();fig.savefig(G/name,bbox_inches='tight');plt.close(fig)
MTR=[]
for p in sorted(D.glob('transfer_*.npz')):
 d=np.load(p);names=list(d['names']);fq=d['frequencies'];ind=np.argmin(abs(fq-1000));h=d['transfer'][:,[names.index('bbd_in'+str(i)) for i in range(1,5)],1:];sv=np.linalg.svd(h,compute_uv=False)[:,0]
 MTR.append(dict(case=p.stem[9:],matrix_sigma_1k=sv[ind],matrix_sigma_max_20_10000=np.max(sv[(fq>=20)&(fq<=1e4)]),input_to_BBD1_1k=abs(d['transfer'][ind,names.index('bbd_in1'),0]),bbd4_to_wet_1k=abs(d['transfer'][ind,names.index('wet_out'),4]),input_to_dry_1k=abs(d['transfer'][ind,names.index('dry_buf'),0]),input_to_mix_1k=abs(d['transfer'][ind,names.index('mix_out'),0]),bbd4_to_mix_1k=abs(d['transfer'][ind,names.index('mix_out'),4])))
write('AC_summary.csv',MTR)
def rad(z):return float(np.angle(z,deg=True))
mat=[]
for key in ['min','mid','max','strong_cal','strong_max','max_cv5']:
 d=np.load(D/f'transfer_{key}.npz');names=list(d['names']);h=d['transfer'][np.argmin(abs(d['frequencies']-1000)),[names.index('bbd_in'+str(i)) for i in range(1,5)],1:]
 for i in range(4):
  for j in range(4):mat.append(dict(case=key,destination=i+1,source=j+1,component=f'R{601+i*4+j}',R_ohm=143000,source_node=__import__('model').n(f'R{601+i*4+j}',1),gain_real=h[i,j].real,gain_imag=h[i,j].imag,magnitude=abs(h[i,j]),phase_deg=rad(h[i,j])))
write('feedback_1k.csv',mat)
curves=list(csv.DictReader(open(D/'hybrid_decay_curves.csv')))
fig,ax=plt.subplots(1,2,figsize=(11,4.2),sharey=True)
colors=['#557a95','#1b8c76','#c66b2b','#8755a2']
for axis,items in zip(ax,[[('matrix_open','Öppen matris'),('max','Måttlig VCA, max DECAY'),('strong_short','Stark VCA, trimmad'),('strong_long','Stark VCA, lång ROOM')],[('strong_short','4 BBD, trimmad'),('two_matched','2 BBD, matchad'),('max_CV5','Måttlig VCA +5 V CV'),('strong_untrimmed','Stark VCA, otrimmad')]]):
 for (k,l),c in zip(items,colors):
  a=np.array([[float(r['time_s']),float(r['relative_dB'])] for r in curves if r['case']==k]);axis.plot(a[:,0]-.05, np.maximum(a[:,1],-100),label=l,color=c,lw=1.2)
 axis.axhline(-40,c='.55',ls='--',lw=.8);axis.set(xlabel='Tid efter puls (s)',ylim=(-100,4),xlim=(0,2.4));axis.grid(alpha=.2);axis.legend(fontsize=8,loc='lower left')
ax[0].set_ylabel('20 ms RMS relativt starkaste fönster (dB)');fig.suptitle('Beräknad WET-avklingning — samplad BBD-modell (ej uppmätt hårdvara)')
finish(fig,'01_decay.png')
def load(k):
 d=np.load(D/f'impulse_{k}.npz');fs=int(d['fs']);y=d['analog'][:,list(d['names']).index('wet_out')];return fs,y,d
fig,axs=plt.subplots(3,1,figsize=(11,7),sharex=True)
for ax,k,l in zip(axs,['matrix_open','strong_short','two_matched'],['Öppen matris','4 BBD, kort ROOM','2 aktiva BBD, matchad jämförelse']):
 fs,y,d=load(k);t=np.arange(len(y))/fs-.05;ax.plot(t,y,color='#315a74',lw=.7);ax.set_ylabel('WET (V)');ax.set_title(l,loc='left',fontsize=11);ax.grid(alpha=.2)
axs[-1].set(xlim=(0,.35),xlabel='Tid efter puls (s)');fig.suptitle('Impulssvar med samma insignalsnivå')
finish(fig,'02_impuls.png')
fig,ax=plt.subplots(2,1,figsize=(10,6))
for k,l,c in [('strong_short','4 BBD kort','#1b8c76'),('strong_long','4 BBD lång','#c66b2b'),('two_matched','2 BBD matchad','#8755a2')]:
 fs,y,d=load(k);f=np.fft.rfftfreq(len(y),1/fs);X=np.fft.rfft(d['x']);Y=np.fft.rfft(y);a=20*np.log10(np.maximum(abs(Y)/np.maximum(abs(X),1e-10),1e-10));sel=(f>=30)&(f<=12000);ax[0].semilogx(f[sel],a[sel],label=l,color=c,lw=.6,alpha=.8)
 for nrow in [0]:
  b=y[int(.05*fs):int(.5*fs)];p=np.sqrt(np.mean(b[:len(b)//48*48].reshape(-1,48)**2,axis=1));ax[1].plot(np.arange(len(p))*.001,20*np.log10(np.maximum(p/max(p),1e-6)),label=l,color=c,lw=.9)
ax[0].set(ylabel='WET / ingång (dB)',ylim=(-55,15),xlabel='Frekvens (Hz)',title='Impulsspektrum (modell, ej uppmätt, kamfilter syns)');ax[1].set(ylabel='1 ms RMS (dB relativt max)',xlabel='Tid efter puls (s)',ylim=(-85,2),title='Tidiga ekon och överlapp');ax[0].legend(fontsize=8);ax[1].legend(fontsize=8)
for a in ax:a.grid(alpha=.2)
finish(fig,'03_spectrum_early.png')
# Fixed bins are a transparent "density" proxy, not a count of physical echoes.
rows=[]
for k in ['strong_short','two_matched','strong_long','matrix_open']:
 fs,y,d=load(k);p0=y[int(.05*fs):];p=np.sqrt(np.mean(p0[:len(p0)//48*48].reshape(-1,48)**2,axis=1));m=max(p)
 for lo,hi in [(0,100),(100,300),(100,500)]:
  for threshold in [-30,-40,-50]:
   rows.append(dict(case=k,start_ms=lo,end_ms=hi,threshold_relative_dB=threshold,active_1ms_bins=int(np.sum(p[lo:hi]>m*10**(threshold/20))),total_bins=hi-lo))
write('early_density_proxy.csv',rows)
fig,ax=plt.subplots(figsize=(8,4.6))
rs=list(csv.DictReader(open(D/'clock_calibrated_sweep.csv')))
for i in range(1,5):
 a=np.array([[float(r['room_fraction']),float(r['f_proxy_Hz'])/1000] for r in rs if float(r['cv_V'])==0 and r['model']=='generic2p42' and float(r['rack_V'])==12 and int(r['channel'])==i]);ax.plot(a[:,0]*100,a[:,1],marker='o',label=f'BBD {i}')
ax.axhspan(0,10,color='#b8462c',alpha=.13,label='Under databladets 10 kHz');ax.axhline(10,color='#b8462c',ls='--');ax.set(xlabel='ROOM-rattens elektriska läge (%)',ylabel='Beräknad CP1-klocka (kHz)',title='Klockproxy med numeriskt trimmade förhållanden, 0 V CV',ylim=(0,45));ax.legend(ncol=2,fontsize=9);ax.grid(alpha=.2)
finish(fig,'04_clock_range.png')
rows=[]
fig,ax=plt.subplots(figsize=(10,4.2))
for k,label,color in [('direct_open_matrix','Öppen matris','#557a95'),('direct_moderate','Måttlig VCA','#1b8c76'),('direct_stronger','Stark trimmad VCA','#c66b2b')]:
 d=np.load(D/(k+'.npz'));t=d['time'];s=d['signals'];n=list(d['names']);w=s[:,n.index('wet_out')];a=s[:,n.index('audio_in')];on=t[np.where(abs(a)>1e-4)[0][0]];first=t[np.flatnonzero(abs(w)>max(np.max(abs(w))*1e-4,1e-8))[0]]
 rows.append(dict(case=k,n_timesteps=len(t),wet_peak_V=max(abs(w)),dry_peak_V=max(abs(s[:,n.index('dry_buf')])),wet_onset_ms=(first-on)*1000,wet_peak_after_400ms_V=max(abs(w[t>.4])),min_5V=min(s[:,n.index('v5')])))
 ax.plot(t-on,w,label=label,color=color,alpha=.8,lw=.7)
ax.set(xlim=(0,.445),xlabel='Tid efter puls (s)',ylabel='WET (V)',title='ngspice: analog 014A + kontinuerlig BBD-fördröjningsproxy');ax.legend(fontsize=8);ax.grid(alpha=.2)
finish(fig,'05_ngspice_transient.png');write('direct_transient_metrics.csv',rows)
