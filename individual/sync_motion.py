from pathlib import Path
root=Path(__file__).resolve().parents[1]
p=root/'shared/shaders.js'
s=p.read_text()
a=s.index('const INDIVIDUAL_MOTION = `')+len('const INDIVIDUAL_MOTION = `')
b=s.index('`;',a)
p.write_text(s[:a]+(root/'individual/motion.glsl').read_text()+s[b:])
