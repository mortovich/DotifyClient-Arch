#!/usr/bin/python3
"""Launch the native Dotify binary and request window placement via EWMH."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess as sp
import sys
import time

from prepare import prepare_client
DEFAULTS = Path(__file__).with_name('config.js')
CONFIG = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home()/".config")/"dotify-client/config.js"

def settings(path):
    js = re.sub(r"//[^\n]*", "", path.read_text(encoding="utf-8-sig"))
    data = re.fullmatch(r"\s*const\s+config\s*=\s*(\{[^{}]*\})\s*;?\s*", js)
    if not data:
        raise ValueError("ожидается const config = { ... };")
    c = json.loads(data[1])
    c.setdefault("backend", "auto")
    numbers = {"width": (320,32768), "height": (240,32768), "x": (0,32768),
               "y": (0,32768), "startDelayMs": (0,60000)}
    for k,(lo,hi) in numbers.items():
        if type(c.get(k)) is not int or not lo <= c[k] <= hi:
            raise ValueError(f"{k} должен быть целым числом от {lo} до {hi}")
    for k in ("center","alwaysOnTop"):
        if type(c.get(k)) is not bool:
            raise ValueError(f"{k} должен быть true или false")
    if c.get("mode") not in ("normal","maximized","minimized"):
        raise ValueError("mode должен быть normal, maximized или minimized")
    if c["backend"] not in ("auto","x11","wayland"):
        raise ValueError("backend должен быть auto, x11 или wayland")
    unknown = c.keys() - numbers.keys() - {"mode","backend","center","alwaysOnTop"}
    if unknown:
        raise ValueError("неизвестное поле " + ", ".join(sorted(unknown)))
    return c

def run(*args):
    return sp.run(args, text=True, errors="replace", timeout=4, check=True,
                  stdout=sp.PIPE, env=dict(os.environ, LC_ALL="C")).stdout

def find_window(pid):
    matches=[]
    for row in run("wmctrl","-lpxG").splitlines():
        p=row.split(None,9)
        if len(p)<9 or not p[7].lower().startswith("com.dotify.app."):
            continue
        if p[1]=="-1":
            continue
        if p[2]!=str(pid):
            try:
                if Path(f"/proc/{p[2]}/exe").resolve()!=APP:
                    continue
            except OSError:
                continue
        matches.append((int(p[5])*int(p[6]),p[0]))
    return max(matches)[1] if matches else None

def bounds(c,desktops):
    for line in desktops.splitlines():
        if not re.match(r"\s*\d+\s+\*",line):
            continue
        match=re.search(r"WA:\s*(-?\d+),(-?\d+)\s+(\d+)x(\d+)",line)
        if match:
            left,top,w,h=map(int,match.groups())
            width,height=min(w,c["width"]),min(h,c["height"])
            dx=(w-width)//2 if c["center"] else min(w-width,c["x"])
            dy=(h-height)//2 if c["center"] else min(h-height,c["y"])
            return left+dx,top+dy,width,height
    raise ValueError("рабочая область X11 недоступна")

def place(c,pid):
    until=time.monotonic()+15
    while time.monotonic()<until:
        win=find_window(pid)
        if win:
            time.sleep(.8)
            win=find_window(pid)
            if win:
                break
        time.sleep(.18)
    else:
        raise ValueError("окно Dotify не найдено через X11")
    change=("wmctrl","-i","-r",win)
    run("wmctrl","-i","-a",win)
    run(*change,"-b","remove,maximized_vert,maximized_horz")
    time.sleep(.12)
    xywh=bounds(c,run("wmctrl","-d"))
    run(*change,"-e","0,"+",".join(map(str,xywh)))
    run(*change,"-b",("add" if c["alwaysOnTop"] else "remove")+",above")
    if c["mode"]=="maximized":
        run(*change,"-b","add,maximized_vert,maximized_horz")
    if c["mode"]=="minimized":
        run("xdotool","windowminimize",win)

def main():
    parser=argparse.ArgumentParser(description="Dotify Client • Arch Linux")
    parser.add_argument("--check",action="store_true",help="проверить config.js и файлы")
    parser.add_argument("url",nargs="?",help="ссылка dotify://")
    args=parser.parse_args()
    if args.url and not args.url.lower().startswith("dotify:"):
        parser.error("поддерживаются только ссылки dotify:")
    CONFIG.parent.mkdir(parents=True,exist_ok=True)
    if not CONFIG.exists():
        with CONFIG.open("x", encoding="utf-8") as f:
            f.write(DEFAULTS.read_text(encoding="utf-8"))
    try:
        c=settings(CONFIG)
    except ValueError as exc:
        print(f"{CONFIG}: {exc}",file=sys.stderr)
        if args.check:
            return 2
        print("Использую стандартные настройки",file=sys.stderr)
        c=settings(DEFAULTS)
    APP = prepare_client()
    if not os.access(APP,os.X_OK):
        raise FileNotFoundError(str(APP))
    if args.check:
        for tool in ("wmctrl","xdotool"):
            if not shutil.which(tool):
                raise FileNotFoundError(tool)
        print(f"OK • {APP}\n{CONFIG}\n{c}")
        return 0
    env=os.environ.copy()
    env.setdefault("WEBKIT_DMABUF_RENDERER_FORCE_SHM", "1")
    if c["backend"]=="auto":
        backend="x11" if env.get("DISPLAY") else "wayland"
    else:
        backend=c["backend"]
    if not env.get("DISPLAY" if backend=="x11" else "WAYLAND_DISPLAY"):
        raise ValueError("нет графической сессии "+backend+" — проверьте backend в config.js")
    env["GDK_BACKEND"]=backend
    time.sleep(c["startDelayMs"]/1000)
    cmd=[str(APP)]+([args.url] if args.url else [])
    if backend=="wayland":
        os.execve(APP,cmd,env)
    proc=sp.Popen(cmd,env=env)
    try:
        place(c,proc.pid)
    except (OSError,ValueError,sp.SubprocessError) as exc:
        print(f"Настройки окна не применены: {exc}",file=sys.stderr)
    return proc.wait()

if __name__=="__main__":
    try:
        sys.exit(main())
    except (ValueError,OSError) as exc:
        sys.exit(f"Dotify Client: {exc}")

