import sys,see
from PIL import Image,ImageDraw
n=sys.argv[2:];W=Image.new('RGB',(900*min(2,len(n)),560*((len(n)+1)//2)))
for i,c in enumerate(n):
    see.hd(c+'.glb',c,'/tmp/l0.png',w=430,h=560,yaw=-.5,look=1.42,dist=5.8,samples=20); see.hd(c+'.glb',c,'/tmp/l1.png',w=470,h=560,yaw=-.22,look=2.2,dist=3.3,camz=2.3,samples=20)
    x,y=i%2*900,i//2*560; W.paste(Image.open('/tmp/l0.png').convert('RGB'),(x,y));W.paste(Image.open('/tmp/l1.png').convert('RGB'),(x+430,y));ImageDraw.Draw(W).text((x+8,y+6),c,fill='white')
W.save(sys.argv[1],quality=90)
