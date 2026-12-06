from pathlib import Path
import pypdfium2 as pdfium
from PIL import Image, ImageOps, ImageDraw
from pypdf import PdfReader
p=Path(__file__).parent/'qa_teahouse'
pdf=pdfium.PdfDocument(str(p/'plan.pdf'))
reader=PdfReader(p/'plan.pdf')
print('PAGES',len(pdf))
thumbs=[]
for i,page in enumerate(pdf):
    im=page.render(scale=1.6).to_pil().convert('RGB');im.save(p/f'page-{i+1}.png')
    thumb=im.copy();thumb.thumbnail((306,396));canvas=Image.new('RGB',(326,426),'#dddddd');canvas.paste(thumb,((326-thumb.width)//2,12));ImageDraw.Draw(canvas).text((12,408),str(i+1),fill='black');thumbs.append(canvas)
    txt=reader.pages[i].extract_text()
    print(i+1,len(txt),txt[:58].replace('\n',' '), 'END',txt[-40:].replace('\n',' '))
for start in range(0,len(thumbs),6):
    sheet=Image.new('RGB',(326*3,426*2),'white')
    for j,im in enumerate(thumbs[start:start+6]):sheet.paste(im,((j%3)*326,(j//3)*426))
    sheet.save(p/f'contact-{start//6+1}.png')
