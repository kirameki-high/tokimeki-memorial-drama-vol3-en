import sys; sys.path.insert(0,'/home/user/tm/scripts')
import reinsert, sz, dpk, relocate, iso, shutil
factor=float(sys.argv[1]); nocheck=len(sys.argv)>2
words='the old tree stood quietly by the school gate while spring wind moved through its branches and we walked home'.split()
d=open('/root/tm/data/d1/x/GAME1/GAME05.SZ','rb').read()
c,s,t=sz.parse(d)
E={}
for i,x in enumerate(s):
    if not x or x[0] in range(0x82,0xe1): continue
    n=int(len(x)*factor); txt='[%d]'%i; k=0
    while len(txt)<n: txt+=' '+words[k%len(words)]; k+=1
    E[i]=txt
if nocheck: reinsert_max=reinsert.__dict__
src=open(reinsert.__file__).read()
if nocheck: exec(compile(src.replace("raise ValueError('string table","print('WARN big table'); 0 and ValueError('string table").replace("struct.pack('>HH', len(code), len(table))","struct.pack('>HH', len(code), len(table)&0xffff)"),'r','exec'),reinsert.__dict__)
out,rep=reinsert.rebuild(d,E); print({k:v for k,v in rep.items() if k!='too_long_pinned'}, len(rep['too_long_pinned']))
h,files=dpk.read(open('/root/tm/GAME1.DPK.orig','rb').read())
files=[(n,out if n=='GAME05.SZ' else x) for n,x in files]
shutil.copy('/root/tm/disc/orig_t1.bin','/root/tm/disc/t1.bin')
print(relocate.relocate('/root/tm/disc/t1.bin','NAUTS/GAME1.DPK',dpk.write(h,files)))
