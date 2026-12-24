# lay the page's own HTML/CSS over a rendered game frame (WeasyPrint layout, not a browser) to check sizes and overlaps
import sys,re,io,fitz; from weasyprint import HTML; from PIL import Image
frame,out,mode,win=sys.argv[1:5]; sets=dict(a.split('=',1) for a in sys.argv[5:]); W,H=(440,956) if mode!='wide' else (1280,720)
im=Image.open(frame).convert('RGB'); s=open('index.html').read(); css=open('src/font.css').read(); s=s.replace('<link rel="stylesheet" href="src/font.css">','<style>'+css+'</style>'); s=re.sub(r'<script type="module">.*?</script>','',s,flags=re.S)
for k,v in(('top','62px'),('bottom','34px'),('left','0px'),('right','0px')): s=s.replace(f'env(safe-area-inset-{k},0px)',v)
def mn(m):
    v=[]
    for t in m.group(1).split(','):
        t=t.strip(); n=float(re.match(r'[\d.]+',t)[0]); v.append(n*W/100 if t.endswith('vw') else n*H/100 if t.endswith('vh') else n)
    return f'{min(v):.1f}px'
s=re.sub(r'min\(([^()]*)\)',mn,s); s=re.sub(r'(\d+)%\s*\+\s*(\d)',lambda m:f'{int(m[1])*H/100:.0f}px + {m[2]}',s); s=re.sub(r'calc\(var\(--t\) \+ (\d+)%\)',lambda m:f'{62+int(m[1])*H/100:.0f}px',s)
s=s.replace('data-mode="load"',f'data-mode="{mode}" class="late"').replace('<div id="end" class="layer"',f'<div id="end" data-win="{win}" class="layer"').replace('opacity:0;transition:opacity .28s','visibility:hidden').replace('{opacity:1}\n[data-mode=run] #title','{visibility:visible}\n[data-mode=run] #title')
s=s.replace('html,body{height:100%;overflow:hidden;background:#0a0604','html,body{height:100%;overflow:hidden').replace('<canvas id="gl"></canvas>','')
for k,v in sets.items(): s=re.sub(rf'(id="{k}"[^>]*>)[^<]*',lambda m:m[1]+v,s)
s=s.replace('</style>\n</head>',f'@page{{size:{W}px {H}px;margin:0}}body{{height:{H}px}}</style></head>')
pdf=HTML(string=s).write_pdf(); d=fitz.open('pdf',pdf); z=im.width/W; p=d[0].get_pixmap(matrix=fitz.Matrix(z*W/d[0].rect.width,z*W/d[0].rect.width),alpha=True); ov=Image.frombytes('RGBA',(p.width,p.height),p.samples).resize(im.size); 
# pymupdf gives premultiplied alpha
import numpy as np; o=np.asarray(ov).astype(float); a=o[...,3:]/255; r=o[...,:3]+np.asarray(im).astype(float)*(1-a); Image.fromarray(np.clip(r,0,255).astype('uint8')).save(out,quality=90); print(len(d),'page(s)')
