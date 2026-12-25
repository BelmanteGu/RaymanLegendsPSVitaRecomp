"""raki.py <in.wav.ckd> <out.wav>: a RAKI sound (VITA, ATRAC9) as a plain RIFF file ffmpeg reads"""
import struct, sys
d = open(sys.argv[1], 'rb').read(); n = struct.unpack_from('<I', d, 0x14)[0]; out = b''
end = struct.unpack_from('<I', d, 0x10)[0]; o = 0x20
while o + 12 <= end:
    t, off, size = struct.unpack_from('<4sII', d, o); o += 12
    if t in (b'fmt ', b'fact', b'data'): out += t + struct.pack('<I', size) + d[off:off + size] + b'\0' * (size & 1)
open(sys.argv[2], 'wb').write(b'RIFF' + struct.pack('<I', len(out) + 4) + b'WAVE' + out)
