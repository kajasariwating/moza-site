"""Zet MOZA-kleuren om naar het palet "Sticker met geel". Gebruik: python3 tools/stijl/omzetten.py <bestand of map> ...
Kan veilig vaker draaien. Rekent hex, %23-hex (SVG in css) en rgb() om. In regels met moza-dark wordt blauwe tekst lichtroze."""
import pathlib, re, sys
LI = {'1F3BD1':'2A339C','E9F25A':'FFDD57','FF7AB6':'EE6AA4','F4F2EC':'FBF6EE','C9D3FF':'D9DCF5','E6E9FF':'D9DCF5','DFE3FF':'D9DCF5','93A4FF':'D9DCF5','9FB0FF':'D9DCF5','8FA0FF':'D9DCF5','6F86FF':'5A63C9','5B74FF':'5A63C9','111111':'1A1E45','111':'1A1E45',
      '12151F':'121433','17181D':'16183A','14151B':'16183A','14151A':'16183A','181C28':'16183A','1E2029':'23265A','25262D':'23265A','2C2F3A':'23265A','2E2E36':'23265A','24262D':'23265A','2A2C35':'23265A','1A1E2B':'23265A','1D1F27':'23265A'}
HX = re.compile(r'(#|%23)([0-9a-f]{6}|111)(?![0-9a-f])', re.I)
RG = [(r'(?<![\d.])31(\s*,\s*)59\1209(?![\d.])', r'42\g<1>51\g<1>156'), (r'(?<![\d.])233(\s*,\s*)242\g<1>90(?![\d.])', r'255\g<1>221\g<1>87'),
      (r'(?<![\d.])255(\s*,\s*)122\g<1>182(?![\d.])', r'238\g<1>106\g<1>164'), (r'(?<![\d.])244(\s*,\s*)242\g<1>236(?![\d.])', r'251\g<1>246\g<1>238'), (r'(?<![\d.])17(\s*,\s*)17\g<1>17(?![\d.])', r'26\g<1>30\g<1>69')]
RG = [(re.compile(a.replace(r'\g<1>', r'(?:\s*,\s*)').replace(r'\1209', r'(?:\s*,\s*)209')), b) for a, b in RG]
DT = re.compile(r'(^|[^-\w])(color\s*:\s*)#(1F3BD1|6F86FF|AEBBFF|93A4FF|9DB0FF|8FA0FF)(?![0-9a-f])', re.I)
DG = re.compile(r'#(?:1a1a1a|1e1e1e|222222|222|2a2a2a|3b3226)(?![0-9a-f])', re.I)
def zet(s, dk=False):
    if dk: s = DG.sub('#23265A', DT.sub(r'\1\2#F9C6DC', s))
    s = HX.sub(lambda m: m[1] + LI[m[2].upper()] if m[2].upper() in LI else m[0], s)
    for a, b in RG: s = a.sub(b, s)
    return s
def tekst(t):
    if 'moza-dark' in t:
        d = re.split(r'([{}])', t)
        for k in range(2, len(d) - 1, 2):
            if d[k-1] == '{' and d[k+1] == '}' and 'moza-dark' in d[k-2]: d[k] = zet(d[k], True)
        t = ''.join(d)
    return zet(t)
if __name__ == '__main__':
    n = 0
    for a in sys.argv[1:]:
        p = pathlib.Path(a)
        for f in ([p] if p.is_file() else [x for x in p.rglob('*') if x.is_file()]):
            if f.suffix not in ('.html','.css','.js','.py','.json','.svg','.webmanifest','.md','.txt'): continue
            o = f.read_text(errors='surrogateescape'); w = tekst(o)
            if w != o: f.write_text(w, errors='surrogateescape'); n += 1; print('omgezet', f)
    print(n, 'bestanden')
