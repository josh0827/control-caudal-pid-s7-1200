"""Lee las pantallas HMI y las variables HMI de un proyecto TIA Portal (V16) sin abrir TIA.

Usa el indice de busqueda del proyecto (IM/SearchIndex, Lucene 2.9): cada objeto guarda su
id y el de su padre (###id, ###ImmediateParentId) y sus propiedades como vectores de terminos
(Name, Text, TextOff, Functions, TagValueForPropertyTagPage, UITypeEditorTagExpression, Mode...).
Refleja el ultimo estado del editor. No da posiciones ni tamanos.

Uso:
  python -I tia_hmi_indice.py "C:/ruta/Proyecto_TIA" [pantalla ...] [--variables]
Ejemplo:
  python -I tia_hmi_indice.py "D:/Proyectos/Planta_Tanques" flujo "flujo ajustes" --variables
Solo lectura: no escribe nada en el proyecto.
"""
import collections
import json
import os
import struct
import sys


class R:
    def __init__(self, b, p=0):
        self.b, self.p = b, p

    def byte(self):
        v = self.b[self.p]; self.p += 1; return v

    def int(self):
        v = struct.unpack('>i', self.b[self.p:self.p + 4])[0]; self.p += 4; return v

    def long(self):
        v = struct.unpack('>q', self.b[self.p:self.p + 8])[0]; self.p += 8; return v

    def vint(self):
        v, shift = 0, 0
        while True:
            c = self.byte(); v |= (c & 0x7f) << shift; shift += 7
            if not c & 0x80:
                return v

    def raw(self, n):
        v = self.b[self.p:self.p + n]; self.p += n; return v

    def string(self):
        return self.raw(self.vint()).decode('utf-8', errors='replace')


def base36(n):
    s = ''
    while True:
        n, r = divmod(n, 36); s = '0123456789abcdefghijklmnopqrstuvwxyz'[r] + s
        if n == 0:
            return s


def load_files(d, seg, compound):
    files = {}
    if compound:
        b = open(os.path.join(d, seg + '.cfs'), 'rb').read()
        r = R(b); ent = []
        for _ in range(r.vint()):
            off = r.long(); ent.append((off, r.string()))
        for i, (off, name) in enumerate(ent):
            end = ent[i + 1][0] if i + 1 < len(ent) else len(b)
            files[name.split('.')[-1]] = b[off:end]
    else:
        for fn in os.listdir(d):
            if fn.startswith(seg + '.'):
                files[fn.split('.')[-1]] = open(os.path.join(d, fn), 'rb').read()
    return files


def field_names(b):
    r = R(b); fmt = r.vint()
    n = r.vint() if fmt >= 0x80000000 else fmt  # formato -2 escrito como VInt de 5 bytes
    out = []
    for _ in range(n):
        out.append(r.string()); r.byte()
    return out


def deleted_docs(b):
    r = R(b); first = r.int(); dels = set()
    if first == -1:  # formato d-gaps
        r.int(); count = r.int(); idx = 0
        while len(dels) < count and r.p < len(b):
            idx += r.vint(); byte = r.byte()
            dels.update(idx * 8 + k for k in range(8) if byte >> k & 1)
    else:
        count = r.int(); bits = r.raw((first + 7) // 8)
        dels.update(i for i in range(first) if bits[i >> 3] >> (i & 7) & 1)
    return dels


def segment_docs(d, seg, ndocs, delgen, compound):
    f = load_files(d, seg, compound)
    names = field_names(f['fnm'])
    dels = set()
    if delgen > 0:
        dn = os.path.join(d, '%s_%s.del' % (seg, base36(delgen)))
        if os.path.exists(dn):
            dels = deleted_docs(open(dn, 'rb').read())
    fdx, fdt = R(f['fdx']), R(f['fdt'])
    tv = 'tvx' in f
    if tv:
        tvx, tvd, tvf = R(f['tvx']), R(f['tvd']), R(f['tvf'])
    out = []
    for i in range(ndocs):
        if i in dels:
            continue
        fdx.p = 4 + i * 8; fdt.p = fdx.long(); stored = {}
        for _ in range(fdt.vint()):
            fn = fdt.vint(); bits = fdt.byte()
            if bits & 2:
                fdt.p += fdt.vint(); val = '<bin>'
            else:
                val = fdt.string()
            stored.setdefault(names[fn], []).append(val)
        vec = {}
        if tv:
            tvx.p = 4 + i * 16; tvd.p = tvx.long(); pos = [tvx.long()]
            nf = tvd.vint(); nums = [tvd.vint() for _ in range(nf)]
            for _ in range(nf - 1):
                pos.append(pos[-1] + tvd.vint())
            for fn, p in zip(nums, pos):
                tvf.p = p; nt = tvf.vint(); bits = tvf.byte(); prev = b''; toks = []
                for _ in range(nt):
                    start = tvf.vint(); term = prev[:start] + tvf.raw(tvf.vint()); prev = term
                    freq = tvf.vint(); pl = []
                    if bits & 1:
                        acc = 0
                        for _ in range(freq):
                            acc += tvf.vint(); pl.append(acc)
                    if bits & 2:
                        for _ in range(freq):
                            tvf.vint(); tvf.vint()
                    for q in (pl or [10000 + len(toks)]):
                        toks.append((q, term.decode('utf-8', errors='replace')))
                vec[names[fn]] = ' '.join(t for _, t in sorted(toks))
        out.append(dict(stored=stored, tv=vec))
    return out


def read_index(proj):
    d = os.path.join(proj, 'IM', 'SearchIndex')
    seg_file = max((fn for fn in os.listdir(d) if fn.startswith('segments_')), key=lambda x: int(x.split('_')[1], 36))
    r = R(open(os.path.join(d, seg_file), 'rb').read())
    r.int(); r.long(); r.int(); docs = []
    for _ in range(r.int()):
        name = r.string(); ndocs = r.int(); delgen = r.long()
        if r.int() != -1:
            r.string(); r.byte()
        r.byte()
        for _ in range(max(r.int(), 0)):
            r.long()
        compound = r.byte() == 1; r.int(); r.byte()
        for _ in range(r.int()):
            r.string(); r.string()
        docs += segment_docs(d, name, ndocs, delgen, compound)
    return [x for x in docs if '###id' in x['stored']]


KEEP = ('Text', 'TextOff', 'Functions', 'TagValueForPropertyTagPage', 'UITypeEditorTagExpression', 'Mode',
        'RangeFromTo', 'FormatPattern', 'Unit', 'Picture', 'BackColor')


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    docs = read_index(args[0])
    kids = collections.defaultdict(list)
    for x in docs:
        p = x['stored'].get('###ImmediateParentId', [None])[0]
        if p:
            kids[p].append(x)
    screens = {x['tv'].get('Name'): x for x in docs if 'GridColor' in x['tv'] and len(x['tv']) <= 3 and x['tv'].get('Name')}
    print('Pantallas:', ', '.join('%s (%d)' % (n, len(kids[s['stored']['###id'][0]])) for n, s in screens.items()))

    def show(x, depth):
        tv = x['tv']; keep = {k: tv[k] for k in KEEP if k in tv}
        print('  ' * depth + '- ' + tv.get('Name', '?') + ('  ' + json.dumps(keep, ensure_ascii=False) if keep else ''))
        for k in kids.get(x['stored']['###id'][0], []):
            show(k, depth + 1)

    for name in args[1:]:
        if name.lower() in screens:
            print('\n#####', name); show(screens[name.lower()], 0)
        else:
            print('\nNo existe la pantalla', name)
    if '--variables' in sys.argv:
        print('\n##### Variables HMI')
        for x in sorted((x for x in docs if 'ControllerTag' in x['tv'] or 'Connection' in x['tv']), key=lambda x: x['tv'].get('Name', '')):
            tv = x['tv']; lim = '%s..%s' % (tv.get('LimitLowConstant', ''), tv.get('LimitHighConstant', '')) if 'LimitHighConstant' in tv else ''
            print('%-32s %-40s %-6s %-5s %s' % (tv.get('Name'), tv.get('ControllerTag', ''), tv.get('DataType', ''), tv.get('AcquisitionCycle', ''), lim))


if __name__ == '__main__':
    main()
