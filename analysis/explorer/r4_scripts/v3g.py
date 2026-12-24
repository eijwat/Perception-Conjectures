import numpy as np
def groups(s):
    u,i=np.unique(s,return_inverse=True); return [np.nonzero(i==k)[0] for k in range(len(u))]
