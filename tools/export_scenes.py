"""Turn scenes from Govee's H6631 scene list into GIF / animated PNG files. Usage: export_scenes.py scenes.json outdir name..."""
import base64, json, struct, sys, zlib

def layers(p, o):
    n = p[o]; o += 1; out = []
    for _ in range(n):
        size, = struct.unpack_from('<H', p, o); b = p[o + 2:o + 2 + size]; o += 2 + size
        l, = struct.unpack_from('<H', b, 1); out.append((b[3:3 + l], struct.unpack_from('<H', b, 3 + l + 4)[0]))
    return out, o

def chunks(png):
    i = 8
    while i < len(png):
        n, = struct.unpack_from('>I', png, i); yield png[i + 4:i + 8], png[i + 8:i + 8 + n]; i += 12 + n

def chunk(kind, data):
    return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))

def apng(frames):
    first = dict((k, d) for k, d in chunks(frames[0][0]) if k != b'IDAT'); w, h = struct.unpack('>II', first[b'IHDR'][:8])
    out = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', first[b'IHDR']) + chunk(b'acTL', struct.pack('>II', len(frames), 0)); seq = 0
    for n, (png, ms) in enumerate(frames):
        cs = list(chunks(png))
        if dict(cs)[b'IHDR'] != first[b'IHDR'] or b'PLTE' in dict(cs): raise SystemExit('frames differ in format')
        out += chunk(b'fcTL', struct.pack('>IIIIIHHBB', seq, w, h, 0, 0, ms, 1000, 0, 0)); seq += 1
        data = b''.join(d for k, d in cs if k == b'IDAT')
        if n == 0: out += chunk(b'IDAT', data)
        else: out += chunk(b'fdAT', struct.pack('>I', seq) + data); seq += 1
    return out + chunk(b'IEND', b'')

src, outdir, names = sys.argv[1], sys.argv[2], sys.argv[3:]
found = {s['sceneName']: base64.b64decode(s['lightEffects'][0]['scenceParam'] or '') for c in json.load(open(src))['data']['categories'] for s in c['scenes']}
for name in names:
    p = found[name]
    if p[:5] == b'\x50\x5dGIF': ext, data = 'gif', p[2:]
    elif p[:2] == b'\x50\x5e' and p[6] in (1, 255) and p[7] == 0 and p[layers(p, 8)[1]] == 0: ext, data = 'png', apng(layers(p, 8)[0])
    else: raise SystemExit(f'{name}: unsupported kind of scene')
    f = f"{outdir}/{name}.{ext}"; open(f, 'wb').write(data); print(f"{name}.{ext}", len(data))
