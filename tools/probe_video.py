"""動画の長さ・大きさ・コマ数を表にする。使い方: probe_video.py 出力.csv フォルダ..."""
import sys, csv, pathlib
from concurrent.futures import ThreadPoolExecutor
import av

def probe(p):
    try:
        with av.open(str(p)) as c:
            s = c.streams.video[0]
            sec = float(c.duration or 0) / av.time_base
            f = next(c.decode(s))
            return [p.parent.name, p.name, s.codec_context.name, f.width, f.height,
                    round(float(s.average_rate or 0), 3), round(sec, 1), p.stat().st_size, ""]
    except Exception as e:
        return [p.parent.name, p.name, "", "", "", "", "", p.stat().st_size, repr(e)[:80]]

if __name__ == "__main__":
    files = [p for d in sys.argv[2:] for p in sorted(pathlib.Path(d).iterdir()) if not p.name.startswith(".")]
    with ThreadPoolExecutor(4) as ex:
        rows = list(ex.map(probe, files))
    with open(sys.argv[1], "w", newline="") as f:
        csv.writer(f).writerows([["set", "file", "codec", "w", "h", "fps", "sec", "bytes", "error"]] + rows)
    for name in sorted({r[0] for r in rows}):
        r = [x for x in rows if x[0] == name]
        ok = [x for x in r if not x[8]]
        print(name, "本数", len(r), "読めない", len(r) - len(ok), "合計時間(h)", round(sum(x[6] for x in ok) / 3600, 1),
              "大きさ・コマ", sorted({(x[3], x[4], x[5]) for x in ok}))
