from blocks import Builder, factors, extract
from blocks_open import make_next
from mixed import target
from experiment import stream

def show(label,model,data):
    X,y,z,truth=data
    for x,v in zip(X,z):model.observe(x,v)
    print(label)
    for t,terms,transfer in model.trace:
        print(str(t).rjust(3),'  '.join(' × '.join('x'+str(i) for i in term) for term in terms) or '仅常数项','（采纳来自库的候选）' if transfer else '')
    print('权重（首项为截距）',model.w.round(3))
    print('结束后核对真实项',list(map(factors,truth)))

if __name__=='__main__':
    src=Builder(8)
    show('原任务',src,stream(333000,0,True))
    print('抽掉坐标与权重，保留两插口的重复次数',extract(src.g))
    show('新任务，无库',Builder(8),target(333000,4))
    show('新任务，复用',make_next(src),target(333000,4))
