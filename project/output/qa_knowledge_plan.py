from pathlib import Path
from pypdf import PdfReader
import pypdfium2 as pdfium
from PIL import Image,ImageDraw
p=Path(__file__).parent/'qa_teahouse'
pdf=pdfium.PdfDocument(str(p/'plan-v1.1.pdf'));r=PdfReader(p/'plan-v1.1.pdf')
out=p/'v1_1';out.mkdir(exist_ok=True)
thumbs=[]
print('Pages',len(pdf))
for i,pg in enumerate(pdf):
    im=pg.render(scale=1.6).to_pil().convert('RGB');im.save(out/f'page-{i+1}.png')
    im.thumbnail((540,699));can=Image.new('RGB',(560,729),'#dddddd');can.paste(im,(10,10));ImageDraw.Draw(can).text((12,712),str(i+1),fill='black');thumbs.append(can)
    txt=r.pages[i].extract_text();print(i+1,len(txt))
for s in range(0,len(thumbs),4):
    sh=Image.new('RGB',(1120,1458),'white')
    for j,im in enumerate(thumbs[s:s+4]):sh.paste(im,((j%2)*560,(j//2)*729))
    sh.save(out/f'contact-{s//4+1}.png')
