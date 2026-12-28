from replicate import run_seed,emit,Probe
ARMS=('empty','all','freq','credit','wide')
CAPS=(900,1800,3600)
def paired(seed):
    return {str(c):run_seed(seed,c,ARMS,Probe) for c in CAPS}
if __name__=='__main__':emit(paired,343000,48)
