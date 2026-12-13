function mixCoverCandidates(mix) {
  const candidates = new Set();
  const add = value => {
    if (typeof value !== "string") return;
    const source = value.trim();
    if (!/^(?:https?:\/\/|data:image\/|blob:|asset:|\/[^/])/i.test(source)) return;
    if (/^https?:\/\//i.test(source)) {
      try {
        const url = new URL(source);
        if (url.username || url.password) return;
        if (["proxy.dotify.fun", "media.dotify.fun"].includes(url.hostname) &&
            ["/covers", "/proxy/image"].includes(url.pathname)) {
          const original = new URL(url.searchParams.get("url") ?? "");
          if (["https:", "http:"].includes(original.protocol) && !original.username && !original.password) {
            candidates.add(original.href);
          }
        }
      } catch {}
    }
    candidates.add(source);
  };
  add(mix.cover_art);
  for (const cover of (mix.covers ?? []).slice(0, 4)) add(cover);
  for (const face of (mix.faces ?? []).slice(0, 3)) add(face.picture);
  for (const track of (mix.tracks ?? []).slice(0, 4)) add(track.cover_art);
  return Array.from(candidates);
}

function DotifyHomeMixCover({ mix, width, height }) {
  const images = t.useMemo(() => mixCoverCandidates(mix), [mix]);
  return n.jsx(DotifyMixArtwork, { images, width, height }, JSON.stringify(images));
}

function DotifyMixArtwork({ images, width, height }) {
  const [index, setIndex] = t.useState(0);
  const [loadedSource, setLoadedSource] = t.useState(null);
  const source = images[index];
  const advance = () => setIndex(current => current === index ? current + 1 : current);
  t.useEffect(() => {
    if (!source || loadedSource === source) return;
    const timeout = setTimeout(advance, 4500);
    return () => clearTimeout(timeout);
  }, [source, index, loadedSource]);
  return n.jsx("span", {
    "aria-hidden": true,
    "data-dotify-mix-cover": true,
    className: "relative block overflow-hidden rounded-cover bg-plate",
    style: {width, height},
    children: source ? n.jsx("img", {
      alt: "",
      draggable: false,
      decoding: "async",
      className: "absolute inset-0 size-full object-cover",
      src: source,
      onLoad: () => setLoadedSource(source),
      onError: advance
    }, source) : n.jsx("span", {
      className: "absolute inset-0 flex items-center justify-center text-muted-foreground",
      children: n.jsx(i.wave, {className: "size-8"})
    })
  });
}
