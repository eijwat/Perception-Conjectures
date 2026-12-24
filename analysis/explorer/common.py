"""共通: パス、族(family)の正規化、メタ表の作成"""
import os, re, hashlib, unicodedata
os.environ.setdefault('OMP_NUM_THREADS','1'); os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import numpy as np, pandas as pd
ROOT='/home/deephp/Claude/Perception-Conjectures/'
IDX=ROOT+'data/illusion-image-index/data/'
OUT=ROOT+'data/analysis/'
HERE=ROOT+'analysis/explorer/'
DISK='/run/media/deephp/hdd6/illusions/'
SZ=512
FAM=[ # (族, 正規表現) 上から順に最初に当たったもの
('ColourSnakesAfter',r'^$a'),
('PDI',r'peripheral drift|rotating snakes?|fraser-wilcox|optimi[sz]ed fraser'),
('Ouchi',r'ouchi'),
('PinnaBrelstaff',r'pinna'),
('FloatingMotion',r'floating (motion|illusion|heart)|fluttering heart|floating'),
('Bulge',r'bulge|checkered illusion of bulge'),
('CafeWall',r'cafe wall|munsterberg|checkerboard tilt|checkered tilt|kitaoka tilt'),
('FraserSpiralTilt',r'fraser|twisted cord|letter[- ]row|typographic tilt|tilted text|spiral illusion|slope illusion|illusory tilt'),
('Zollner',r'zollner'),
('Poggendorff',r'poggendorff'),
('Hering',r'hering illusion|wundt illusion|orbison|ehrenstein geometric'),
('SizeLength',r'muller|ponzo|ebbinghaus|delboeuf|jastrow|vertical-horizontal|oppel|shepard|titchener|corridor|size|sander'),
('TiltOther',r'\btilt illusion|leaning tower|tilt'),
('Munker',r'munker|spiral colour illusion'),
('White',r"white's|white illusion|grating induction"),
('ColourAssim',r'colour assimilation|colour spreading|watercolour|confetti|spatial colour mixing'),
('ColourConstancy',r'colour constancy|vein colour'),
('ColourContrast',r'colour contrast|chromatic contrast|colour induction'),
('LightnessContrast',r'simultaneous (contrast|lightness|brightness)|checker[- ]shadow|brightness contrast|koffka|lightness'),
('GlareGrid',r'glare|scintillating|hermann|irradiation'),
('EdgeInduction',r'cornsweet|chevreul|mach band|craik'),
('IllusoryContour',r'kanizsa|illusory contour|ehrenstein illusion|amodal|subjective contour'),
('ShapeFromShading',r'shape[- ]from[- ]shading|crater|hollow'),
('Impossible',r'impossible|penrose|trident'),
('Ambiguous',r'rubin|necker|reversible|duck|figure-ground|bistable|schroder'),
('AfterimageFade',r'afterimage|troxler|lilac|aftereffect|fading|maxwell'),
('Chromostereo',r'chromostereopsis'),
('MacKay',r'mackay|expanding hole'),
]
def norm(s):
    if not isinstance(s,str): return ''
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower().strip()
    return s.replace('color','colour')
def family(s):
    s=norm(s)
    if not s: return ''
    for f,r in FAM:
        if re.search(r,s): return f
    return 'other'
def h(s): return int(hashlib.md5(s.encode()).hexdigest()[:8],16)
def load_meta():
    return pd.read_csv(OUT+'meta.csv',low_memory=False,keep_default_na=True)
def cache():
    m=load_meta()
    X=np.memmap(OUT+'cache512.u8',dtype=np.uint8,mode='r',shape=(len(m),SZ,SZ,3))
    S=np.memmap(OUT+'cache512.shape.i4',dtype=np.int32,mode='r',shape=(len(m),2))
    return m,X,S
def s2l(u8):
    return _LUT[u8]
_x=np.arange(256)/255.
_LUT=np.where(_x<=0.04045,_x/12.92,((_x+0.055)/1.055)**2.4).astype(np.float32)
