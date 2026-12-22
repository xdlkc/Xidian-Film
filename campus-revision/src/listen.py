from assemble import *
# Samples before and after edits. Keep the final fade in context.
spans=[(96,4),(179,5),(245,5),(347,4),(369,4),(391,5)]
args=[]
for t,d in spans:args.extend(['-ss',t,'-t',d,'-i',master])
fc=''.join(f'[{i}:a]asetpts=PTS-STARTPTS[a{i}];' for i in range(len(spans)))+''.join(f'[a{i}]' for i in range(len(spans)))+f'concat=n={len(spans)}:v=0:a=1[listen]'
ff('-y',*args,'-filter_complex',fc,'-map','[listen]','-ar',24000,'-ac',1,'-c:a','pcm_s16le','listen.wav')
ff('-y','-i','listen.wav','-c:a','libmp3lame','-b:a','96k','listen.mp3')
