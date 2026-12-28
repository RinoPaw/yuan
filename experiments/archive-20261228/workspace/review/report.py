import csv,json,re,subprocess,collections
from html import escape as h
from pathlib import Path
from classify import read
catalog=read()
data={r['id']:r for r in catalog}
topic=collections.Counter(r['theme'] for r in catalog)
for key,theme,ref,url in csv.reader(open('ext.tsv'),delimiter='\t'):
    assert key not in data and theme in topic
    data[key]=dict(id=key,reference=ref,theme=theme,source=url,filename='',status='补充对照')
review={}
for key,lev,aspect,where,finding,boundary,alt in csv.reader(open('focus.txt'),delimiter='|'):
    assert key in data and key not in review
    review[key]=(lev,aspect,where,finding,boundary,alt)
assert len(review)==31 and len(data)==421
queries=json.load(open('queries.json'))
assert len(queries)==73
def a(url,v):
    assert url.startswith(('https://','http://'))
    return f'<a href="{h(url)}" target="_blank" rel="noopener noreferrer">{h(v)}</a>'
def tablefix(m):
    t=m[0]
    keys=re.findall(r'<th>(.*?)</th>',t)
    def fixer(m):
        cells=re.findall('<td>(.*?)</td>',m[2])
        assert len(cells)==len(keys)
        return m[1]+''.join(f'<td data-k="{h(k)}"><div>{v}</div></td>' for k,v in zip(keys,cells))+'</tr>'
    return re.sub(r'(<tr class="(?:odd|even)">)(.*?)</tr>',fixer,t,flags=re.S)
raw=subprocess.check_output(['pandoc','-f','gfm','-t','html5','--wrap=none','Yuan-Decision-20261226.md']).decode()
raw=re.sub(r'<table>.*?</table>',tablefix,raw,flags=re.S)
raw=raw.replace('<a href=', '<a target="_blank" rel="noopener noreferrer" href=')
parts=re.split('<h2 [^>]+>',raw)
assert len(parts)==7
lead=parts[0].strip().splitlines()[-1]
names=['prior','claims','logic','test','decision','sources']
chapters=[]
for idx,(name,part) in enumerate(zip(names,parts[1:]),1):
    chapters.append(f'<section id="{name}"><h2><span class="num">{idx:02d} / 07</span>'+part+'</section>')
head='''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>阿原研究审查 · 回读旧记录能否帮助新体系接手？</title><style>'''+Path('style.css').read_text()+'''</style></head><body>
<header id="top"><div><div class="meta"><span>阿原研究　/　文献与路线审查</span><span>R4　·　2026.12.26</span></div>
<h1>回读旧记录，能否帮助新体系接手？</h1>'''+lead+'''</div></header>
<nav aria-label="章节"><div><a href="#prior">已有先例</a><a href="#claims">创新边界</a><a href="#logic">逻辑反例</a><a href="#test">检验设计</a><a href="#decision">开发判断</a><a href="#sources">范围</a><a href="#index">查文献</a></div></nav><main>'''
def choices(labels):
    return ''.join(f'<option value="{h(k)}">{h(t)}</option>' for k,t in labels)
levels={'正文':'正文选读','摘要':'摘要级','题录节选':'题录节选','目录':'仅归类'}
levelnum={'正文':1,'摘要':2,'题录节选':3,'目录':0}
subjects=collections.Counter(v[1] for v in review.values())
sourcebox='<details id="searches"><summary>检索记录　·　71 条网页查询，2 条 arXiv 全文查询</summary><p class="minor">按检索记录列示，含多次改写的相近查询。检索条数不等于独立研究数。</p><ol>'+''.join(f'<li><b>{h(m)}</b>　{h(q)}</li>' for _,m,q in queries)+'</ol></details>'
chapters[-1]=chapters[-1].replace('</section>',sourcebox+'</section>')
pool=collections.Counter(d['theme'] for d in data.values())
index='''<section id="index"><h2><span class="num">07 / 07</span>文献索引与逐条判断</h2>
<p>共 421 条记录，先列 31 条重点对照。数字沿用仓库编号，X1 至 X9 是补充记录。题名链接指向原目录来源，部分另附核查版本。访问项目原件可能需要仓库权限。</p>
<p class="minor">目录主主题按题名或文件名划分，一条只归一类。VERIFIED 等为仓库原始状态，不表示本次已读正文。主题选项内的数量包含补充记录。</p>
<details><summary>仓库 412 条的分类计数</summary><p class="minor">'''+ '　·　'.join(h(t)+' '+str(n) for t,n in topic.most_common())+'''</p></details>
<form id="filters" class="controls" hidden>
<label class="keyword">搜索题名、作者、编号或评语<input type="search" id="term" placeholder="例如 Stringmol、回读、#62"></label>
<label>范围<select id="scope"><option value="all">全部 421 条</option><option value="notes">重点 31 条</option><option value="project">原目录 412 条</option><option value="extra">补充 9 条</option></select></label>
<label>阅读深度<select id="depth"><option value="">全部</option>'''+choices([(k,v+' '+str(sum(1 for x in review.values() if x[0]==k) if k!='目录' else 390)) for k,v in levels.items()])+'''</select></label>
<label>主主题<select id="theme"><option value="">全部主题</option>'''+choices([(k,k+' '+str(n)) for k,n in pool.most_common()])+'''</select></label>
<label>重点问题<select id="aspect"><option value="">不限</option>'''+choices([(k,k+' '+str(n)) for k,n in subjects.items()])+'''</select></label>
<button type="reset">清除筛选</button></form>
<noscript><p class="noscript">当前可直接浏览全部记录，使用浏览器的页内查找即可检索。</p></noscript>
<div id="state" role="status" aria-live="polite">421 条记录</div><div id="entries">'''
entries=[]
for key in [*review,*[x for x in data if x not in review]]:
    r=data[key]
    lev,asp,where,find,bound,alt=review.get(key,('目录','','','','',''))
    label='#'+key if key.isdigit() else key
    stat=r['status']
    ext='extra' if key.startswith('X') else 'project'
    mode='compact' if lev=='目录' else 'focus'
    part=f'''<article class="entry {mode}" data-src="{ext}" data-id="{key}" data-level="{lev}" data-topic="{h(r['theme'])}" data-asp="{asp}" data-file="{h(r['filename'])}" id="ref-{key}"><small><span class="num">{label}</span><span class="kind{levelnum[lev]} {'type' if lev!='目录' else ''}">{levels[lev]}</span><span>{h(r['theme'])}</span><span>{h(asp)}</span><span>{h(stat)}</span></small><h3>{a(r['source'],r['reference'])}</h3>'''
    if lev!='目录':
        part+=f'<p><b>已有结果</b>{h(find)}</p><p class="border"><b>判断边界</b>{h(bound)}</p><p class="loc">{h(where)}'+('　·　'+a(alt,'核查版本') if alt else '')+'</p>'
    entries.append(part+'</article>')
tail='''</div><div id="end"><a href="#index">回到筛选</a>　·　<a href="#top">回到结论</a></div></section></main>
<footer>阿原 / 2026.12.26　　目录版本 2cb6186c1561　　离线文档 · 仅打开原文链接时需要网络</footer>
<script>
(()=>{
 const el=id=>document.getElementById(id), f=el('filters'), rows=[...document.querySelectorAll('.entry')];
 const items=rows.map(row=>({row,d:row.dataset,s:(row.textContent+' '+row.dataset.file+' '+row.querySelector('a').href).toLowerCase()}));
 function update(){
 const q=el('term').value.toLowerCase().trim().split(/\\s+/).filter(Boolean), sc=el('scope').value, dep=el('depth').value, top=el('theme').value, asp=el('aspect').value;
 let n=0,j=0;
 for(const {row,d,s} of items){
 const focus=d.level!=='目录';
 const ok=(sc==='all'||sc===d.src||(sc==='notes'&&focus))&&(!dep||dep===d.level)&&(!top||top===d.topic)&&(!asp||asp===d.asp)&&q.every(t=>/^#?\\d+$/.test(t)&&t.startsWith('#')?Number(t.slice(1))===Number(d.id):s.includes(t));
 row.hidden=!ok;
 if(ok){n++;if(focus)j++}
 }
 el('state').textContent=n?'显示 '+n+' 条　·　其中 '+j+' 条有重点评语':'没有符合条件的记录，请清除部分筛选条件。';
 }
 f.hidden=false;f.oninput=f.onchange=update;f.onsubmit=e=>{e.preventDefault();update()};f.onreset=()=>setTimeout(update,0);update();
})();
</script></body></html>'''
Path('Yuan-Innovation-Audit-20261226.html').write_text(head+''.join(chapters)+index+'\n'.join(entries)+tail)
