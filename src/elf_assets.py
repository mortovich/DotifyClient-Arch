import re
import struct
import sys
from pathlib import Path


class EmbeddedAssets:
    def __init__(self, path):
        self.data = bytearray(Path(path).read_bytes())
        if self.data[:6] != b'\x7fELF\x02\x01':
            raise ValueError('Expected a 64-bit little-endian ELF')
        self.phoff = struct.unpack_from('<Q', self.data, 32)[0]
        self.phentsize, self.phnum = struct.unpack_from('<HH', self.data, 54)
        self.headers = [struct.unpack_from('<II6Q', self.data, self.phoff + i * self.phentsize)
                        for i in range(self.phnum)]
        dyn = next(h for h in self.headers if h[0] == 2)
        tags = dict(struct.iter_unpack('<QQ', self.data[dyn[2]:dyn[2] + dyn[5]]))
        reloc_start = self.file_offset(tags[7])
        self.relocations = {}
        for offset in range(reloc_start, reloc_start + tags[8], tags[9]):
            address, kind, addend = struct.unpack_from('<QQq', self.data, offset)
            if kind == 8:
                self.relocations[address] = (addend, offset)
        self.assets = {}
        for address, (name_address, _) in self.relocations.items():
            content = self.relocations.get(address + 16)
            if not content:
                continue
            place = self.file_offset(address)
            length = struct.unpack_from('<Q', self.data, place + 8)[0]
            if not 4 <= length <= 255:
                continue
            name_offset = self.file_offset(name_address)
            name_bytes = self.data[name_offset:name_offset + length]
            if not re.fullmatch(rb'/?(?:[\w.-]+/)*[\w.-]+\.(?:html|js|css|svg|json|map|wasm)', name_bytes):
                continue
            content_length = struct.unpack_from('<Q', self.data, place + 24)[0]
            if not 0 < content_length < len(self.data):
                continue
            self.assets[name_bytes.decode()] = (self.file_offset(content[0]), content_length, content[1], place + 24, content[0])

    def file_offset(self, address):
        for typ, _, off, base, _, size, _, _ in self.headers:
            if typ == 1 and base <= address < base + size:
                return off + address - base
        raise ValueError(f'Unmapped file address: {address:#x}')


if __name__ == '__main__':
    elf = EmbeddedAssets(sys.argv[1])
    for name, (offset, length, _, _, _) in sorted(elf.assets.items()):
        print(name, offset, length, elf.data[offset:offset+16].hex())
