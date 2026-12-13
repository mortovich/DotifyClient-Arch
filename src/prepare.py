"""Build the patched client locally from a verified Dotify 2.4.1 executable."""
import fcntl
import hashlib
import os
from pathlib import Path
import struct
import subprocess
import tempfile

from elf_assets import EmbeddedAssets
import patches

DEB_SHA = 'd7d81b593548a0c4605e47d15c8e4c737394ea654943e610307c3ee025f6f22a'
IMAGES = '/assets/globals-DxMGEWl6.js'
STORAGE = '/assets/storage-rEg4hGc5.js'
HOME = '/assets/view-DJpVcdZU.js'


def original(folder):
    override = os.getenv('DOTIFY_BINARY')
    local = Path(override or '/usr/lib/dotify-client/dotify')
    if local.is_file() and hashlib.sha256(local.read_bytes()).hexdigest() == patches.SOURCE_SHA256:
        return local
    if override:
        raise ValueError('DOTIFY_BINARY должен указывать на оригинальный Dotify 2.4.1 x86_64')
    package = folder / 'Dotify.deb'
    for host in ('dotify.icu', 'dotify.fun'):
        result = subprocess.run(['curl', '-fsSL', '--proto', '=https', '--connect-timeout', '8',
                                 '--max-time', '100', '-o', package, f'https://{host}/Dotify.deb'])
        if result.returncode or hashlib.sha256(package.read_bytes()).hexdigest() != DEB_SHA:
            continue
        data = subprocess.check_output(['bsdtar', '-xOf', package, 'data.tar.gz'])
        binary = folder / 'original'
        binary.write_bytes(subprocess.check_output(['bsdtar', '-xOf', '-', 'usr/bin/dotify'], input=data))
        return binary
    raise ValueError('Не удалось получить проверенный Dotify 2.4.1. Укажите DOTIFY_BINARY.')


def decode(elf, name):
    offset, length, *_ = elf.assets[name]
    return subprocess.check_output(['brotli', '-dc'], input=elf.data[offset:offset+length])


def main_patch(source):
    return patches.patch_switch(patches.patch_scroll(patches.patch_main(source)))


def build(binary, output):
    elf = EmbeddedAssets(binary)
    if hashlib.sha256(elf.data).hexdigest() != patches.SOURCE_SHA256:
        raise ValueError('Unexpected Dotify executable')
    expected = {}
    for name, patch in [(patches.MAIN_JS, main_patch), (HOME, patches.patch_home),
                        (IMAGES, patches.patch_images), (STORAGE, patches.patch_track_cache)]:
        offset, capacity, _, size, _ = elf.assets[name]
        js = patch(decode(elf, name).decode()).encode()
        packed = subprocess.check_output(['brotli', '-q', '11', '-c'], input=js)
        if len(packed) > capacity:
            raise ValueError(f'Asset too large: {name}')
        elf.data[offset:offset+capacity] = packed.ljust(capacity, b'\0')
        struct.pack_into('<Q', elf.data, size, len(packed))
        expected[name] = js
    output.write_bytes(elf.data)
    verified = EmbeddedAssets(output)
    for name, js in expected.items():
        if decode(verified, name) != js:
            raise ValueError(f'Asset verification failed: {name}')
    output.chmod(0o755)


def prepare_client():
    cache = Path(os.getenv('XDG_CACHE_HOME') or Path.home()/'.cache')/'dotify-arch'
    cache.mkdir(parents=True, exist_ok=True)
    revision = hashlib.sha256()
    for path in sorted(Path(__file__).parent.iterdir()):
        if path.suffix in ('.js', '.py'):
            revision.update(path.read_bytes())
    folder = cache / revision.hexdigest()
    folder.mkdir(exist_ok=True)
    target = folder / 'dotify'
    with (cache/'build.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if not target.is_file():
            print('Подготовка Dotify 2.4.1…', flush=True)
            with tempfile.TemporaryDirectory(dir=folder) as temp:
                tmp = Path(temp)
                build(original(tmp), tmp/'dotify')
                os.replace(tmp/'dotify', target)
    return target
