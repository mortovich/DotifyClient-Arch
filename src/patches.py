from pathlib import Path

SOURCE_SHA256 = '70bb310df1f645a1a6373d089087a0737082ba45f91ec56faf9aacbebd37e4b9'
MAIN_JS = '/assets/main-BcgEnW7W.js'
AVATAR_RETURN = ':k=t[19],k}),fq={'


def replace_once(source, before, after):
    if source.count(before) != 1:
        raise ValueError(f'Could not identify the unique frontend target: {before}')
    return source.replace(before, after, 1)


def patch_main(source):
    profile = Path(__file__).with_name('my-profile.js')
    source = replace_once(source, AVATAR_RETURN,
                          ':k=t[19],Wn.jsx(DotifyAvatarMenu,{avatar:k,onSocial:m})}),fq={')
    source = replace_once(source, 'd=null!==c?c:l,m=Bn.useRef(null),f=Bn.useRef(null),h=Bn.useRef(null);let p,g,v;',
                          'd=null!==c?c:l,m=Bn.useRef(null),f=Bn.useRef(null),h=Bn.useRef(null);'
                          + 'const staticBackground = true;'
                          + 'const freezeWallpaper = staticBackground && !c;let p,g,v;')
    source = replace_once(source, 's.width=r.naturalWidth,s.height=r.naturalHeight,null==(e=s.getContext("2d"))||e.drawImage(r,0,0)',
                          '''const scale = Math.min(1, 1600 / Math.max(r.naturalWidth, r.naturalHeight));
s.width = Math.max(1, Math.round(r.naturalWidth * scale));
s.height = Math.max(1, Math.round(r.naturalHeight * scale));
null == (e = s.getContext("2d")) || e.drawImage(r, 0, 0, s.width, s.height)''')
    source = replace_once(source, 'document.hidden||!document.hasFocus()?e.pause():e.play().catch(l_)};return document.addEventListener("visibilitychange",t)',
                          'freezeWallpaper||document.hidden||!document.hasFocus()?e.pause():e.play().catch(l_)};return t(),document.addEventListener("visibilitychange",t)')
    source = replace_once(source, 's[7]!==d?(w=()=>{if(!d||!t_(d))return;',
                          's[7]!==d||s[9]?.[1]!==freezeWallpaper?(w=()=>{if(!d||!t_(d))return;')
    source = replace_once(source, 'k=[d],s[7]=d,s[8]=w,s[9]=k',
                          'k=[d,freezeWallpaper],s[7]=d,s[8]=w,s[9]=k')
    source = replace_once(source, 'let z,A,R,$;return s[18]!==d?(z=t_(d)?Wn.jsx("video",{ref:m,src:d,autoPlay:!0,loop:!0',
                          '''const wallpaperMedia = freezeWallpaper && !t_(d) ? x ?? d : d;
let z,A,R,$;return s[18]?.[0]!==wallpaperMedia||s[18]?.[1]!==freezeWallpaper?(z=t_(d)?Wn.jsx("video",{ref:m,src:d,autoPlay:!freezeWallpaper,loop:!0''')
    source = replace_once(source, 'Wn.jsx("img",{ref:f,src:d,loading:"eager",className:"wallpaper-image',
                          'Wn.jsx("img",{ref:f,src:wallpaperMedia,decoding:"async",loading:"eager",className:"wallpaper-image')
    source = replace_once(source, 's[18]=d,s[19]=z', 's[18]=[wallpaperMedia,freezeWallpaper],s[19]=z')
    source = replace_once(source, 'else if(k)return OP.subscribe(t)},P=[x,p,w,S,k]',
                          'else if(k)return OP.subscribeThrottled(t,33)},P=[x,p,w,S,k]')
    source = replace_once(source, 'const e=e=>{"undefined"!=typeof document&&document.hidden?this.timer=setTimeout(t,e):this.frame=requestAnimationFrame(t)}',
                          'const e=delay=>{delay>0||("undefined"!=typeof document&&document.hidden)?this.timer=setTimeout(t,delay):this.frame=requestAnimationFrame(t)}')
    return f'{profile.read_text()}\n{source}'


def patch_images(source):
    source = replace_once(source, 'async function ld(e,t){if(t){const e=await fetch(t),r=await e.arrayBuffer();',
                          'async function ld(e,t){if(t){const e=await fetch(t,{signal:AbortSignal.timeout(12000)}),r=await e.arrayBuffer();')
    source = replace_once(source, 'let t;try{const r=await fetch(e),n=await r.arrayBuffer();if(sd(r,n.byteLength))',
                          'let t;try{const r=await fetch(e,{signal:AbortSignal.timeout(12000)}),n=await r.arrayBuffer();if(sd(r,n.byteLength))')
    source = replace_once(source, 'if(n.src!==a||n.source!==i)if(n.src=a,n.source=i,Yg(o))',
                          '''if(n.src!==a||n.source!==i||n.size!==t.size)
if(n.src=a,n.source=i,n.size=t.size,n.revision=(n.revision??0)+1,Yg(o))''')
    source = replace_once(source, 'const o=t.src;nd(o).then(a=>{var i;if(e.flags.src!==o)return;',
                          '''const o = t.src;
const revision = e.flags.revision;
nd(o).then(a=>{var i;if(e.flags.revision!==revision)return;''')
    source = replace_once(source, 'ty(e,t,()=>e.flags.src===o)', 'ty(e,t,()=>e.flags.revision===revision)')
    source = replace_once(source, 'const[f,m]=l.useState(C),[g,y]=l.useState(c)',
                          'const[proxiedSource,m]=l.useState(C),[g,y]=l.useState(c)')
    source = replace_once(source, 'const[M]=l.useState(k);let x,_,S,Z,E,A;',
                          '''const[M]=l.useState(k);
const coverRequestMatches = M.flags.src === (e ?? null) && M.flags.source === (t ?? null) && M.flags.size === r;
const f = coverRequestMatches ? proxiedSource : null;
let x,_,S,Z,E,A;''')
    source = replace_once(source, 'const N=f||e;let T;', 'const N=f||(!coverRequestMatches&&C())||e;let T;')
    source = replace_once(source, 'n[48]=v,n[49]=O):O=n[49],O}function iy',
                          '''n[48]=v,n[49]=O):O=n[49],coverRequestMatches?O:{
  ...O, imageError:i, isLoading:!i&&!c, hasLoaded:c, shouldAnimate:!c
}}function iy''')
    source = replace_once(source, 'decoding:M,loading:x,...p},v),t[2]=C',
                          'decoding:M,loading:x,...p},JSON.stringify([b,v])),t[2]=C')
    return source


def patch_track_cache(source):
    return replace_once(source, '.modify(a=>{var e;a.data instanceof Blob||(a.data=new Blob([a.data],{type:null!=(e=a.mimeType)?e:""}),a.size=a.data.size)',
                        '''.modify(a=>{
if (a.data instanceof Blob) {
  if (a.size === a.data.size) return false;
} else {
  a.data = new Blob([a.data], {type: a.mimeType ?? ""});
}
a.size = a.data.size;''')


def patch_scroll(source):
    start = source.index('function AS(e){const t=window.matchMedia(')
    end = source.index('const RS=Bn.forwardRef', start)
    return source[:start] + 'function AS(){return ()=>{}}' + source[end:]


def patch_home(source):
    old_cover = 'n.jsx(ae,{covers:c,size:Rt,width:m,className:"cover-zoom transition-transform duration-cover ease-gentle"})'
    new_cover = 'n.jsx(DotifyHomeMixCover,{mix:l,width:m,height:Rt},l.id)'
    source = replace_once(source, old_cover, new_cover)
    source = replace_once(source,
                          'n.jsx(ae,{covers:[e],size:Rt,className:0===s?"cover-zoom transition-transform duration-cover ease-gentle":void 0})',
                          'n.jsx(DotifyHomeMixCover,{mix:{tracks:[e]},width:Rt,height:Rt})')
    source = replace_once(source, 'let r,l=tt(),o={width:0,height:0},d=!0,m=0,h=0,p=0;const f=',
                          '''let r,l=tt(),o={width:0,height:0},d=!0,m=0,h=0,p=0;
const scrollViewport = e.closest(".app-scrollbar");
let scrollIdleTimer;
const onViewportScroll = () => {
  if (scrollIdleTimer === undefined) y();
  clearTimeout(scrollIdleTimer);
  scrollIdleTimer = setTimeout(() => {
    scrollIdleTimer = undefined;
    w();
  }, 140);
};
const f=''')
    source = replace_once(source, 'b=()=>!n&&d&&!document.hidden',
                          'b=()=>scrollIdleTimer===undefined&&!n&&d&&!document.hidden')
    source = replace_once(source, 'b()&&(n?m=requestAnimationFrame(j):r=setTimeout(()=>{r=void 0,m=requestAnimationFrame(j)},33))',
                          'b()&&(r=setTimeout(()=>{r=void 0,m=requestAnimationFrame(j)},50))')
    source = replace_once(source, 'w=()=>{if(!b())return y(),a.morph=1',
                          'w=()=>{if(scrollIdleTimer!==undefined)return;if(!b())return y(),a.morph=1')
    source = replace_once(source, 'return N.observe(e),document.addEventListener("visibilitychange",w),w(),()=>{u.current=()=>{},y(),',
                          '''return N.observe(e),scrollViewport?.addEventListener("scroll",onViewportScroll,{passive:true}),document.addEventListener("visibilitychange",w),w(),()=>{u.current=()=>{},y(),clearTimeout(scrollIdleTimer),scrollViewport?.removeEventListener("scroll",onViewportScroll),''')
    return Path(__file__).with_name('mix-cover.js').read_text() + '\n' + source


def patch_switch(source):
    source = replace_once(source, 'const hM=e=>{e.failedDirect=[]', 'const hM=e=>{e.playingElement=null,e.failedDirect=[]')
    source = replace_once(source, 'onPause:e=>{t.recovering', '''onPause:audio=>{
if (audio!==t.playingElement || audio.getAttribute("data-last-id")!==String(e.currentSongId())) return;
t.recovering''')
    source = replace_once(source, 't.recovering||e.error||e.ended||!e.paused||(isNaN(e.currentTime)||bs.getState().setCurrentTime(e.currentTime)', 't.recovering||audio.error||audio.ended||!audio.paused||(isNaN(audio.currentTime)||bs.getState().setCurrentTime(audio.currentTime)')
    source = replace_once(source, 'onPlaying:n=>{e.clearReach()', 'onPlaying:n=>{if(n.getAttribute("data-last-id")!==String(e.currentSongId()))return;t.playingElement=n,e.clearReach()')
    source = replace_once(source, 'const h=async()=>{var e,t,a;if(!(l.readyState<2))', '''if (!m && er.getState().isPlaying) se.play(l).catch(()=>{});
const h=async()=>{var e,t,a;if(!(l.readyState<2))''')
    source = replace_once(source, 'o.getAttribute("src")&&o.readyState>=1', 'o.getAttribute("src")&&!o.error&&o.networkState!==3&&(o.readyState>=1||o.networkState===2)')
    source = replace_once(source,'r.pause(),se.setVolume(0,!1,r),o.currentTime=0,se.swapSlots()', 'r.pause(),se.setVolume(0,!1,r),o.currentTime>0&&(o.currentTime=0),se.swapSlots()')
    return source

