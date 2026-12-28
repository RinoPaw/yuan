from switch import *
for code in ('31','13'):
    f=np.load('D3'+code+'.npz')
    g=np.load('D3'+code[0]*2+'.npz')
    c=f['cut'];ii=windows(c)
    assert np.array_equal(c,g['cut'])
    print(code,'rate before/after; unchanged late; late paired delta; no new pair; next pair by 12/24/48; changed schedules')
    for key in ('base','mix','window','oracle','dp','C'):
        def actions(A):
            y=A[key][:,:,1 if key=='C' else 0]
            return y if key=='C' else 3*y
        a=actions(f)[ii];b=actions(g)[ii]
        q=(a==3);z=(b==3)
        # same draws until acquiring first complete observation; in C only complete records update
        assert np.array_equal(q.any(1),z.any(1))
        assert np.array_equal(q.argmax(1),z.argmax(1))
        print(key,np.round([(actions(f)[windows(c-48,48)]==3).mean(),q[:,:48].mean(),q[:,-48:].mean(),z[:,-48:].mean()],4),report(q[:,-48:]*1.-z[:,-48:]),(~q.any(1)).sum(),[q[:,:k].any(1).sum() for k in (12,24,48)],(a!=b).any(1).sum())
    print('mix Pchange at cut/after48/end192')
    for h in (f,g):print(np.round(h['prob'][ii][:,[0,48,191]].mean(0),4))
