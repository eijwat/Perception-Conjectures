"""47 で窓24pxのとき、後から選んだしきい値(0.12〜0.15)で5条件が合った。偶然かを、新しい初期値12回(100〜111)で確かめる。
計算の前に固定: 窓24px, くり返し150, しきい値0.13(主の0.25も出す)。位相ずれ3条件とも3つ以上が半分以上、明暗反転2条件とも半分未満なら「合う」"""
import os; os.environ['OPENBLAS_NUM_THREADS']='1'
import importlib,numpy as np; from multiprocessing import Pool
Q=importlib.import_module('47_r3_ld_check'); C=Q.C
if __name__=='__main__':
    T=[0,2,3,5,6]
    with Pool(4) as p: r=p.map(Q.job,[(i,12,s,150) for s in range(100,112) for i in T],chunksize=1)
    for th in(.13,.25): print('しきい値',th,{C[i][0]:f"{sum((a[3]>=th).sum()>=3 for a in r if a[0]==i)}/12" for i in T})
