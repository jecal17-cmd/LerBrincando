import sys
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R=sys.argv[1]
for n in ['baloo-2-latin-800-normal','andika-latin-700-normal']:
    f=TTFont(f'{R}/fontes/{n}.woff2'); f.flavor=None; f.save(f'{n}.ttf')
W,H=1024,500
# fundo: céu em degradê vertical + areia embaixo, como no app
bg=Image.new('RGB',(W,H))
d=ImageDraw.Draw(bg)
for y in range(H):
    t=y/H; c=tuple(int(a+(b-a)*t) for a,b in zip((127,214,245),(191,236,250)))
    d.line([(0,y),(W,y)],fill=c)
art=Image.open(f'{R}/icones/arte-icone.png').convert('RGB')
s=art.width; m=int(s*.2); owl=art.crop((m,m,s-m,s-m)).resize((440,440),Image.LANCZOS)
# máscara circular suave para fundir o céu da arte com o fundo
mask=Image.new('L',owl.size,0); ImageDraw.Draw(mask).ellipse((25,25,415,415),fill=255); mask=mask.filter(ImageFilter.GaussianBlur(22))
bg.paste(owl,(20,30),mask)
d=ImageDraw.Draw(bg)
fT=ImageFont.truetype('baloo-2-latin-800-normal.ttf',78); fS=ImageFont.truetype('andika-latin-700-normal.ttf',31)
x=470
def txt(xy,s,f,fill,stroke=None,sw=0):
    d.text((xy[0],xy[1]+5),s,font=f,fill=(36,48,79,60) if False else (70,120,190),stroke_width=sw,stroke_fill=(70,120,190))
    d.text(xy,s,font=f,fill=fill,stroke_width=sw,stroke_fill=stroke)
txt((x,100),'Ler',fT,(255,255,255),(58,109,240),6)
lw=d.textlength('Ler ',font=fT)
txt((x+lw,100),'Brincando',fT,(255,202,40),(214,120,20),6)
d.text((x+4,235),'Aprender a ler pelo som',font=fS,fill=(36,48,79))
d.text((x+4,280),'das letras, com a corujinha Lili',font=fS,fill=(36,48,79))
# selo
fP=ImageFont.truetype('andika-latin-700-normal.ttf',26); t='Para crianças de 5 a 7 anos'
tw=d.textlength(t,font=fP); d.rounded_rectangle((x,345,x+tw+40,395),radius=25,fill=(58,109,240)); d.text((x+20,353),t,font=fP,fill='white')
print('largura titulo', x+lw+d.textlength('Brincando',font=fT)+6); bg.save(f'{R}/loja/destaque-1024x500.png'); bg.resize((512,250)).save('/tmp/dest2.png'); print('ok', bg.size)
