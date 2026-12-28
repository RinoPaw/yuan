from pathlib import Path
import json,sys,base64
from playwright.sync_api import sync_playwright
import fitz
sys.path.insert(0,'src')
from model import life
w=json.load(open("src/data/preview.json"))
s=json.load(open("src/data/study.json"))
g=w['runs']['tides'][60]['genes'][0]
feed=w['maps'][0]
plan=w['tapes'][0]
print('check 12th',life(g,plan,feed,mode='frozen',record=True)[11])
text=Path('reportBase.html').read_text()
bars=''
for k,n in [('tides','变潮池 · 正常更新'),('neutral','只保留更新规则'),('frozen','冻结出生偏好'),('silent','屏蔽味道反馈'),('stable','恒定池后代'),('drift','随机繁衍后代'),('hand','固定手写更新规则'),('reversal','半生时食谱反转')]:
 v=f"{s['mean'][k]*100:.1f}%"
 bars+=f'<div class="bar"><span>{n}</span><i><em style="width:{v}"></em></i><strong>{v}</strong></div>'
trace=''
for rev,label in [(False,'食谱不变'),(True,'中途反转')]:
 rows=life(g,plan,feed,reverse=rev,record=True)
 n=sum(r["correct"] for r in rows)
 trace+=f'<h4 style="margin:8px 0 2px">{label}　·　答对 {n} 次</h4><div class="steps">'
 trace+=''.join('<i>✓</i>' if r["correct"] else '<i class="bad">×</i>' for r in rows)+'</div>'
text=text.replace("%%BARS%%",bars).replace("%%TRACE%%",trace)
for i in range(1,8):
 text=text.replace('</article></section>',f'</article><footer><span>学习之前　 /　潮池演化实验</span><span>0{i}　/　07</span></footer></section>',1)
for asset in ('coverArt.png','life.png'):
 text=text.replace('src="'+asset+'"','src="data:image/png;base64,'+base64.b64encode(Path(asset).read_bytes()).decode('ascii')+'"')
Path('report.html').write_text(text)
pdf=Path("src/学习之前-项目报告.pdf")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/tmp/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-accelerated-2d-canvas','--disable-gpu','--disable-software-rasterizer','--disable-features=Vulkan'])
 page=b.new_page()
 page.emulate_media(media='print')
 page.goto(Path('report.html').resolve().as_uri())
 page.evaluate('document.fonts.ready')
 print("Gap before footer:",page.evaluate("Array.from(document.querySelectorAll('article')).map(a=>Math.round(a.nextElementSibling.getBoundingClientRect().top-a.getBoundingClientRect().bottom))"))
 page.pdf(path=str(pdf),format="A4",prefer_css_page_size=True,print_background=True)
 b.close()
doc=fitz.open(pdf)
print("Pages",len(doc))
for i,page in enumerate(doc,1):
 body=page.get_text()
 print(i,len(body),body[-88:].replace('\n',' '))
 page.get_pixmap(matrix=fitz.Matrix(.88,.88)).save(f'pdf{i}.png')
Path('extract.txt').write_text('\n'.join(p.get_text() for p in doc))
