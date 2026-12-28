if L==64:
 mode='S';key='64_S';h=next(h for h in data[key]['hits'] if h['actor']==38556)
 x,y,z,w=h['sites'];d=h['exit_B']
 for loc in nb[x]:
    taps=[v for v in activation[loc] if h['birth_A']<v<8256101 and spread(sched(v)[1],v,3,8256101).get(y,8256101)<8256101]
    print(loc,'taps',taps,'deaths',[t for t in death[loc] if h['birth_A']<=t<8256101],'prod',[(t,sched(t)[5]) for t in production[x] if h['birth_A']<t<8256101 and sched(t)[1]==loc],file=sys.stderr)
