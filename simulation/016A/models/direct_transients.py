"""Nonlinear analog ngspice + bounded continuous BBD delay; not sampled switching."""
from model import *
import time
vec=['audio_in','dry_buf','wet_out','mix_out','vplus','vminus','v5']+[f'bbd_in{i}' for i in range(1,5)]+[f'bbd_tp{i}' for i in range(1,5)]+[f'vca_raw{i}' for i in range(1,5)]
cases={
'direct_moderate':dict(mode='delay',model='generic2p42',decay=1,vcatrim=1,bias=2.4247),
'direct_stronger':dict(mode='delay',model='generic5',decay=1,vcatrim=.65,bias=2.4247),
'direct_open_matrix':dict(mode='delay',model='generic2p42',decay=1,vcatrim=1,bias=2.4247,feedback=False),
}
# Original trial used .5 V pulse and 0.35 s. Retain the same for cross-check;
# enough to see multiple feedback recurrences, not enough to prove long-tail stability.
for name,s in cases.items():
 t=time.time()
 run(name,s,['tran 20u 450m 0 20u','set wr_vecnames','set wr_singlescale',wr(name+'.dat',[v(x) for x in vec])])
 z=data(name+'.dat');assert z[-1,0]>.44999
 np.savez_compressed(D/(name+'.npz'),time=z[:,0],signals=z[:,1:],names=vec,settings=json.dumps(s))
 print(name,z.shape,time.time()-t,flush=True)
