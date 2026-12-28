"""Report storage of prediction coefficients only. No memory-byte or latency claims."""
import csv
from pathlib import Path
from statistics import mean
base=Path(__file__).resolve().parent
a=list(csv.DictReader((base/'routing.csv').open()))
assert len(a)==256*14
with (base/'summary.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f)
 w.writerow('实验组,矿图数,全程平均净能,重返平均净能,预测使用系数均值,含旧模型总系数均值,单步系数峰值,旧模型平均份数,成功样本均值'.split(','))
 for m in dict.fromkeys(x['method'] for x in a):
  g=[r for r in a if r['method']==m]
  assert len({r['map'] for r in g})==256
  def mu(k):return round(mean(float(r[k]) for r in g),3)
  w.writerow([m,len(g),mu('total'),mu('back'),mu('activeMean'),mu('storedMean'),max(int(r['storedPeak']) for r in g),mu('slotsMean'),mu('n')])
