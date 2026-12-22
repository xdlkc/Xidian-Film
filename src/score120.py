"""Original 40-bar arrangement of 光阴 for the two-minute campus tour. All instruments and effects synthesized directly here."""
import numpy as np, wave, math,sys
from pathlib import Path
from scipy import signal
root=Path(__file__).resolve().parents[1]
sr=48000; bpm=80;beat=60/bpm; dur=160*beat; end=round(sr*dur)
rng=np.random.default_rng(1979)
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
# A four-bar introduction above the dormitories. The lake interlude
# leaves the top line sparse. Wood and glass in the east court are
# answered by the lower piano, then the melody returns at the arena.
harmony=[
 D9,DF,G,Asus,
 D9,G,A,Bm, Fsm,G,D,Asus, Bm,Fsm,G,DA,
 E,DF,G,Asus, G6,D9,Bm,Asus,
 Bm,G,D,A, E,G6,DA,A,Fsm,G,DA,A,G,Asus,Dend,D9]
dynamics=[
 .49,.55,.65,.74, .68,.74,.72,.83,.73,.74,.87,.7,.64,.63,.73,.71,
 .76,.81,.85,.72, .58,.62,.76,.84,
 .94,1.,.96,.88, .77,.63,.78,.92,.89,.99,1.03,.89,.78,.68,.63,.38]
assert len(harmony)==len(dynamics)==40 and len(harmony)*4*beat==dur
patterns=[
 ((0,2),(.5,3),(1,4),(1.5,3),(2,2),(2.5,3),(3,4),(3.5,3)),
 ((.45,2),(1,3),(1.5,4),(2.5,3),(3,2)),
 ((0,2),(.5,3),(1,4),(1.5,3),(2,2),(2.75,3),(3.25,4),(3.5,3)),
 ((.5,2),(1.5,4),(2.5,3),(3.5,2))]
for i,(ch,v) in enumerate(zip(harmony,dynamics)):
 b=i*4
 if i:
  for j,n in enumerate(ch):
   bow(n,b-.27,3.83 if i!=38 else 5.01,v*[.94,.67,.49,.52,.44][j],
       [-.14,.24,-.44,.56,-.15][j],attack=.63 if (16<=i<20 or 22<=i<=27 or 30<=i<=35) else .95)
 if i in (2,5,7,10,14,16,18,22,24,25,26,31,33,34,36,38):pulse(b,v*.57)
 if i in (4,7,10,16,20,24,26,30,33,34,38):swell(b,.55*v)
 if i==39:continue
 piano(ch[0],b,.79*v,3.93);piano(ch[1],b,.46*v,3.71,.024)
 if i==38:
  for j,n in enumerate((57,62,66,69,76)):
   piano(n,b+.112*j,v*(.72 if j<4 else .41),5.67)
  continue
 index=3 if i in (0,1,4,9,13,14,19,20,21,29,36,37) else 1 if i in (2,5,8,11,12,15,22,28,30,32) else 2 if i in (3,17,23,25,27,31,33,35) else 0
 for j,(t,k) in enumerate(patterns[index]):
  if i==0 and t<2 or i==9 and t<1.5 or i==37 and t>2:continue
  piano(ch[k],b+t,(.57 if j%2==0 else .395)*v,1.84,.016+u(-.021,.021),-.31 if j%2 else .3)
 if 16<=i<20 or 23<=i<28 or 31<=i<36:
  piano(ch[1],b+2,.32*v,1.76,pan=-.12)
# The upper register picks up the opening rising fourth three times,
# supported by a second voice through the central crossing.
melody=[
 [(1,69,1.4),(2.5,74,.63),(3,76,.88)],
 [(0,78,1.89),(2,76,.87),(3,74,1.17)],
 [(.5,71,.54),(1,73,1.63),(2.75,69,.71),(3.5,73,.48)],
 [(0,74,1.62),(1.75,78,.67),(2.5,81,1.35)],
 [(0,80,.81),(1,78,.97),(2,76,1.69),(3.5,73,.53)],
 [(0,71,1.75),(2,69,.71),(2.75,71,.67)],
 [(0,74,1.25),(1.5,76,.51),(2,78,1.36),(3.5,76,.52)],
 [(0,74,1.86),(2,73,1.52),(3.5,69,.45)],
 [(0,71,2.09),(2.5,66,.9),(3.5,69,.46)],
 [(0,73,1.48),(1.5,69,.51),(2,66,1.96)],
 [(.25,67,1.1),(1.5,71,.52),(2,74,1.47),(3.5,76,.47)],
 [(0,78,2.28),(2.5,74,1.27)],
 [(0,76,1.54),(1.5,71,.55),(2,67,.97),(3,71,.96)],
 [(0,69,1.28),(1.5,74,.48),(2,78,1.32),(3.5,76,.46)],
 [(0,74,.89),(1,76,.85),(2,79,1.23),(3.5,78,.49)],
 [(0,76,1.52),(1.5,74,.5),(2,73,.73),(3,69,.42),(3.5,73,.54)],
 [(0,74,1.18),(1.5,78,.53),(2,81,1.46),(3.5,78,.51)],
 [(0,83,1.63),(1.75,81,.65),(2.5,79,.45),(3,78,.94)],
 [(0,81,1.93),(2,78,1.48),(3.5,74,.48)],
 [(0,76,1.15),(1.5,73,.56),(2,69,1.86)],
 [(.5,69,.96),(1.5,73,.55),(2,78,1.54),(3.5,76,.48)],
 [(0,74,1.72),(2,71,.89),(3,74,.94)],
 [(0,78,1.73),(2,76,.84),(3,74,.97)],
 [(0,76,.87),(1,73,1.28),(2.5,69,1.09)],
 [(0,74,5.4)],[(.5,69,2.1)]]
intro=[
 [(1,62,2.17),(3,69,.65)],
 [(0,66,1.48),(1.5,69,1.35),(3,74,.92)],
 [(0,71,2.15),(2.5,67,1.22)],
 [(0,64,1.92),(2.5,69,.57),(3.5,73,.52)]]
lake=[
 [(0,71,2.72),(3,69,.94)],
 [(0,66,1.98),(2.5,64,.66),(3.5,66,.48)],
 [(0,62,1.73),(2,66,.87),(3,69,.95)],
 [(0,74,1.44),(1.5,76,.48),(2,73,1.15),(3.5,69,.56)]]
east=[
 [(0,71,1.36),(1.5,67,.6),(2,64,1.52)],
 [(0,67,1.82),(2.5,69,.53),(3,71,.95)],
 [(0,69,1.28),(1.5,66,.56),(2,62,.91),(3,66,.96)],
 [(0,64,1.76),(2,69,.7),(3,73,1.)]]
arena=[
 [(0,79,1.61),(2,78,1.54),(3.5,74,.48)],
 [(0,76,1.3),(1.5,74,.53),(2,73,1.78)]]
melody=intro+melody[:16]+lake+melody[16:20]+east+melody[20:24]+arena+melody[24:]
assert len(melody)==len(harmony)
for i,notes in enumerate(melody):
 for j,(t,n,h) in enumerate(notes):
  b=i*4+t
  gain=.755+.198*dynamics[i] if i<38 else (.8 if i==38 else .32)
  piano(n,b,gain*u(.91,1.032),h+.43,pan=.07)
  if j==0 and i in (2,5,7,10,14,16,18,22,24,25,26,31,33,34,36,38):
   piano(n-12,b,.47,h+.45,.032)
for b,n,h in [(64,55,3.27),(68,57,3.38),(72,59,3.31),(76,61,3.32),
              (80,59,4.03),(84,57,4.14),(88,54,3.53),(92,57,4.85),
              (96,62,5.26),(102,64,1.86),(104,66,3.72),(108,64,3.65),
              (120,62,3.73),(124,61,3.86),(128,57,4.12),(132,59,3.82),
              (136,62,3.93),(140,64,3.72),(144,67,3.67),(148,64,3.56)]:
 bow(n,b-.31,h,.60,-.15,.87)
bell(50,0,.66,2.65); bell(74,16,.132,1.26,.37)
chime(50,36)
bell(78,56,.088,1.45,-.37);bell(74,80,.114,1.63,.26)
bell(78,104,.117,1.41,-.18);bell(71,116,.099,1.42,.21)
bell(78,136,.095,1.85,-.16);bell(50,152,.356,2.52)
for k in range(2):
 t=time(dur)
 y=filt(rng.normal(0,1,len(t)),(95,1380),'bandpass')
 wind=np.interp(t,[0,11,23,28,32,43,55,60,70,88,100,111,120],[.92,.82,.77,1.87,1.19,.66,1.55,1.12,1.75,.6,1.42,.72,.45])
 bed[:,k]+=.014*y*wind*(1+.3*np.sin(2*pi*t*.5/3+k*.32))
for start in (2.14,10.41,18.97,19.23,31.23,38.8,43.23,43.82,52.41,59.35,59.94,64.59,76.28,85.51,88.8,95.27,103.27,111.93):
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
mix*=np.minimum(1,np.minimum(t/.09,(dur-t)/2.36))[:,None]**1.37
out=root/'tour'/'光阴-两分钟版.wav'
with wave.open(str(out),'wb') as w:
 w.setparams((2,2,sr,0,'NONE','not compressed'))
 w.writeframes(np.round(mix*32767).astype('<i2').tobytes())
print(out, dur,'s RMS',20*np.log10(np.mean(mix**2)**.5))
