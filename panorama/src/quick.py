from pathlib import Path
import os,sys,runpy
d=Path(__file__).resolve().parents[1]
os.environ['PASS']='../panorama/build/quick/f'
os.environ['WIDTH']=sys.argv[1]
os.environ['SPP']=sys.argv[2]
frames=[str(1+round(float(x)*24)) for x in sys.argv[3:]]
sys.argv=['render.py','panorama/长安光影-全景漫游.blend']+frames
runpy.run_path(str(d.parent/'src/render.py'),run_name='__main__')
