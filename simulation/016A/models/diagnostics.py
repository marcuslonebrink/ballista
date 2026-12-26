"""Matrix-open diagnostic retains DC loading and selects correct rail OP. Input headroom."""
from sweep import *
def no_matrix():
 key='no_matrix';s=SETTINGS[key];arrays=[]
 for inj in range(5):
  name=f'ac_{key}_{inj}';cmds=['set wr_vecnames','set wr_singlescale']
  if inj==0:cmds+=['op',wr(name+'_dc.dat',[v(x) for x in DCV]+['i(vpos)','i(vneg)'])]
  cmds+=['ac dec 100 .01 100meg',wr(name+'.dat',[v(x) for x in AVEC])]
  run(name,{**s,'inject':inj},cmds)
  a=data(name+'.dat');arrays.append(a[:,1::2]+1j*a[:,2::2])
  if inj==0:dc=data(name+'_dc.dat')[0,1:]
 assert dc[2]>4.99,dc[:5]
 np.savez_compressed(D/f'transfer_{key}.npz',frequencies=a[:,0],transfer=np.stack(arrays,axis=-1),names=AVEC,settings=json.dumps(s))
 p=D/'dc_settings.csv';rows=list(csv.reader(p.open()));rows=[r if r[0]!=key else [key,*dc] for r in rows];csvwrite(p.name,rows[0],rows[1:])
 print('open matrix corrected rails:',dc[:3],flush=True)
 name='direct_open_matrix';s=dict(mode='delay',model='generic2p42',decay=1,vcatrim=1,bias=2.4247,feedback=False)
 vec=['audio_in','dry_buf','wet_out','mix_out','vplus','vminus','v5']+[f'bbd_in{i}' for i in range(1,5)]+[f'bbd_tp{i}' for i in range(1,5)]+[f'vca_raw{i}' for i in range(1,5)]
 run(name,s,['tran 20u 450m 0 20u','set wr_vecnames','set wr_singlescale',wr(name+'.dat',[v(x) for x in vec])])
 z=data(name+'.dat');assert z[-1,0]>.44999 and np.min(z[:,7])>4.99
 np.savez_compressed(D/(name+'.npz'),time=z[:,0],signals=z[:,1:],names=vec,settings=json.dumps(s));print('corrected direct open matrix complete',z.shape,flush=True)
def headroom():
 names=['audio_in','dry_buf','in_gain_w','bbd_in1','bbd_in2','bbd_in3','bbd_in4','v5','vplus','vminus']
 rows=[]
 for amp in [.5,5.,10.]:
  for ig in [.5,1.]:
   name=f'headroom_{amp}_{ig}'.replace('.','p');s=dict(mode='open',source=f'SIN(0 {amp} 1k)',ingain=ig,tone=1,decay=0)
   run(name,s,['tran 5u 40m 0 5u','set wr_vecnames','set wr_singlescale',wr(name+'.dat',[v(x) for x in names])])
   z=data(name+'.dat');a=z[z[:,0]>.03,1:];assert z[-1,0]>.03999
   # Uniform-grid analysis to avoid adaptive transient sampling bias.
   ti=np.arange(.03,.04,1e-6);b=np.column_stack([np.interp(ti,z[:,0],z[:,j+1]) for j in range(len(names))])
   ac=b[:,3]-np.mean(b[:,3]);sp=np.abs(np.fft.rfft(ac));fund=sp[10];thd=np.sqrt(np.sum(sp[20:101:10]**2))/fund*100
   rows.append([amp*2,ig,np.ptp(a[:,1]),np.ptp(a[:,3]),float(np.mean(b[:,3])),float(np.sqrt(np.mean(ac**2))),thd,float(np.min(a[:,7]))])
   np.savez_compressed(D/(name+'.npz'),time=z[:,0],signals=z[:,1:],names=names,settings=json.dumps(s))
   print('headroom',rows[-1],flush=True)
 csvwrite('headroom.csv',['input_Vpp','input_gain_fraction','dry_Vpp','bbd1_Vpp','bbd1_DC_V','bbd1_AC_rms_V','bbd1_analog_THD_percent','min_v5'],rows)
if __name__=='__main__':no_matrix();headroom()
