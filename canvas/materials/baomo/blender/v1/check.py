from PIL import Image,ImageDraw
from pathlib import Path
out=Image.new('RGB',(1280,900))
for i,p in enumerate(sorted(Path('.').glob('???.png'))):
 im=Image.open(p);ImageDraw.Draw(im).text((4,4),p.stem,fill='yellow')
 out.paste(im,(320*(i%4),180*(i//4)))
out.save('review.jpg',quality=91)
