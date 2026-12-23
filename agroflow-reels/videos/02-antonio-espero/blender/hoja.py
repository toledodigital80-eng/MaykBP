import sys; from PIL import Image
fs=sys.argv[2:]; a=[Image.open(f).convert('RGB') for f in fs]; w,h=a[0].size; c=min(len(a),6); o=Image.new('RGB',(w*c,h*((len(a)+c-1)//c)))
for i,x in enumerate(a): o.paste(x,(i%c*w,i//c*h))
o.thumbnail((2000,2000)); o.save(sys.argv[1])
