"""光阴 · 入长安 | 132 bars, composed and synthesized for the continuous campus flight."""
import numpy as np, wave, math,sys
from pathlib import Path
from scipy import signal
root=Path(__file__).resolve().parents[1]
sr=48000; bpm=80;beat=60/bpm; dur=528*beat; end=round(sr*dur)
rng=np.random.default_rng(193112)
u=rng.uniform; pi=np.pi
mix=np.zeros((end,2),dtype=np.float32)
bed=np.zeros_like(mix)
def time(d):return np.arange(round(d*sr))/sr
def env(t,a,r,tail):
 return (1-np.exp(-t/a))*np.exp(-t/r)*np.clip((t[-1]-t)/tail,0,1)
def freq(n):return 440*2**((n-69)/12)
def add(y,start,pan,amt,to=mix):
 i=max(0,round(sr*start));q=min(len(y),end-i)
 if q<1:return
 theta=(1+pan)*pi/4
 to[i:i+q]+=amt*y[:q,None]*[np.cos(theta),np.sin(theta)]
def filt(x,f,kind='lowpass'):
 return signal.sosfilt(signal.butter(2,f,fs=sr,btype=kind,output='sos'),x)
def piano(n,b,vol=1,hold=2.2,delay=0,pan=None):
 # Inharmonic strings, una corda detune, felt attack, upper partial damping.
 f=freq(n);sec=hold*beat; t=time(sec+1.51)
 base=f*(1+u(-.00072,.00072));a=0.000043+.000032*abs(n-52)/12
 y=np.zeros_like(t);p=2*pi*base*t
 for j,v in enumerate([1,.56,.295,.158,.124,.082,.043,.052,.027,.008,.014,.009],start=1):
  part=j*math.sqrt(1+a*j*j);ang=p*part
  decay=(.73+.91*min(1,310/f))/(1+.235*(j-1))
  tone=np.sin(ang+.042*j)+.47*np.sin(ang*(1+.00084*min(1,f/280))+.08)
  y+=v*env(t,.0024+.0015*(j==1),decay,.28)*tone
 y+=.112*filt(rng.normal(0,1,len(t)),max(620,min(3800,5.4*f)))*env(t,.0016,.043,.2)
 y*=np.exp(-np.maximum(0,t-sec)*4.4)
 add(y,b*beat+delay+u(-.006,.006),np.clip((n-57)/58,-.46,.46) if pan is None else pan,.096*vol)
def bell(n,b,gain,ring=3.8,pan=-.1):
 f=freq(n);t=time(2.1*ring)
 y=0
 for ratio,v,life in [(.499,.27,.83),(1,.64,.94),(1.197,.136,.58),(1.498,.183,.6),(2.001,1,.56),(2.67,.15,.21),(3.003,.197,.38),(3.87,.10,.21),(5.01,.076,.24),(6.67,.05,.19)]:
  a=2*pi*t*f*ratio
  y+=v*(np.sin(a)+.36*np.sin(1.00146*a))*env(t,.0045,life*ring,.4)
 add(y,b*beat+.012,pan,.118*gain)
def bow(n,b,hold,gain,pan,attack=.77):
 # Range-dependent harmonics. Three slightly independent bows per voice.
 t=time(hold*beat+1.17);f=freq(n)
 for j in range(3):
  m=pan+u(-.12,.12)
  phase=2*pi*t*(f*2**(u(-6,6)/1200))+.21*np.sin(2*pi*u(4.44,5.75)*t+u(0,6.28))+u(0,6.28)+.22*np.sin(7*t)
  y=0
  for k in range(1, min(16,int(3400/f)+1)):
   y=y+np.sin(k*phase+u(-.28,.28))*k**(-1.35)*(1+.22*np.cos(k*4.4))
  fade=np.minimum(1,t/attack)**1.3*np.maximum(0,np.minimum(1,(t[-1]-t)/1.22))**1.4
  y*=fade*(.89+.105*np.sin(3.61*t+j))
  add(filt(y,min(2450,6*f+360)),b*beat+u(0,.058),m,.0345*gain,to=bed)
def swell(b,v):
 t=time(1.3)
 air=filt(rng.normal(0,1,len(t)),(380,5350),'bandpass')
 y=air*np.interp(t,[0,.3,.74,.8,1.29],[0,.24,1,.48,0])
 add(y,b*beat-.736,.11,.012*v,bed)
def pulse(b,v):
 t=time(1.4);f=58
 y=np.sin(2*pi*(f*t+.83*(1-np.exp(-44*t))))*env(t,.005,.236,.32)
 y+=.23*np.sin(2*pi*111*t)*env(t,.003,.111,.31)
 add(y,b*beat,0,.15*v)
# At 80 bpm one beat occupies 18 frames. Each phrase overlaps the next
# navigation marker. The bell's decay travels with the tower to camera right.
def chime(n,b):
 t=time(7.5)
 f=freq(n)
 y=0
 for k,a,d in [(.499,.48,3.41),(1,.84,2.76),(1.19,.19,1.95),(1.497,.31,2.30),
               (2.002,.77,2.12),(2.65,.10,1.6),(3.01,.12,1.81),(4.08,.1,.96),(5.03,.06,.73)]:
  ph=2*pi*k*f*(t+.0025*np.tanh((t-2.45)/.61))
  y+=a*env(t,.013,d,1.15)*(np.sin(ph)+.37*np.sin(1.0018*ph))
 pos=np.interp(t,[0,1.15,2.55,3.5,7.5],[.04,.08,.46,.75,.8])
 i=round(sr*b*beat)
 for channel,p in enumerate((1-pos,1+pos)):
  bed[i:i+len(y),channel]+=.081*y*np.sqrt(p*.5)
# Harmonic beds, low register to high. An eighth-note piano figure opens
# into slower broken chords at the library, then gathers at the turn east.
D=(38,45,57,62,66)
D9=(38,45,57,64,66)
G=(43,50,59,62,69)
G6=(43,50,57,59,64)
Bm=(35,47,54,62,66)
Fsm=(42,49,57,61,66)
Asus=(45,52,57,62,64)
A=(45,52,57,61,64)
E=(40,47,55,62,67)
DF=(42,50,57,62,66)
DA=(45,50,57,62,66)
Dend=(38,45,54,62,64)
def silk(n,b,g,pan):
 t=time(2.14);f=freq(n);p=2*pi*f*t+np.sin(t*29)*.027
 y=0
 for k in range(1,9):
  y+=np.sin(k*.92)*np.sin(k*p*(1+.00015*k*k))*env(t,.003,.71/k**.46,.4)/k**.74
 add(y,b*beat+u(-.023,.023),pan,.109*g)
def air(n,b,h,g,pan):
 t=time(h*beat+.29);f=freq(n)
 p=2*pi*f*(t-.00042*(1-np.exp(-18*t)))+.115*np.sin(t*31)*np.minimum(1,t*2)
 y=(np.sin(p)+.23*np.sin(2*p+.35)+.096*np.sin(3*p))*(.93+.07*np.sin(18*t))
 y+=filt(rng.normal(0,1,len(t)),(850,2200),'bandpass')*.12
 y*=env(t,.094,3.85,.35)
 add(y,b*beat,pan,.065*g)
# Each line is a distinct four-bar sentence. The arch, tower and court all
# have a different voicing of the same rising fourth. Lines breathe at rests.
H=[D,D9,G,G6,Bm,Fsm,Asus,A,E,DF,DA,Dend]
phrases=[
 ([1,9,2,6],[62,69,66,64,62,59,57,61],.46,'p'),
 ([0,4,3,7],[62,66,69,71,67,64,69,73],.59,'p'),
 ([4,2,1,7],[74,78,79,76,74,69,73,69],.71,'p'),
 ([1,9,3,2],[66,69,73,69,71,67,62,67],.67,'s'),
 ([8,4,3,6],[67,71,74,78,76,71,69,64],.65,'s'),
 ([2,9,8,7],[71,69,66,69,71,74,73,69],.54,'a'),
 ([4,5,2,0],[66,74,73,69,67,71,69,66],.63,'a'),
 ([8,3,10,6],[67,62,59,64,66,69,69,76],.73,'p'),
 ([1,3,4,7],[74,69,67,71,74,78,76,73],.64,'s'),
 ([0,2,7,4],[74,78,79,83,81,76,78,74],.82,'p'),
 ([5,2,9,6],[73,69,71,74,78,74,76,73],.91,'p'),
 ([0,4,2,6],[74,66,62,66,67,71,69,64],.57,'h'),
 ([1,10,3,2],[62,69,66,62,59,64,62,67],.52,'p'),
 ([8,4,9,6],[64,67,66,71,69,66,62,64],.61,'a'),
 ([4,5,2,7],[71,74,73,76,79,74,76,69],.75,'s'),
 ([3,1,8,6],[71,76,78,74,71,67,64,69],.64,'h'),
 ([4,10,2,5],[66,62,57,62,67,71,69,61],.60,'s'),
 ([8,3,0,7],[64,71,76,79,78,74,73,76],.75,'p'),
 ([0,4,9,2],[78,81,83,78,74,69,71,74],.93,'p'),
 ([8,2,10,6],[76,79,74,71,69,66,64,69],.67,'a'),
 ([1,3,9,7],[66,64,62,59,57,62,64,61],.55,'p'),
 ([4,5,8,6],[62,66,69,73,71,67,69,76],.66,'s'),
 ([2,0,4,7],[79,74,78,81,78,74,73,69],.79,'s'),
 ([9,2,8,7],[66,69,67,62,64,71,69,73],.65,'p'),
 ([0,1,3,6],[74,78,76,74,71,67,64,69],.59,'a'),
 ([4,5,2,9],[71,66,61,66,67,62,69,66],.64,'p'),
 ([8,3,1,10],[64,67,71,76,78,76,74,69],.56,'a'),
 ([2,9,4,7],[71,74,78,74,78,83,81,76],.80,'p'),
 ([4,3,0,7],[78,74,71,76,74,69,73,69],.89,'s'),
 ([8,2,10,7],[67,64,62,67,66,62,64,61],.70,'h'),
 ([5,2,9,7],[66,69,71,74,78,81,76,73],.91,'p'),
 ([4,3,0,6],[74,78,79,83,81,78,76,69],1.04,'p'),
 ([2,6,11,1],[79,74,76,73,74,69,66,62],.76,'p')]
assert len(phrases)*16*beat==dur
dscale=[50,52,54,55,57,59,61,62,64,66,67,69,71,73,74,76,78,79,81,83,85,86]
for l,(progression,lead,dyn,colour) in enumerate(phrases):
 for j,num in enumerate(progression):
  i=l*4+j;b=i*4
  ch=H[num];v=dyn*[.89,.96,1.05,.91][j]
  if i==131:continue
  if i==130:
   for k,n in enumerate((38,45,54,62,66,69,74)):
    piano(n,b+k*.106,.58 if k<5 else .74,6.14)
    if k<5:bow(n,b-.16,5.47,.41,(-1)**k*.34,1.2)
   continue
  if i and i not in (44,60,80,117):
   for k,n in enumerate(ch):
    if k in [1,3] and colour in ['a','h']:continue
    bow(n,b-.3,3.84,v*[.87,.63,.46,.47,.42][k],[-.13,.22,-.43,.46,-.13][k],.74 if dyn>.8 else 1.13)
  if (j==0 and l in [1,2,4,8,9,10,14,18,19,22,27,30,31,32]) or (j==2 and dyn>.8):
   swell(b,.38*v)
  if dyn>.76 and j in [0,2,3]:pulse(b,.52*v)
  if dyn>.9:pulse(b+2,.26*v)
  piano(ch[0],b,v*.78,3.88)
  if colour!='h':piano(ch[1],b+.049,v*.5,3.56)
  pat=([(.5,2),(1.5,4),(2.5,3),(3.5,2)],[(.5,2),(1,3),(1.5,4),(2,2),(2.75,3),(3.5,4)],[(0,2),(1,4),(2.5,3)],[(1.5,2),(3,3)])[3 if colour=='h' else 1 if dyn>.78 else (l+j)%3]
  for k,(t,m) in enumerate(pat):
   if (i==0 and t<2) or (i==129 and t>2):continue
   if colour=='s' or (colour=='a' and j%2):silk(ch[m],b+t,v*.71,(-1)**k*.33)
   else:piano(ch[m],b+t,v*(.58 if k%2==0 else .42),1.76,.017+u(-.02,.013),(-1)**k*.29)
  a,d=lead[j*2:j*2+2]
  t1,t2=[(0,2.42),(.5,2.0),(.08,1.62),(.01,2.76)][(l+j*2)%4]
  if l==0 and j==0:t1=1
  notes=[(t1,a,t2-t1-.04,.94),(t2,d,3.96-t2,.81)]
  if abs(a-d)>=3 and (j+l)%3!=0 and colour!='h':
   mid=dscale[(dscale.index(a)+dscale.index(d))//2]
   notes[0]=(t1,a,t2-t1-.47,.92)
   notes.insert(1,(t2-.5,mid,.48,.54))
  if j==3 and (l%4==2 or dyn>.8) and i<129:
   notes[-1]=(t2,d,3.43-t2,.73)
   notes.append((3.5,lead[-3],.48,.54))
  for t,n,h,amp in notes:
   g=amp*(.58+.49*v)*u(.94,1.04)
   if colour=='a':air(n,b+t,h,g*1.1,.165)
   elif colour=='h':
    if t<1:piano(n,b+t,g,3.78)
    elif j%2:bell(n,b+t,.117*g,1.69,.25)
   else:piano(n,b+t,g,h+.44,pan=.064)
   if dyn>.84 and t<1:piano(n-12,b+t,g*.48,h+.66,.029)
  if l in [4,9,10,14,18,22,27,28,30,31]:
   bow(ch[2]+(12 if j==2 else 0),b-.18,3.99,.54*v,-.19,.79)
 print('Phrase',l+1,flush=True)
bell(50,0,.56,2.87)
chime(50,176) # 02:12, as the clock fills the frame
for t,n in [(12,74),(36,78),(60,71),(96,74),(147,78),(177,74),(181.5,78),(184.5,83),(228,74),(246,78),(282,71),(312,78),(344,74),(367,78),(382,81),(390,50)]:
 bell(n,t/beat,.106 if n!=50 else .335,1.83 if n!=50 else 2.9,u(-.43,.37))
for start in [1.9,5.1,16.5,19.1,24.8,37.6,45.3,67.1,96.92,105.81,106.44,114.9,143,152.4,153.18,162,178.83,191.31,210,225,232.13,246.7,247.1,251.6,287,311.26,312.67,315.36,327.6,341,349.5,351.44,377,385,387]:
 t=time(.31)
 for j in range(2):
  y=signal.chirp(t,u(1800,2400),.31,u(3150,3850),method='quadratic',vertex_zero=False)
  add(y*env(t,.023,.093,.16),start+.14*j,u(-.74,.74),.0054,bed)
# Gentle stereo air moves with camera elevation. Process in short blocks.
alt=np.loadtxt(root/'path.csv',delimiter=',',skiprows=1)[:,3]
for k in range(2):
 for i in range(0,end,6*sr):
  q=min(6*sr,end-i);t=(i+np.arange(q))/sr
  v=.6+np.interp(t*24,np.arange(len(alt)),alt)*.012
  y=filt(rng.normal(0,1,q),(95,1380),'bandpass')
  bed[i:i+q,k]+=.012*y*v*(1+.31*np.sin(2*pi*t/6+k*.31))*np.clip(np.minimum(t-t[0],t[-1]-t)*5,0,1)
mix+=bed
del bed
for k in [0,1]:
 t=time(3.41);ir=filt(rng.normal(0,1,len(t)),4900)
 ir*=np.exp(-2.4*t)*np.minimum(1,(t/.123)**1.13)*(t>.026)
 ir=ir/np.sqrt(np.sum(ir*ir))
 for pos in [.036,.056,.084,.143,.323]:ir[int(sr*(pos+u(-.009,.009)))]+=.32
 wet=signal.oaconvolve(.86*mix[:,k]+.14*mix[:,1-k],ir.astype('f4'),mode='full')[:end]
 mix[:,k]+=wet*.228
 mix[:,k]=filt(mix[:,k],37,'highpass')
 del wet
mix=np.tanh(1.32*mix)
mix*=.84/max(abs(mix.min()),abs(mix.max()))
mix[:4800]*=np.linspace(0,1,4800)[:,None]**1.23
mix[-124800:]*=np.linspace(1,0,124800)[:,None]**1.37
out=root/'光阴-全景漫游.wav'
with wave.open(str(out),'wb') as w:
 w.setparams((2,2,sr,0,'NONE','not compressed'))
 for i in range(0,end,sr):w.writeframes(np.round(mix[i:i+sr]*32767).astype('<i2').tobytes())
print(out,dur,'s RMS',20*np.log10(np.mean(mix**2)**.5))
