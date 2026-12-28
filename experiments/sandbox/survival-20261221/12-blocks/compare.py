from stop import ARMS2
from report import read,report,compare
def summarize(rows,arms):
    report(rows,arms,'gateFull')
    for other in ('tier','gateRandom','gateFull'):
        compare(rows,'gateTier',other)
    compare(rows,'gateOnce','once')
if __name__=='__main__':summarize(read('stop.jsonl.gz',352000,48,ARMS2),ARMS2)
