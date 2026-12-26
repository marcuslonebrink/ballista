#!/usr/bin/env python3
"""Compute targets from measured channel 4 CP1 kHz; not a simulator or approval."""
import argparse, math
R=(1.6180235734915307,1.3819000000000001,1.083843137254902,1.0)
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('f4',type=float,help='measured TP42 frequency in kHz')
p.add_argument('--measured',type=float,nargs=3,metavar=('F1','F2','F3'),help='optional measured TP12/22/32 kHz')
a=p.parse_args()
vals=[*a.measured,a.f4] if a.measured else [None,None,None,a.f4]
if not all(math.isfinite(x) and x>0 for x in [a.f4]+[x for x in vals if x is not None]):p.error('all frequencies must be positive finite kHz')
print('Channel, target kHz, estimated delay ms at target, actual kHz, relative ratio error %, actual in rated range')
for i,(r,f) in enumerate(zip(R,vals),1):
 target=a.f4*r
 err=None if f is None else 100*(f/target-1)
 print(f'{i}, {target:.6f}, {1024/target:.4f}, {f if f is not None else ""}, {f"{err:+.3f}" if err is not None else ""}, {str(10<=f<=100) if f is not None else ""}')
 if not 10<=target<=100:print('  HOLD: computed target outside V3208D specified 10–100 kHz.')
 if f is not None and not 10<=f<=100:print('  HOLD: measured frequency outside specified clock range.')
 if err is not None and abs(err)>2:print('  REVIEW: exceeds proposed anchor screen of 2%.')
