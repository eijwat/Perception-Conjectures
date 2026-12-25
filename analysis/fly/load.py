import pandas as pd,numpy as np
a=pd.read_feather('ann.feather');n=pd.read_feather('nt09.feather')
print(a.shape,list(a.columns));print(n.shape,list(n.columns))
for c in ['superclass','class','type','flywireType','somaSide','status','statusLabel','predictedNt','consensusNt']:
    if c in a: print(c,a[c].nunique(),a[c].value_counts().head(14).to_dict())
import pyarrow.feather as f
t=f.read_table('w.feather',memory_map=True);print(t.schema,t.num_rows)
