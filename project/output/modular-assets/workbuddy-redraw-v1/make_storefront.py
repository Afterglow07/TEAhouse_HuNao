# -*- coding: utf-8 -*-
"""
空店铺 正交四视图 尺寸设计图
所有几何来自同一份参数表 S，四个视图由同一 3D 结构正交投影得到，
因此门头/窗格/墙体的相对关系在任何方向都严格一致。
"""
from PIL import Image, ImageDraw, ImageFont
import os

OUT = os.path.dirname(os.path.abspath(__file__))
FP = "C:/Windows/Fonts/msyh.ttc"
FPB = "C:/Windows/Fonts/msyhbd.ttc"
def F(sz, bold=False):
    return ImageFont.truetype(FPB if bold else FP, sz)

# ---------- 配色（沿用 Codex 尺寸图风格） ----------
BG=(255,255,255); LINE=(48,48,48); DIM=(90,90,90); GREY=(150,150,150)
WALL=(246,239,224); WALL2=(238,229,210)
GREEN=(122,158,126); GREEN_L=(163,190,164)
WOOD=(92,60,42); WOOD2=(120,84,58)
STONE=(214,206,190); STONE2=(196,187,168)
GLY=(232,197,71); GLR=(180,68,58)
DASH=(140,140,140)

# ---------- 统一参数表 (mm) ----------
S = {
 "W":6000, "D":4000, "H":3200,
 "plat":150, "clear":2850, "beam":200,
 "col":200, "wall_t":150, "beam_t":150,
 "entrance_w":1400, "entrance_out":1800, "straight_h":2200,
 "arch_h":2600, "arch_R":812.5, "stone_t":200,
 "win_groups":3, "win_group_w":1120, "win_h":1800,
 "win_frame":60, "win_mullion":60, "glass_w":470, "glass_h":1680,
 "win_sill":900, "gap":120, "edge":200,
 "sign_w":1600, "sign_h":250, "sign_bottom":2800, "sign_top":3050,
}
# 窗沿深度排布：200 +1120 +120 +1120 +120 +1120 +200
WIN_Y=[]
y=S["edge"]
for i in range(S["win_groups"]):
    WIN_Y.append((y, y+S["win_group_w"])); y+=S["win_group_w"]+S["gap"]

CELL_W, CELL_H = 1180, 780
SCALE = 0.150
OX, OY = 120, 640   # 主体在 cell 内：x=0 -> OX, z=0 -> OY

def px(x): return OX + x*SCALE
def py(z): return OY - z*SCALE

def arrow(d,x,y,direction,size=9,color=DIM):
    if direction=='l': pts=[(x,y),(x+size,y-size*0.6),(x+size,y+size*0.6)]
    elif direction=='r': pts=[(x,y),(x-size,y-size*0.6),(x-size,y+size*0.6)]
    elif direction=='u': pts=[(x,y),(x-size*0.6,y+size),(x+size*0.6,y+size)]
    else: pts=[(x,y),(x-size*0.6,y-size),(x+size*0.6,y-size)]
    d.polygon(pts, fill=color)

def dim_h(d,x1,x2,y,text,fs=17):
    d.line([(x1,y),(x2,y)],fill=DIM,width=2)
    arrow(d,x1,y,'r'); arrow(d,x2,y,'l')
    d.line([(x1,y-7),(x1,y+7)],fill=DIM,width=1)
    d.line([(x2,y-7),(x2,y+7)],fill=DIM,width=1)
    bb=d.textbbox((0,0),text,font=F(fs)); tw=bb[2]-bb[0]
    mx=(x1+x2)/2
    d.rectangle([mx-tw/2-5,y-fs/2-2,mx+tw/2+5,y+fs/2+2],fill=BG)
    d.text((mx,y-fs/2-2),text,font=F(fs),fill=LINE)

def dim_v(d,y1,y2,x,text,fs=17):
    d.line([(x,y1),(x,y2)],fill=DIM,width=2)
    arrow(d,x,y1,'d'); arrow(d,x,y2,'u')
    d.line([(x-7,y1),(x+7,y1)],fill=DIM,width=1)
    d.line([(x-7,y2),(x+7,y2)],fill=DIM,width=1)
    bb=d.textbbox((0,0),text,font=F(fs,bold=True)); th=bb[3]-bb[1]
    my=(y1+y2)/2
    d.rectangle([x-fs/2-3,my-th/2-4,x+fs/2+3,my+th/2+4],fill=BG)
    d.text((x+9,my-th/2-3),text,font=F(fs,bold=True),fill=LINE)

def title(d,cell_x,cell_y,t,direction):
    d.text((cell_x+24,cell_y+16),t,font=F(26,True),fill=LINE)
    d.text((cell_x+24,cell_y+50),direction,font=F(16),fill=DIM)

def glass_grid(d,x1,y1,x2,y2,color):
    """满洲窗一组：外框 + 两片玻璃 + 菱形纹样"""
    d.rectangle([x1,y1,x2,y2],fill=WALL,outline=WOOD,width=3)
    fw=S["win_frame"]*SCALE; mw=S["win_mullion"]*SCALE
    gw=S["glass_w"]*SCALE; gh=S["glass_h"]*SCALE
    gx1=x1+fw; gy1=y1+fw
    gx2=x1+fw+gw; mx=x1+fw+gw+mw/2
    for gxs,gxe in [(gx1,gx2),(mx+mw/2,x2-fw)]:
        d.rectangle([gxs,gy1,gxe,gy1+gh],fill=(250,246,235),outline=WOOD2,width=2)
        # 淡彩玻璃底
        c=(color[0],color[1],color[2])
        d.rectangle([gxs+2,gy1+2,gxe-2,gy1+gh-2],fill=tuple(int(v*0.28+235*0.72) for v in c))
        # 菱形格
        cx=(gxs+gxe)/2; cy=gy1+gh/2
        pts=[(cx,gy1+gh*0.18),(gxe-6,cy),(cx,gy1+gh*0.82),(gxs+6,cy)]
        d.line(pts+[pts[0]],fill=color,width=4)
        pts2=[(cx,gy1+gh*0.34),(gxe-24,cy),(cx,gy1+gh*0.66),(gxs+24,cy)]
        d.line(pts2+[pts2[0]],fill=tuple(int(v*0.7) for v in color),width=2)

def draw_base(d,z0=0,z1=None):
    x0,x1=px(0),px(S["W"])
    d.rectangle([x0,py(S["plat"]),x1,py(0)],fill=STONE2,outline=LINE,width=2)

def draw_beam(d):
    x0,x1=px(0),px(S["W"])
    d.rectangle([x0,py(S["H"]),x1,py(S["H"]-S["beam"])],fill=WOOD,outline=LINE,width=2)

def draw_cols(d,front_label=True):
    for xa in [0,S["W"]-S["col"]]:
        d.rectangle([px(xa),py(S["H"]-S["beam"]),px(xa+S["col"]),py(S["plat"])],
                    fill=STONE,outline=LINE,width=2)

# ============ 正视图 ============
def view_front(cx,cy):
    im=Image.new("RGB",(CELL_W,CELL_H),BG); d=ImageDraw.Draw(im)
    title(d,0,0,"正视图 · 入口面","FRONT ELEVATION（前方开放，左端为拱形入口）")
    # 后墙投影（远处）
    d.rectangle([px(S["wall_t"]),py(S["plat"]+S["clear"]),px(S["W"]),py(S["plat"])],
                fill=WALL,outline=GREY,width=1)
    d.rectangle([px(S["wall_t"]),py(S["plat"]+S["win_sill"]),px(S["W"]),py(S["plat"])],
                fill=GREEN_L,outline=GREY,width=1)
    # 后墙木格装饰
    d.rectangle([px(3550),py(2550),px(4050),py(1300)],fill=WALL2,outline=WOOD,width=3)
    for gx in [3680,3810,3940]:
        d.line([(px(gx),py(2550)),(px(gx),py(1300))],fill=WOOD2,width=2)
    for gz in [1600,1900,2200]:
        d.line([(px(3550),py(gz)),(px(4050),py(gz))],fill=WOOD2,width=2)
    d.text((px(3620),py(2680)),"后墙投影",font=F(15),fill=DIM)
    # 左墙厚度侧边
    d.rectangle([px(0),py(S["H"]-S["beam"]),px(S["wall_t"]),py(S["plat"])],fill=STONE2,outline=LINE,width=2)
    draw_cols(d); draw_base(d); draw_beam(d)
    # 拱门石框
    ex0=px(200); ex1=px(200+S["entrance_out"])
    ez_top=py(S["plat"]+S["straight_h"])
    d.rectangle([ex0,ez_top,ex0+S["stone_t"]*SCALE,py(S["plat"])],fill=STONE,outline=LINE,width=2)
    d.rectangle([ex1-S["stone_t"]*SCALE,ez_top,ex1,py(S["plat"])],fill=STONE,outline=LINE,width=2)
    d.arc([ex0,ez_top-2*(S["arch_h"]-S["straight_h"])*SCALE,ex1,ez_top+10],
          180,360,fill=LINE,width=3)
    # 门洞内浅色后墙
    d.rectangle([ex0+S["stone_t"]*SCALE,ez_top,ex1-S["stone_t"]*SCALE,py(S["plat"])],
                fill=(250,247,240),outline=GREY,width=1)
    # 牌匾预留虚线框
    sx0=px(300); sx1=px(300+S["sign_w"])
    sy_top=py(S["sign_top"]); sy_bot=py(S["sign_bottom"])
    for xx in range(int(sx0),int(sx1),14):
        d.line([(xx,sy_top),(min(xx+8,sx1),sy_top)],fill=DASH,width=2)
        d.line([(xx,sy_bot),(min(xx+8,sx1),sy_bot)],fill=DASH,width=2)
    for yy in range(int(sy_top),int(sy_bot),14):
        d.line([(sx0,yy),(sx0,min(yy+8,sy_bot))],fill=DASH,width=2)
        d.line([(sx1,yy),(sx1,min(yy+8,sy_bot))],fill=DASH,width=2)
    d.text((sx0+8,sy_top+6),"牌匾安装预留 1600×250（后续独立制作）",font=F(15),fill=DIM)
    # 尺寸
    dim_h(d,px(0),px(S["W"]),py(0)+34,f"外长 {S['W']}")
    dim_h(d,px(400),px(400+S["entrance_w"]),py(0)+66,f"入口净宽 {S['entrance_w']}")
    dim_h(d,sx0,sx1,sy_top-46,f"预留 {S['sign_w']}")
    dim_v(d,py(S["H"]),py(0),58,f"总高 {S['H']}")
    dim_v(d,py(S["plat"]+S["straight_h"]),py(S["plat"]),ex1+26,f"{S['straight_h']}")
    dim_v(d,py(S["plat"]+S["arch_h"]),py(S["plat"]),ex1+64,f"拱顶{S['arch_h']}")
    d.text((24,CELL_H-26),"拟定设计尺寸 · 单位 mm · 按标注数值建模 · 非实物测量",font=F(14),fill=DIM)
    return im

# ============ 后视图 ============
def view_back(cx,cy):
    im=Image.new("RGB",(CELL_W,CELL_H),BG); d=ImageDraw.Draw(im)
    title(d,0,0,"后视图 · 实墙外立面","REAR ELEVATION（无门窗、无招牌）")
    d.rectangle([px(0),py(S["plat"]+S["clear"]),px(S["W"]),py(S["plat"])],
                fill=WALL,outline=LINE,width=2)
    d.rectangle([px(0),py(S["plat"]+S["win_sill"]),px(S["W"]),py(S["plat"])],
                fill=GREEN,outline=LINE,width=2)
    # 砖缝
    for gx in range(0,S["W"],400):
        d.line([(px(gx),py(S["plat"]+S["win_sill"])),(px(gx),py(S["plat"]))],fill=(105,135,108),width=1)
    for gz in range(0,S["win_sill"],300):
        d.line([(px(0),py(S["plat"]+gz)),(px(S["W"]),py(S["plat"]+gz))],fill=(105,135,108),width=1)
    draw_cols(d); draw_base(d); draw_beam(d)
    dim_h(d,px(0),px(S["W"]),py(0)+34,f"外长 {S['W']}")
    dim_h(d,px(S["col"]),px(S["W"]-S["col"]),py(0)+66,f"柱间净长 {S['W']-2*S['col']}")
    dim_v(d,py(S["H"]),py(0),58,f"总高 {S['H']}")
    dim_v(d,py(S["plat"]+S["win_sill"]),py(S["plat"]),px(S["W"])+26,f"墙裙{S['win_sill']}")
    d.text((24,CELL_H-26),"拟定设计尺寸 · 单位 mm · 按标注数值建模 · 非实物测量",font=F(14),fill=DIM)
    return im

# ============ 左视图（满洲窗墙外立面） ============
def draw_window_wall(d, far=False):
    """沿深度方向的窗墙。far=True 表示从对面看到的内面（浅色）"""
    for i,(ya,yb) in enumerate(WIN_Y):
        col = GLY if i%2==0 else GLR
        # 深度 y -> 画面 x：让前方(y=0)在右端 => x = px(W) - y*SCALE
        xa = px(S["W"]) - yb*SCALE
        xb = px(S["W"]) - ya*SCALE
        ztop=S["plat"]+S["win_sill"]+S["win_h"]
        ztop_px=py(ztop); zbot_px=py(S["plat"]+S["win_sill"])
        if far:
            d.rectangle([xa,zbot_px,xb,ztop_px],fill=(247,244,236),outline=GREY,width=1)
            d.rectangle([xa+3,zbot_px-3,xb-3,ztop_px+3],fill=tuple(int(v*0.18+240*0.82) for v in col))
            d.text((xa+4,ztop_px+6),f"窗组{i+1}",font=F(12),fill=DIM)
        else:
            glass_grid(d,xa,ztop_px,xb,zbot_px,col)

def view_left(cx,cy):
    im=Image.new("RGB",(CELL_W,CELL_H),BG); d=ImageDraw.Draw(im)
    title(d,0,0,"左视图 · 满洲窗墙","LEFT ELEVATION（三组六扇，黄—红—黄）")
    # 窗墙：沿深度 0..D 映射为 x = px(W) - y*SCALE，y=0(前)在右
    xL=px(S["W"])-S["D"]*SCALE; xR=px(S["W"])
    d.rectangle([xL,py(S["plat"]+S["clear"]),xR,py(S["plat"])],fill=WALL,outline=LINE,width=2)
    d.rectangle([xL,py(S["plat"]+S["win_sill"]),xR,py(S["plat"])],fill=GREEN,outline=LINE,width=2)
    draw_window_wall(d,far=False)
    # 前柱（右端）、后柱（左端）
    d.rectangle([xR-S["col"]*SCALE,py(S["H"]-S["beam"]),xR,py(S["plat"])],fill=STONE,outline=LINE,width=2)
    d.rectangle([xL,py(S["H"]-S["beam"]),xL+S["col"]*SCALE,py(S["plat"])],fill=STONE,outline=LINE,width=2)
    d.rectangle([xL,py(S["H"]),xR,py(S["H"]-S["beam"])],fill=WOOD,outline=LINE,width=2)
    d.rectangle([xL,py(S["plat"]),xR,py(0)],fill=STONE2,outline=LINE,width=2)
    # 前入口门头薄侧边（右端，只露侧边）
    d.rectangle([xR-S["stone_t"]*SCALE,py(S["plat"]+S["arch_h"]),xR,py(S["plat"]+S["straight_h"])],
                fill=STONE2,outline=GREY,width=1)
    d.text((xR-150,py(S["plat"]+S["arch_h"])+4),"门头侧边",font=F(12),fill=DIM)
    # 尺寸：深度链（从左到右为 后->前，标注仍按 y 顺序）
    dim_h(d,px(S["W"])-S["D"]*SCALE,px(S["W"]),py(0)+34,f"外深 {S['D']}")
    dim_v(d,py(S["plat"]+S["win_sill"]+S["win_h"]),py(S["plat"]+S["win_sill"]),xL-40,f"窗高{S['win_h']}")
    dim_v(d,py(S["plat"]+S["win_sill"]),py(S["plat"]),xL-40,f"窗台{S['win_sill']}")
    d.text((24,CELL_H-26),"拟定设计尺寸 · 单位 mm · 三组窗共六扇 · 纹样黄—红—黄",font=F(14),fill=DIM)
    return im

# ============ 右视图（开放面看入，远处窗墙内面） ============
def view_right(cx,cy):
    im=Image.new("RGB",(CELL_W,CELL_H),BG); d=ImageDraw.Draw(im)
    title(d,0,0,"右视图 · 开放面","RIGHT ELEVATION（近处仅柱梁，远处为左窗墙内面）")
    xL=px(0); xR=px(0)+S["D"]*SCALE
    # 远处左窗墙内面（浅色，六扇）
    d.rectangle([xL,py(S["plat"]+S["clear"]),xR,py(S["plat"])],fill=(250,248,242),outline=GREY,width=1)
    d.rectangle([xL,py(S["plat"]+S["win_sill"]),xR,py(S["plat"])],fill=(230,236,229),outline=GREY,width=1)
    # 远处窗：y -> x = px(0)+y*SCALE，前方(y=0)在左端；每组两扇，共六扇（与左视图一一对应）
    fw=S["win_frame"]*SCALE; mw=S["win_mullion"]*SCALE; gw=S["glass_w"]*SCALE
    for i,(ya,yb) in enumerate(WIN_Y):
        xa=px(0)+ya*SCALE; xb=px(0)+yb*SCALE
        col=GLY if i%2==0 else GLR
        ztop=S["plat"]+S["win_sill"]+S["win_h"]
        yt=py(ztop); ybpx=py(S["plat"]+S["win_sill"])
        d.rectangle([xa,yt,xb,ybpx],fill=WALL,outline=GREY,width=1)
        g1a=xa+fw; g1b=g1a+gw
        g2a=g1b+mw; g2b=g2a+gw
        for ga,gb in [(g1a,g1b),(g2a,g2b)]:
            d.rectangle([ga,yt+fw,gb,ybpx-fw],
                        fill=tuple(int(v*0.20+238*0.80) for v in col),outline=WOOD2,width=2)
    d.text((px(0)+40,py(S["plat"]+S["clear"])+10),"远处左窗墙内面（三组六扇，黄—红—黄）",font=F(13),fill=DIM)
    # 近处柱梁（深线）
    d.rectangle([xL,py(S["H"]-S["beam"]),xL+S["col"]*SCALE,py(S["plat"])],fill=STONE,outline=LINE,width=2)
    d.rectangle([xR-S["col"]*SCALE,py(S["H"]-S["beam"]),xR,py(S["plat"])],fill=STONE,outline=LINE,width=2)
    d.rectangle([xL,py(S["H"]),xR,py(S["H"]-S["beam"])],fill=WOOD,outline=LINE,width=2)
    d.rectangle([xL,py(S["plat"]),xR,py(0)],fill=STONE2,outline=LINE,width=2)
    # 入口薄侧边（左端），不显示牌匾正面
    d.rectangle([xL,py(S["plat"]+S["arch_h"]),xL+S["stone_t"]*SCALE,py(S["plat"]+S["straight_h"])],
                fill=STONE2,outline=GREY,width=1)
    dim_h(d,xL,xR,py(0)+34,f"外深 {S['D']}")
    dim_v(d,py(S["H"]),py(0),xL-40,f"总高 {S['H']}")
    d.text((24,CELL_H-26),"拟定设计尺寸 · 单位 mm · 牌匾安装位仅在正面，此向不可见",font=F(14),fill=DIM)
    return im

def build():
    W=CELL_W*2+40; H=CELL_H*2+110
    canvas=Image.new("RGB",(W,H),BG); dc=ImageDraw.Draw(canvas)
    dc.text((24,14),"空店铺 建模尺寸设计图",font=F(34,True),fill=LINE)
    dc.text((24,58),"正交四视图 · 拟定设计尺寸 / 单位 mm / 按标注数值建模 / 非实物测量",font=F(18),fill=DIM)
    views=[view_front(0,0),view_back(0,0),view_left(0,0),view_right(0,0)]
    pos=[(10,100),(CELL_W+30,100),(10,100+CELL_H+10),(CELL_W+30,100+CELL_H+10)]
    for v,p in zip(views,pos): canvas.paste(v,p)
    # 框线
    for p in pos:
        dc.rectangle([p[0],p[1],p[0]+CELL_W,p[1]+CELL_H],outline=(210,210,210),width=1)
    path=os.path.join(OUT,"店铺-正交四视图尺寸设计图.png")
    canvas.save(path)
    print("saved",path,canvas.size)

if __name__=="__main__":
    build()
