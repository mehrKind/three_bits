import uuid
from html import escape


def generate_barcode():
    return 'TB' + uuid.uuid4().hex[:14].upper()


def barcode_svg(value):
    alphabet = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ-. $/+%'
    codes = [0x034,0x121,0x061,0x160,0x031,0x130,0x070,0x025,0x124,0x064,0x109,0x049,0x148,0x019,0x118,0x058,0x00D,0x10C,0x04C,0x01C,0x103,0x043,0x142,0x013,0x112,0x052,0x007,0x106,0x046,0x016,0x181,0x0C1,0x1C0,0x091,0x190,0x0D0,0x085,0x184,0x0C4,0x0A8,0x0A2,0x08A,0x02A]
    x, bars = 12, []
    for char in '*' + value + '*':
        code = 0x094 if char == '*' else codes[alphabet.index(char)]
        for bit in range(9):
            width = 3 if code & (1 << (8 - bit)) else 1
            if bit % 2 == 0:
                bars.append(f'<rect x="{x}" y="0" width="{width}" height="56"/>')
            x += width
        x += 1
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {x+12} 76"><rect width="100%" height="100%" fill="white"/><g fill="black">{"".join(bars)}</g><text x="{(x+12)/2}" y="71" text-anchor="middle" font-family="monospace" font-size="10">{escape(value)}</text></svg>'
