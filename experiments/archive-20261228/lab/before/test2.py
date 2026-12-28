from playwright.sync_api import sync_playwright
from pathlib import Path
s=Path("offline.html").read_text()
with sync_playwright() as p:
 import re
 u=s.split('<script>')[0]
 for name,v in [('raw',re.sub('<style>.*?</style>','',u,flags=re.S)),('noserif',u.replace('var(--song)','serif')),('noFont',u+'<style>*{font-family:Arial !important}</style>'),('noFilter',u.replace('backdrop-filter','no-filter')),('noIcon',u.replace('data:,','')),('onlyFont','<div style="font:700 33px Noto Serif CJK SC">学习</div>')]:
  try:
   b=p.chromium.launch(executable_path='/tmp/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-accelerated-2d-canvas','--disable-gpu','--disable-software-rasterizer','--disable-features=Vulkan'])
   q=b.new_page(viewport={'width':1440,'height':960},reduced_motion='reduce')
   q.on('pageerror',lambda e: print('error',e))
   q.set_content(v,timeout=2500);q.screenshot(path=name+'.png',timeout=2500);print(name,'ok')
  except Exception as e:print(name,str(e)[:110])
  finally:b.close()
