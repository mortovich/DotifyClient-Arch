from pathlib import Path
import sys
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root/'src'))
import prepare

with tempfile.TemporaryDirectory() as temp:
    folder = Path(temp)
    output = folder/'dotify'
    prepare.build(prepare.original(folder), output)
    elf = prepare.EmbeddedAssets(output)
    for name in (prepare.patches.MAIN_JS, prepare.IMAGES, prepare.STORAGE, prepare.HOME):
        js = prepare.decode(elf, name)
        subprocess.run(['node', '--input-type=module', '--check'], input=js, check=True)
        (folder/Path(name).name).write_bytes(js)
    for test, names in [('verify-playback.cjs', [prepare.patches.MAIN_JS]),
                        ('verify-patches.cjs', [prepare.IMAGES, prepare.STORAGE])]:
        subprocess.run(['node', root/'tests'/test, *(folder/Path(n).name for n in names)], check=True)
