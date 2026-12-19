"""Install verified model chunks into a new local revision, never over an active one."""
from pathlib import Path
import hashlib,json,os,sys,tempfile,shutil
base=Path('.assets')
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def verify(root):
 manifest=json.loads((root/'manifest.json').read_text())
 for name,v in manifest.items():
  p=root/name
  if not p.is_file() or digest(p)!=v['sha256']:raise ValueError('Eksik veya bozuk: '+name)
 for name in ('global/fd.onnx','global/samples.npy','global/reference.npy','global/fp.npy','seg/fd.onnx','frames.npy','fp_masks.npy','meta.json','correction.json','weights.npz'):
  if name not in manifest:raise ValueError(name)
 for prefix in ('global/fd/','seg/fd/'):
  if not any(k.startswith(prefix) for k in manifest):raise ValueError(prefix)
 print('SHA256 OK',len(manifest))
def restore(src,validate=False):
 base.mkdir(exist_ok=True)
 m=(src/'manifest.json').read_bytes()
 data=json.loads(m)
 if sum(v['size'] for v in data.values())+64000000>shutil.disk_usage(base).free:raise ValueError('Yetersiz alan')
 target=Path(tempfile.mkdtemp(dir=base))
 try:
  for name,v in data.items():
   p=target/name
   if Path(name).is_absolute() or '..' in Path(name).parts or name in ('manifest.json','link.json'):raise ValueError(name)
   p.parent.mkdir(parents=True,exist_ok=True)
   with p.open('xb') as f:
    for part in v['parts']:
     if len(part)!=64 or any(c not in '0123456789abcdef' for c in part):raise ValueError(part)
     with (src/part).open('rb') as b:shutil.copyfileobj(b,f)
  (target/'manifest.json').write_bytes(m)
  verify(target)
  if validate:
   import subprocess
   subprocess.run(["bash","run.sh","--check",str(target.resolve())],check=True)
  link=base/(target.name+'.link')
  link.symlink_to(target.name)
  os.replace(link,base/'current')
 except BaseException:
  shutil.rmtree(target);raise
if __name__=='__main__':
 if sys.argv[1]=='import':restore(Path(sys.argv[2]),True)
 else:verify(base/'current')
