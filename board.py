import os,sys,fcntl,time,faulthandler,json,traceback
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path as P
import numpy as np,onnxruntime as ort

folder=P(sys.argv[1])
os.umask(0o077)
lock=open('/tmp/da2-gemstone-lab.lock','a')
fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
faulthandler.dump_traceback_later(190,exit=True)
clock=time.perf_counter
stats={}
def save():
 t=folder/'result.tmp';t.write_text(json.dumps(stats,indent=2,allow_nan=False));t.replace(folder/'board.json')
class Runner:
 def __init__(self,core,folder):
  self.path=folder
  opt=ort.SessionOptions();opt.intra_op_num_threads=opt.inter_op_num_threads=1
  opt.graph_optimization_level=ort.GraphOptimizationLevel.ORT_DISABLE_ALL
  self.s=ort.InferenceSession(str(folder/'fd.onnx'),sess_options=opt,providers=['TIDLExecutionProvider','CPUExecutionProvider'],provider_options=[dict(artifacts_folder=str(folder/'fd'),core_number=str(core),debug_level='0'),{}])
  self.s.disable_fallback()
  if self.s.get_providers()[0]!='TIDLExecutionProvider':raise RuntimeError('provider')
  inp,=self.s.get_inputs();out,=self.s.get_outputs()
  self.x=np.empty((1,3,224,224),'f4');self.y=np.empty(tuple(i if isinstance(i,int) else 1 for i in out.shape),'f4')
  if self.y.size!=224**2:raise ValueError('shape')
  self.io=self.s.io_binding();self.io.bind_cpu_input(inp.name,self.x);self.io.bind_output(out.name,'cpu',0,np.float32,self.y.shape,self.y.ctypes.data)
 def __call__(self,rgb):
  np.multiply(rgb.transpose(2,0,1),np.float32(1/255),out=self.x[0])
  self.y.fill(np.nan);self.s.run_with_iobinding(self.io)
  if not np.isfinite(self.y).all():raise ValueError('invalid')
  return self.y.reshape(224,224).copy()
frames=np.load(folder/'frames.npy')
import cv2
cv2.setNumThreads(1)
def checked(name,core):
 d=folder/name
 net=Runner(core,d)
 samples=np.load(d/'samples.npy')
 diff=np.load(d/'fp.npy')-np.stack([net(f) for f in samples[:8]])
 shift=float(np.median(diff))
 if abs(diff-shift).mean()>=abs(diff).mean():shift=0.
 def infer(f):
  y=net(f);y+=np.float32(shift);return y
 y=np.stack([infer(f) for f in samples[8:]])
 error=float(abs(y-np.load(d/'reference.npy')).mean()*1000)
 stats[name+'_validation']=dict(offset_m=shift,fp32_mm=error,requested_core=core)
 if not error<50 or (y<=0).mean()>=.01:raise ValueError((name,error))
 save();return infer
def global_run(f):return a(cv2.resize(f,(224,224),interpolation=cv2.INTER_CUBIC))
from masks07 import tensor,decode,iou

w=json.loads((folder/'meta.json').read_text())['width']
from fast import labels,edge
from native import quick,fn
from correction import apply
try:
 a=checked('global',1)

 opt=ort.SessionOptions();opt.intra_op_num_threads=opt.inter_op_num_threads=1
 opt.graph_optimization_level=ort.GraphOptimizationLevel.ORT_DISABLE_ALL
 seg=ort.InferenceSession(str(folder/'seg/fd.onnx'),sess_options=opt,providers=['TIDLExecutionProvider','CPUExecutionProvider'],provider_options=[dict(artifacts_folder=str(folder/'seg/fd'),core_number='2',debug_level='0'),{}])
 seg.disable_fallback()
 if seg.get_providers()[0]!='TIDLExecutionProvider':raise ValueError('EP')
 from correction import apply
 with np.load(folder/"weights.npz") as data: weights=dict(data)
 cfg=json.loads((folder/'correction.json').read_text())
 if not cfg['quality_passed'] or cfg['kind']!='patch':raise ValueError('SEG11 patch required')
 def raw(f):return seg.run(None,{'rgb':tensor(f,w)})
 bases=[];fp=np.load(folder/'fp_masks.npy')
 stats['compiled']=fn is not None

 def mask(f):return labels(raw(f),w,cfg,weights)
 scores=[iou(mask(f),m) for f,m in zip(frames,fp)]
 valid=[x for x in scores if x is not None]
 if not valid or np.mean(valid)<.6:raise ValueError('YOLO doğrulaması başarısız')
 stats['iou']=float(np.mean(valid));save()
 print('TIDL OK',stats,flush=True)
 if '--check' in sys.argv:sys.exit(0)
 def depth(f):
  small=cv2.resize(f,(224,224),interpolation=cv2.INTER_CUBIC)
  return cv2.resize(a(small[:,:,::-1]),(640,480))
 faulthandler.cancel_dump_traceback_later()
 from stream import start
 start(folder,depth,mask,stats,save)
except KeyboardInterrupt:print('Durduruldu')
except Exception:
 stats['error']=traceback.format_exc();save();raise
