"""Fit six EXISTING trimmers using ngspice DC current proxy. No physical oscillator model.
Numerical calibration is diagnostic only; not factory trimmer presets."""
from model import *
from scipy.optimize import least_squares
import itertools
CAP=np.array([float(trims[i]['timing_pF']) for i in range(1,5)])
RAT=np.array([float(trims[i]['target_ratio']) for i in range(1,5)])
V=['clk_e'+str(i) for i in range(1,5)]
p0=np.array([float(trims[i][name]) for i in range(1,4) for name in ('offset_fraction','gain_fraction')])
ctr=0
def measured(p0,room,cv=0.,model='generic2p42',rack=12.):
 # each call overwrites a working deck rather than retaining hundreds of intermediate decks
 global ctr
 ctr+=1
 name='clock_fit_work'
 run(name,dict(clock_trim_values=list(p0),room=room,rcv=cv,model=model,rack=rack),['op','set wr_vecnames','set wr_singlescale',wr(name+'.dat',[v(s) for s in V])])
 e=data(name+'.dat')[0,1:]
 return np.maximum(e,0)/CAP
def resid(p0):
 vals=[]
 for room in (1.,.4):
  f=measured(p0,room)
  vals.extend(((f/f[-1]-RAT)/RAT)[:3])
 return vals
fit=least_squares(resid,p0,bounds=(0,1),diff_step=.0001,ftol=1e-8,xtol=1e-8,gtol=1e-8,max_nfev=25)
print(fit.x,fit.fun,'DC runs',ctr,flush=True)
scale=24700/measured(fit.x,1)[-1]
with (D/'clock_calibrated_trims.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['channel','previous_offset','previous_gain','fitted_offset_DC_proxy','fitted_gain_DC_proxy','target_ratio'])
 for i in range(3):w.writerow([i+1,p0[2*i],p0[2*i+1],fit.x[2*i],fit.x[2*i+1],RAT[i]])
 w.writerow([4,'FIXED','FIXED','FIXED','FIXED',1])
rows=[]
for room,cv,model,rack in [(r,c,'generic2p42',12.) for r,c in itertools.product([0,.2,.4,.6,.8,1],[-5,0,1,5,10])]+[(r,0,m,vv) for r,m,vv in itertools.product([0,.4,1],['weak','generic5','archive548'],[11.4,12.6])]:
 f=measured(fit.x,room,cv,model,rack)*scale
 for i in range(4):rows.append([room,cv,model,rack,i+1,f[i],1024e3/f[i] if f[i]>0 else '',f[i]/f[-1] if f[-1]>0 else '',100*(f[i]/f[-1]/RAT[i]-1) if f[-1]>0 else '',10e3<=f[i]<=100e3])
with (D/'clock_calibrated_sweep.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['room_fraction','cv_V','model','rack_V','channel','f_proxy_Hz','delay_ms','ratio_to_4','ratio_error_pct','in_10_100_kHz']);w.writerows(rows)
print('Clock fitting and sweep completed',ctr,'DC cases',flush=True)
