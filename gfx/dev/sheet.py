import sys,os
from PIL import Image
d=sys.argv[1]; n=sys.argv[2].split(',') if len(sys.argv)>2 else ['menu','surface','dive','deep','deeper','city']; n=[k for k in n if os.path.exists(f'{d}/{k}.png')]
c=min(6,len(n)); W=Image.new('RGB',(390*c,844*((len(n)+c-1)//c)))
for i,k in enumerate(n): W.paste(Image.open(f'{d}/{k}.png').convert('RGB').resize((390,844)),(i%c*390,i//c*844))
W.save(d+'/sheet.jpg',quality=90)
