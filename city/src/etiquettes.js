/** Pose chaque étiquette au-dessus de son bâtiment. elements : { id: élément HTML } */
export function placer(quartiers, elements, projeter) {
  const places = quartiers.flatMap(q => {
    const e = elements[q.id]; if (!e) return [];
    const [x, y] = projeter(q.x, q.h, q.z), l = e.offsetWidth, h = e.offsetHeight, m = l / 2 + 6;
    return [{ e, l, h, x: Math.max(m, Math.min(innerWidth - m, x)), y: Math.max(h + 4, y) }];
  });
  // Une étiquette qui en recouvre une autre descend juste en dessous
  places.sort((a, b) => a.y - b.y).forEach((p, i) => places.slice(0, i).forEach(o => {
    if (Math.abs(p.x - o.x) < (p.l + o.l) / 2 && p.y - p.h < o.y + 3) p.y = o.y + p.h + 3;
  }));
  places.forEach(p => { p.e.style.transform = `translate(${p.x}px,${p.y}px) translate(-50%,-100%)`; });
}
