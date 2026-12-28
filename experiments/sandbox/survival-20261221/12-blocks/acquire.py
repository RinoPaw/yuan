"""Give every policy the exact same L4-generated library for each stream."""
from old_probe import Probe
from old_run import task
from streams import stream
from itertools import islice

def acquire(seed):
    shelf=Probe('wide',seed)
    spent=0
    for data,_ in islice(stream(seed),6):
        _,r=task(shelf,data,3600)
        spent+=r['work']
    return tuple(sorted(shelf.book)),spent
