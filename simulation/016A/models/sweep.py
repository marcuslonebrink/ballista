"""Fresh 014A DC and complex AC injection, retains 4x4 feedback network."""
from model import *
import itertools,time
AVEC=['audio_in','dry_buf','in_gain_w']+[f'bbd_in{i}' for i in range(1,5)]+[f'bbd_tp{i}' for i in range(1,5)]+['rest_out1','rest_out2','rest_out3','wet_core']+[f'vca_raw{i}' for i in range(1,5)]+[f'vca_ac{i}' for i in range(1,5)]+['wet_out','mix_out']
DCV=VEC+['vca_sum'+str(i) for i in range(1,5)]
SETTINGS={
'min':dict(model='generic2p42',decay=0,vcatrim=1),
'mid':dict(model='generic2p42',decay=.5,vcatrim=1),
'max':dict(model='generic2p42',decay=1,vcatrim=1),
'max_cv5':dict(model='generic2p42',decay=1,dcv=5,vcatrim=1),
'weak_max':dict(model='weak',decay=1,vcatrim=1),
'strong_cal':dict(model='generic5',decay=1,vcatrim=.65),
'strong_max':dict(model='generic5',decay=1,vcatrim=1),
'archive_max':dict(model='archive548',decay=1,vcatrim=.075),
'archive_547_cal':dict(model='archive547',decay=1,vcatrim=.4),
'strong_cal_min':dict(model='generic5',decay=0,vcatrim=.65),
'strong_cal_mid':dict(model='generic5',decay=.5,vcatrim=.65),
'tone_ccw':dict(model='generic2p42',decay=.5,vcatrim=1,tone=0),
'tone_cw':dict(model='generic2p42',decay=.5,vcatrim=1,tone=1),
'gain_ccw':dict(model='generic2p42',decay=.5,vcatrim=1,ingain=0),
'gain_cw':dict(model='generic2p42',decay=.5,vcatrim=1,ingain=1),
'dry':dict(model='generic2p42',decay=.5,vcatrim=1,mix=0),
'wet':dict(model='generic2p42',decay=.5,vcatrim=1,mix=1),
'long_room':dict(model='generic5',decay=1,vcatrim=.65,room=.4),
'no_matrix':dict(model='generic2p42',decay=1,vcatrim=1,feedback=False),
}
def csvwrite(name, fields, rows):
 with (D/name).open('w',newline='') as f:w=csv.writer(f);w.writerow(fields);w.writerows(rows)
if __name__=='__main__':
 # exact current model DC for room/CV, supply and VCA conditions.
 clock=[]
 for room,cv in itertools.product([0,.2,.4,.6,.8,1],[-5,0,1,5,10]):
  s='clock_%s_%s'%(str(room).replace('.','p'),str(cv).replace('-','n'))
  run(s,dict(room=room,rcv=cv),['op','set wr_vecnames','set wr_singlescale',wr(s+'.dat',[v(x) for x in DCV]+['i(vpos)','i(vneg)'])])
  z=data(s+'.dat')[0,1:];clock.append([room,cv,*z])
 csvwrite('dc_clock_raw.csv',['room_fraction','cv_V',*DCV,'i_vpos','i_vneg'],clock)
 # Static charge-current proxy: oscillator IC absent, timing RC pins DC clamped; emitter
 # current through 6.2k is proxy, not actual V3102 oscillator. Single scale anchored at f4=24.7k.
 base=np.array([r[2+DCV.index(f'clk_e{i}')] for r in clock if r[0]==1 and r[1]==0 for i in range(1,5)])
 caps=np.array([float(trims[i]['timing_pF']) for i in range(1,5)])
 for i in range(1,5):assert parts[f'C{i}04']['value'].startswith(str(int(caps[i-1])))
 scale=24.7e3/(base[-1]/caps[-1])
 rs=[]
 for r0 in clock:
  es=np.array([r0[2+DCV.index(f'clk_e{i}')] for i in range(1,5)])
  f=np.maximum(es,0)/caps*scale
  for i in range(4):rs.append([r0[0],r0[1],i+1,es[i],f[i],1024e3/f[i] if f[i]>0 else '',f[i]/f[3] if f[3]>0 else '',10e3<=f[i]<=100e3])
 csvwrite('clock_DC_proxy.csv',['room_fraction','cv_V','channel','emitter_V','f_proxy_Hz','delay_ms','ratio_to_4','in_10_100_kHz'],rs)
 all_dc=[]
 active=list(SETTINGS)
 for key in active:
  s=SETTINGS[key];n_inj=5 if key not in ('tone_ccw','tone_cw','gain_ccw','gain_cw','dry','wet') else 5
  arrays=[]
  for inj in range(n_inj):
   name=f'ac_{key}_{inj}'
   cmds=['set wr_vecnames','set wr_singlescale']
   if inj==0:cmds+=['op',wr(name+'_dc.dat',[v(x) for x in DCV]+['i(vpos)','i(vneg)'])]
   cmds+=['ac dec 100 .01 100meg',wr(name+'.dat',[v(x) for x in AVEC])]
   run(name,{**s,'inject':inj},cmds)
   a=data(name+'.dat');z=a[:,1::2]+1j*a[:,2::2]; arrays.append(z)
   if inj==0:all_dc.append([key,*data(name+'_dc.dat')[0,1:]])
  np.savez_compressed(D/f'transfer_{key}.npz',frequencies=a[:,0],transfer=np.stack(arrays,axis=-1),names=AVEC,settings=json.dumps(s))
  print('AC/DC',key,flush=True)
 csvwrite('dc_settings.csv',['case',*DCV,'i_vpos','i_vneg'],all_dc)
 csvwrite('scenarios.csv',['case','settings'],[(k,json.dumps(v)) for k,v in SETTINGS.items()])
 # rail corner with representative moderate/high assumed load from 016 (not physical)
 cases=[('low_rail',dict(rack=11.4)),('high_rail',dict(rack=12.6)),('low_rail_heavy',dict(rack=11.4,bbd_ma=10,ampma=2.5)),('high_rail_heavy',dict(rack=12.6,bbd_ma=10,ampma=2.5))]
 rows=[]
 for name,s in cases:
  run(name,s,['op','set wr_vecnames','set wr_singlescale',wr(name+'.dat',[v(x) for x in DCV]+['i(vpos)','i(vneg)'])])
  rows.append([name,*data(name+'.dat')[0,1:]])
 csvwrite('dc_rail_corners.csv',['case',*DCV,'i_vpos','i_vneg'],rows)
