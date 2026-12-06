# -*- coding: utf-8 -*-
"""
鸟笼 正交四视图 尺寸设计图
鸟笼为回转体：前后左右视图共用同一套轮廓参数，差异只在栖杆/瓷杯/门洞的朝向，
避免 AI 分别生成导致每个方向都是"另一只笼子"。
"""
from PIL import Image, ImageDraw, ImageFont
import math, os

OUT = os.path.dirname(os.path.abspath(__file__))
FP="C:/Windows/Fonts/msyh.ttc"; FPB="C:/Windows/Fonts/msyhbd.ttc"
def F(sz,bold=False): return ImageFont.truetype(FPB if bold else FP,sz)

BG=(255,255,255); LINE=(48,48,48); DIM=(90,90,90); GREY=(150,150,150)
BAMBOO=(205,150,72); BAMBOO2=(168,116,48); BRASS=(176,150,96)
PORC=(247,247,244); BLUE=(60,96,150)

# 参数表 (mm)
S={"H":500,"outer":280,"inner":260,"body_h":400,"plat":30,
   "straight":270,"dome":100,"hook":100,"bars":36,"bar_d":4,
   "door_w":80,"door_h":100,"perch_d":12,"perch_len":260,
   "perch_z":130,"cup_outer":40,"cup_inner":32,"cup_h":35,
   "clear_in":360}

CW,CH=1080,800
SC=1.30  # px per mm
CX,CY=380,650  # 笼体中心 x，底面 y

def X(x): return CX+x*SC
def Y(z): return CY-z*SC

def arrow(d,x,y,direction,size=9,color=DIM):
    if direction=='l': pts=[(x,y),(x+size,y-size*.6),(x+size,y+size*.6)]
    elif direction=='r': pts=[(x,y),(x-size,y-size*.6),(x-size,y+size*.6)]
    elif direction=='u': pts=[(x,y),(x-size*.6,y+size),(x+size*.6,y+size)]
    else: pts=[(x,y),(x-size*.6,y-size),(x+size*.6,y-size)]
    d.polygon(pts,fill=color)

def dim_h(d,x1,x2,y,text,fs=16):
    d.line([(x1,y),(x2,y)],fill=DIM,width=2); arrow(d,x1,y,'r'); arrow(d,x2,y,'l')
    d.line([(x1,y-6),(x1,y+6)],fill=DIM,width=1); d.line([(x2,y-6),(x2,y+6)],fill=DIM,width=1)
    bb=d.textbbox((0,0),text,font=F(fs)); tw=bb[2]-bb[0]; mx=(x1+x2)/2
    d.rectangle([mx-tw/2-4,y-fs/2-2,mx+tw/2+4,y+fs/2+2],fill=BG)
    d.text((mx-tw/2,y-fs/2-2),text,font=F(fs),fill=LINE)

def dim_v(d,y1,y2,x,text,fs=16):
    d.line([(x,y1),(x,y2)],fill=DIM,width=2); arrow(d,x,y1,'d'); arrow(d,x,y2,'u')
    d.line([(x-6,y1),(x+6,y1)],fill=DIM,width=1); d.line([(x-6,y2),(x+6,y2)],fill=DIM,width=1)
    bb=d.textbbox((0,0),text,font=F(fs,True)); th=bb[3]-bb[1]; my=(y1+y2)/2
    d.rectangle([x-fs/2-3,my-th/2-3,x+fs/2+3,my+th/2+3],fill=BG)
    d.text((x+8,my-th/2-3),text,font=F(fs,True),fill=LINE)

def title(d,t,direction):
    d.text((20,14),t,font=F(26,True),fill=LINE)
    d.text((20,48),direction,font=F(15),fill=DIM)

def draw_cage(d, view):
    """view: 'front' 正面(有门洞) / 'back' 背面 / 'side' 侧面(无门洞)"""
    Ro=S["outer"]/2*SC; Ri=S["inner"]/2*SC
    zplat=S["plat"]; zstraight=S["plat"]+S["straight"]
    zdome_top=S["body_h"]; zring=S["plat"]+S["straight"]
    # 底盘
    d.ellipse([CX-Ro,Y(zplat)-8,CX+Ro,Y(zplat)+8],fill=BAMBOO2,outline=LINE,width=2)
    d.rectangle([CX-Ro,Y(zplat),CX+Ro,Y(0)],fill=BAMBOO,outline=LINE,width=2)
    d.ellipse([CX-Ro,Y(0)-8,CX+Ro,Y(0)+8],fill=BAMBOO2,outline=LINE,width=1)
    # 笼身：直筒 + 竹条
    d.rectangle([CX-Ro,Y(zring),CX+Ro,Y(zplat)],outline=BAMBOO2,width=2)
    n=S["bars"]
    for i in range(n+1):
        x=CX-Ro+2*Ro*i/n
        d.line([(x,Y(zring)),(x,Y(zplat))],fill=BAMBOO,width=2)
    # 穹顶：从 zring 半圆到 zdome_top
    rx=Ro; ry=(zdome_top-zring)*SC
    d.arc([CX-rx,Y(zring)-ry,CX+rx,Y(zring)+ry],180,360,fill=BAMBOO2,width=3)
    for i in range(n+1):
        x=CX-Ro+2*Ro*i/n
        frac=(x-(CX-rx))/(2*rx) if rx else 0
        ztop=zring+(zdome_top-zring)*math.sqrt(max(0,1-frac*frac))
        d.line([(x,Y(zring)),(x,Y(ztop))],fill=BAMBOO,width=2)
    # 顶环与挂钩
    d.ellipse([CX-16,Y(zdome_top)-6,CX+16,Y(zdome_top)+6],fill=BRASS,outline=LINE,width=2)
    d.line([(CX,Y(zdome_top)),(CX,Y(zdome_top+70))],fill=BRASS,width=4)
    d.arc([CX-28,Y(zdome_top+70)-28,CX+28,Y(zdome_top+70)+28],270,90,fill=BRASS,width=4)
    d.arc([CX-40,Y(zdome_top+95)-24,CX+16,Y(zdome_top+95)+24],90,270,fill=BRASS,width=4)
    # 横箍
    for z in [zplat+90,zring]:
        d.ellipse([CX-Ro,Y(z)-6,CX+Ro,Y(z)+6],outline=BAMBOO2,width=3)
    # 栖杆
    d.line([(CX-S["perch_len"]/2*SC,Y(S["perch_z"])),(CX+S["perch_len"]/2*SC,Y(S["perch_z"]))],
           fill=BAMBOO2,width=6)
    d.text((CX-S["perch_len"]/2*SC-2,Y(S["perch_z"])-6),"栖杆",font=F(11),fill=DIM)
    # 瓷杯（左右各一）
    for sgn in [-1,1]:
        cxp=CX+sgn*(Ro-18)
        cyp=Y(S["perch_z"]-6)
        d.ellipse([cxp-20,cyp-30,cxp+20,cyp-14],fill=PORC,outline=BLUE,width=2)
        d.rectangle([cxp-16,cyp-18,cxp+16,cyp],fill=PORC,outline=BLUE,width=1)
        d.ellipse([cxp-16,cyp-4,cxp+16,cyp+2],fill=PORC,outline=BLUE,width=1)
    # 门洞：仅正面可见；背面表现为门框竖边；侧面无
    if view=='front':
        dw=S["door_w"]*SC; dh=S["door_h"]*SC
        dx1=CX-dw/2; dx2=CX+dw/2
        d.rectangle([dx1,Y(zplat+dh),dx2,Y(zplat)],fill=(255,253,246),outline=BAMBOO2,width=2)
        d.text((CX-24,Y(zplat+dh)-20),"门洞",font=F(12),fill=DIM)
    elif view=='back':
        d.line([(CX-8,Y(zring)),(CX-8,Y(zplat))],fill=BAMBOO2,width=2)
        d.line([(CX+8,Y(zring)),(CX+8,Y(zplat))],fill=BAMBOO2,width=2)
        d.text((CX-30,Y(zring)+6),"门框背侧",font=F(11),fill=DIM)

def table(d,ox,oy,w,h,rows,headers,widths):
    rh=h//(len(rows)+1)
    x=ox
    for j,hd in enumerate(headers):
        d.rectangle([x,oy,x+widths[j],oy+rh],fill=(230,230,230),outline=GREY,width=1)
        d.text((x+6,oy+rh//2-10),hd,font=F(14,True),fill=LINE)
        x+=widths[j]
    for i,row in enumerate(rows):
        x=ox; yy=oy+rh*(i+1)
        for j,val in enumerate(row):
            d.rectangle([x,yy,x+widths[j],yy+rh],fill=BG,outline=GREY,width=1)
            d.text((x+6,yy+rh//2-10),str(val),font=F(13),fill=LINE)
            x+=widths[j]

def build():
    W=CW*2+40; H=CH*2+120
    cv=Image.new("RGB",(W,H),BG); dc=ImageDraw.Draw(cv)
    dc.text((24,12),"鸟笼 建模尺寸设计图",font=F(34,True),fill=LINE)
    dc.text((24,58),"正交四视图 · 拟定设计尺寸 / 单位 mm / 按标注数值建模 / 非实物测量",font=F(18),fill=DIM)

    # 四个视图
    ims=[]
    cfg=[("正视图（门洞面）","FRONT",'front'),("后视图","REAR",'back'),
         ("左视图（回转体，同轮廓）","LEFT",'side'),("右视图（回转体，同轮廓）","RIGHT",'side')]
    for t,en,view in cfg:
        im=Image.new("RGB",(CW,CH),BG); d=ImageDraw.Draw(im)
        title(d,t,en)
        draw_cage(d,view)
        # 尺寸
        dim_h(d,X(-S["outer"]/2),X(S["outer"]/2),Y(0)+34,f"笼体外径 Ø{S['outer']}")
        dim_h(d,X(-S["inner"]/2),X(S["inner"]/2),Y(0)+64,f"内净径 Ø{S['inner']}")
        dim_v(d,Y(S["H"]),Y(0),90,f"总高 {S['H']}")
        d.text((20,CH-26),"竹条 36 根 / Ø4 · 拟定设计尺寸 · 非实物测量",font=F(13),fill=DIM)
        ims.append(im)
    pos=[(10,100),(CW+30,100),(10,100+CH+10),(CW+30,100+CH+10)]
    for im,p in zip(ims,pos): cv.paste(im,p)
    for p in pos: dc.rectangle([p[0],p[1],p[0]+CW,p[1]+CH],outline=(210,210,210),width=1)

    # 参数表放在底部附加区
    rows=[["总高",S["H"]],["笼体外径",f"Ø{S['outer']}"],["内净径",f"Ø{S['inner']}"],
          ["笼身高",S["body_h"]],["底盘厚",S["plat"]],["直筒高",S["straight"]],
          ["穹顶高",S["dome"]],["挂钩总高",S["hook"]],["竹竖条",f"{S['bars']}根 / Ø{S['bar_d']}"],
          ["门洞",f"{S['door_w']}×{S['door_h']}"],["栖杆",f"Ø{S['perch_d']}×{S['perch_len']}"],
          ["瓷杯",f"外Ø{S['cup_outer']}/内Ø{S['cup_inner']}/高{S['cup_h']}"]]
    th=len(rows)*30+40
    cv2=Image.new("RGB",(W,H+th+20),BG)
    cv2.paste(cv,(0,0))
    d2=ImageDraw.Draw(cv2)
    d2.text((24,H+4),"主要参数",font=F(22,True),fill=LINE)
    table(d2,24,H+40,640,len(rows)*30,rows,["项目","数值 (mm)"],[300,340])
    d2.text((700,H+40),"建模提示：鸟笼为回转体，前后左右外轮廓一致；差异仅在门洞（正面）、门框（背面）与瓷杯/栖杆朝向。",
            font=F(14),fill=DIM)
    path=os.path.join(OUT,"鸟笼-正交四视图尺寸设计图.png")
    cv2.save(path); print("saved",path,cv2.size)

if __name__=="__main__": build()
