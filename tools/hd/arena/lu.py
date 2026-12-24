import json,subprocess,sys
from lineup import JS
A=["banana","steam","bolt","alien","dino","bear","dragon"];B=["penguin","bunny","sprout","rock","chick","snowman","imp"];C=["robot","octopus","ghost","wizcat","cloud","clock","king"]
v=[{"n":f"lu{i}","js":"(window.__L||[]).forEach(m=>tiltInner.remove(m.group));"+JS%(json.dumps(k),62,"-.12",62,265,40)} for i,k in enumerate((A,B,C))]
subprocess.run(["timeout","280","python3","shot.py",json.dumps(v),"1600x640","1"])
