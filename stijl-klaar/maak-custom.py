"""Maakt stijl-klaar/custom.css: de aangepaste CSS van Squarespace in het nieuwe palet, zo geschreven dat de Less-editor
van Squarespace (less.js 1.3.3) er precies dezelfde CSS van maakt. En custom-link.css: dezelfde regels als gewone CSS.
Gebruik: python3 stijl-klaar/maak-custom.py <opgehaalde custom.css>"""
import pathlib, re, sys
HIER = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HIER.parent / 'tools/stijl')); import omzetten
t = omzetten.tekst(pathlib.Path(sys.argv[1]).read_text())
t = re.sub(r'^\s*/\*! Squarespace LESS Compiler.*?\*/\s*', '', t)
REKEN = re.compile(r'\d(?:fr|[dsl]v[hw]|cq\w+|vmax|ch|turn|dppx)\b|calc\(|\bmin\(|\bmax\(|clamp\(|/|\d\s+[-+]\s')
DELEN = re.compile(r'(url\((?:"[^"]*"|\'[^\']*\'|[^)]*)\)|"[^"]*"|\'[^\']*\')')
def waarde(m):
    """Less 1.3.3 rekent zelf met + - * / en min()/max(); zulke waarden gaan daarom letterlijk door met ~"..."."""
    prop, v = m[1], m[2]
    b = re.search(r'\s*!\s*important\s*$', v); kern = v[:b.start()] if b else v
    d = DELEN.split(kern)
    if not any(REKEN.search(x) for x in d[::2]): return m[0]
    d[::2] = [re.match(r'\s*', x)[0] + f'~"{x.strip()}"' + re.search(r'\s*$', x)[0] if REKEN.search(x) else x for x in d[::2]]
    return f'{prop}:' + ''.join(d) + (' !important' if b else '')
(HIER / 'custom-link.css').write_text(t)  # gewone CSS, voor een <link> in de header-injectie (niet plakken in de editor)
def blok(m): return '{' + re.sub(r'(?<![\w-])([\w-]+)\s*:\s*((?:url\((?:"[^"]*"|\'[^\']*\'|[^)]*)\)|"[^"]*"|\'[^\']*\'|[^;])+)', waarde, m[1]) + '}'
t = re.sub(r'\{([^{}]*)\}', blok, t)
t = re.sub(r'\}(?=[^}])', '}\n', t)  # een regel per blok: leesbaar in de editor
(HIER / 'custom.css').write_text('/* Aangepaste CSS moza.nu, palet "Sticker met geel" (stijl-klaar/maak-custom.py) */\n' + t.strip() + '\n')
print(len(t), 'tekens')
