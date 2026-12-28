from itertools import permutations
for v in permutations(range(8)):
    if [i%4 for i in v[:5]]==[1,0,1,2,3]:print(''.join(map(str,v)))
