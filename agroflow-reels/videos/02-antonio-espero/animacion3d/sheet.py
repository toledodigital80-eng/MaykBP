import sys,glob,os
from PIL import Image
d,out,w,cols=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
fs=sorted(glob.glob(d+'/s*.jpg'),key=lambda f:int(os.path.basename(f)[1:-4]))
ims=[Image.open(f).resize((w,int(w*16/9))) for f in fs]
rows=(len(ims)+cols-1)//cols
o=Image.new('RGB',(w*cols,int(w*16/9)*rows))
for i,im in enumerate(ims):o.paste(im,((i%cols)*w,(i//cols)*int(w*16/9)))
o.save(out,quality=88)
