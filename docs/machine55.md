# 55番(deep24, RTX 3090)の使い方
- 2026-12-24、エイジさんの許可で追加の計算機として使う。つなぎ方は `ssh deep24`(49番から)。
- 置き場所は `~/claude-perception-3090` だけ。ほかのフォルダーは変えない。
- PyTorch は `~/claude-fishtron-3090/venv/bin/python` を**読むだけ**で借りる(`PYTHONDONTWRITEBYTECODE=1`)。何も入れない。torch 2.14.0+cu130、numpy、PIL はある。scipy、skimage、pandas、matplotlib はない(解析は49番で行う)。
- 外のサイトへの接続は、証明書が orion.ac.jp に変わる(ネットワーク認証と思われる)。証明書の確認を外さない。
- 始める前に `nvidia-smi` と `uptime` で空きを見る。`nice` をつける。
- C0028 の本番は計画を固定ずみなので、49番のまま最後まで走らせる。
