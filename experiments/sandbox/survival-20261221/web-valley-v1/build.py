from pathlib import Path
s = Path('page.html').read_text()
for key,path in zip(['CSS','SIM','ART','UI'],['ui.css','sim.js','art.js','ui.js']):
    s = s.replace('/*'+key+'*/',Path(path).read_text())
Path('Yuan-Valley.html').write_text(s)
