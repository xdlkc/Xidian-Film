"""Original score 光阴. All instruments and effects synthesized directly here."""
import numpy as np, wave, math,sys
from pathlib import Path
from scipy import signal
root=Path(__file__).resolve().parents[1]
sr=48000; bpm=80;beat=60/bpm; dur=44*beat; end=round(sr*dur)
rng=np.random.default_rng(266)
u=rng.uniform; pi=np.pi
mix=np.zeros((end,2),dtype=np.float64)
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
# D add9 to G major 9, B minor, a half cadence and a final open fifth.
bars=[
(0,4,[38,45,57,64,66]),
(4,5,[43,50,59,62,69]),
(9,3,[45,52,57,61,64]),
(12,4,[47,54,59,62,66]),
(16,4,[42,49,57,61,66]),
(20,3,[43,50,57,59,62]),
(23,5,[38,45,57,62,66]),
(28,3,[47,54,57,62,66]),
(31,5,[43,50,59,62,66]),
(36,3,[45,52,57,62,64]),
(39,5,[38,45,54,62,64])]
for i,(start,n,ch) in enumerate(bars):
 v=[.58,.91,.71,.94,.76,.64,.92,1,1.08,.78,.8][i]
 if i>0:
  for j,p in enumerate(ch):
   bow(p,start-.18,n-.19,v*[.96,.73,.57,.57,.41][j],[-.19,.16,-.45,.54,-.09][j],attack=.51 if i>=6 else .82)
 if i in (1,3,6,7,8,10):pulse(start,v*.68)
 if i in (1,3,6,8,10):swell(start,v*.71)
 piano(ch[0],start,.78*v,n-.2);piano(ch[1],start,.46*v,n-.23,.021)
 if i==10:
  for j,note in enumerate((57,62,66,69,76)):piano(note,start+.08*j,v*(.7 if j<4 else .33),3.72)
  continue
 for j in range(2*n):
  if i==0 and j<4 or i==5 and j in (3,5):continue
  note=[ch[2],ch[1]+12,ch[3],ch[4],ch[1]+12,ch[3],ch[2],ch[4],ch[3],ch[2]][j]
  piano(note,start+j*.5,(.57 if j%2==0 else .37)*v,1.8,.016+u(-.018,.018),-.31 if j%2 else .3)
melody=[(1,69,1.4),(2.5,74,.67),(3,76,.88),(4,78,2.02),(6,76,.9),(7,74,1.24),(8.5,71,.62),(9,73,1.61),(10.75,69,.7),(11.5,73,.6),(12,74,1.65),(13.75,78,.58),(14.5,81,1.43),(16,80,.82),(17,78,.93),(18,76,1.6),(19.5,73,.56),(20,71,1.76),(22,69,.68),(22.6,71,.38),(23,74,1.21),(24.5,76,.49),(25,78,1.47),(26.5,76,.5),(27,69,.91),(28,71,1.17),(29.5,74,.63),(30,78,1.05),(31,81,1.49),(32.5,83,.46),(33,81,1.28),(34.5,78,1.3),(36,76,.86),(37,73,1.28),(38.5,69,.47),(39,74,4.2)]
for b,n,h in melody:
 piano(n,b,.9*u(.88,1.10),h+.43,pan=.074)
 if b in (4,12,23,31,33,39):piano(n-12,b,.54,h+.45,.032)
bell(50,0,.79,2.6)
bell(74,4,.124,1.21,.37);bell(78,23,.17,1.07,-.23)
bell(74,31,.15,1.8,.23);bell(50,39,.35,2.25)
for i in range(3):
 t=time(1.43)
 y=filt(rng.normal(0,1,len(t)),(450,3300),'bandpass')*env(t,.001,.008,.05)
 add(y,i+.28,-.02,.053)
for k in range(2):
 t=time(dur)
 y=filt(rng.normal(0,1,len(t)),(90,1300),'bandpass')
 bed[:,k]+=.017*y*(1+.3*np.sin(2*pi*t*.5/3+k*.32))
for start in (1.41,6.97,7.23,17.36,18.15,29.7):
 t=time(.31);p=u(-.65,.65)
 for j in range(2):
  chirp=signal.chirp(t,u(1970,2400),.31,u(3200,3990),method='quadratic',vertex_zero=False)
  add(chirp*env(t,.025,.092,.17),start+.152*j,p,.0063,bed)
mix+=bed
for k in [0,1]:
 t=time(3.41);ir=filt(rng.normal(0,1,len(t)),4900)
 ir*=np.exp(-2.4*t)*np.minimum(1,(t/.123)**1.13)*(t>.026)
 ir=ir/np.sqrt(np.sum(ir*ir))
 for pos in [.036,.056,.084,.143,.323]:
  ir[int(sr*(pos+u(-.009,.009)))]+=.32
 wet=signal.fftconvolve(.86*mix[:,k]+.14*mix[:,1-k],ir,mode='full')[:end]
 mix[:,k]+=wet*.232
 mix[:,k]=filt(mix[:,k],37,'highpass')
mix=np.tanh(1.235*mix)
mix*=.856/max(abs(mix.min()),abs(mix.max()))
t=time(dur)
mix*=np.minimum(1,np.minimum(t/.09,(dur-t)/1.62))[:,None]**1.37
out=root/'光阴.wav'
with wave.open(str(out),'wb') as w:
 w.setparams((2,2,sr,0,'NONE','not compressed'))
 w.writeframes(np.round(mix*32767).astype('<i2').tobytes())
print(out, dur,'s RMS',20*np.log10(np.mean(mix**2)**.5))
