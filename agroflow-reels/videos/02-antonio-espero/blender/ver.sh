V=/tmp/claude-0/s/627493298330/scratchpad/bl/v/bin/python; $V prueba.py 2>&1 | grep -v "^Fra\|Saved\|^$\|Deprec\|use_nodes" | tail -30
$V -c "
from PIL import Image
a=[Image.open('out/'+f).convert('RGB') for f in ['t_full.png','t_face0.png','t_face1.png','t_smile0.png','t_smile1.png']]
o=Image.new('RGB',(1260,980));o.paste(a[0],(0,0));o.paste(a[1],(420,0));o.paste(a[2],(840,0));o.paste(a[3],(420,490));o.paste(a[4],(840,490));o.save('out/s.jpg')"
