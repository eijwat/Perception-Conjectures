"""錯視の輪そのものを本当に回す。引数: 受け持ち 数。蛇と鏡 × 毎秒 +3 -3 +12 -12 度。位相1/3の1つ。"""
import sys;src=open('analysis/func/flip12.py').read()
src=src.replace("S=render([ring(s,1,phase=ph*720/N) for ph in (0,1/3,2/3) for s in (B*N,B[::-1]*N,(B+B[::-1])*(N//2))]).expand(-1,12,-1,-1)",
"S=render([ring(s,1,phase=7+v*.02*f) for s in (B*N,B[::-1]*N) for v in (3,-3,12,-12) for f in range(12)]).reshape(8,12,1,-1)").replace("func/flip12","func/he")
exec(src)
