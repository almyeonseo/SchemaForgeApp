const $ = id => document.getElementById(id);

/* 제목 링크와 이 페이지에서 */
document.querySelectorAll('.doc :is(h2, h3)[id]').forEach(h => {
  const a = document.createElement('a');
  a.className = 'anchor'; a.href = '#' + h.id; a.textContent = '#'; a.setAttribute('aria-label', '이 제목의 링크');
  h.append(a);
});
const here = [...document.querySelectorAll('.here a')];
if (here.length) {
  const heads = here.map(a => $(decodeURIComponent(a.hash.slice(1))));
  let last;
  const mark = () => {
    const end = innerHeight + scrollY >= document.documentElement.scrollHeight - 2;
    const at = end ? heads.length - 1 : heads.findLastIndex(h => h.getBoundingClientRect().top < 120);
    if (at === last) return;
    last = at;
    here.forEach((a, i) => a.classList.toggle('on', i === at));
    const list = here[0].parentElement;
    list.scrollTop = at < 0 ? 0 : here[at].offsetTop - list.clientHeight / 2;
  };
  addEventListener('scroll', mark, { passive: true });
  mark();
}
{ /* 목차만 움직인다. scrollIntoView는 주소의 제목으로 가는 스크롤을 끊는다 */
  const toc = document.querySelector('.toc'), at = toc.querySelector('li a[aria-current]');
  if (at) toc.scrollTop = at.getBoundingClientRect().top - toc.getBoundingClientRect().top - toc.clientHeight / 2;
}

/* 그림 크게 보기. 휴대폰에서는 원본 그림을 그대로 열어 손가락으로 키운다. */
document.querySelectorAll('.doc figure a').forEach(a => a.addEventListener('click', e => {
  if (innerWidth < 961 || e.ctrlKey || e.metaKey || e.shiftKey) return;
  e.preventDefault();
  const from = a.firstElementChild, img = $('zoom').querySelector('img');
  img.src = from.src; img.alt = from.alt; img.width = from.naturalWidth;
  $('zoom').showModal();
}));
document.querySelectorAll('dialog').forEach(d => d.addEventListener('click', e => { if (e.target === d) d.close(); }));

/* 검색: 모든 낱말이 든 절을 찾고 제목에 있는 것을 앞에 놓는다 */
let data;
const say = text => { const p = document.createElement('p'); p.textContent = text; $('hits').replaceChildren(p); };
async function openSearch() {
  if (!$('search').open) $('search').showModal();
  $('q').select();
  if (data) return;
  try {
    const r = await fetch('search.json');
    if (!r.ok) throw new Error(r.status);
    data = await r.json();
    search();
  } catch { say('검색 자료를 불러오지 못했습니다. 새로고침한 뒤 다시 시도하세요.'); }
}
function marked(text, words) {
  const out = document.createElement('small'), low = text.toLowerCase();
  const first = Math.min(...words.map(w => low.indexOf(w)).filter(i => i >= 0));
  const from = Number.isFinite(first) ? Math.max(0, first - 30) : 0;
  const part = text.slice(from, from + 130);
  if (from) out.append('… ');
  const split = new RegExp('(' + words.map(w => w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|') + ')', 'gi');
  part.split(split).forEach((s, i) => {
    if (i % 2) { const m = document.createElement('mark'); m.textContent = s; out.append(m); } else out.append(s);
  });
  return out;
}
function search() {
  const words = $('q').value.toLowerCase().split(/\s+/).filter(Boolean);
  if (!data) return;
  if (!words.length) return $('hits').replaceChildren();
  const hits = [];
  for (const [url, page, head, text] of data) {
    const title = (head || page).toLowerCase(), all = (page + ' ' + head + ' ' + text).toLowerCase();
    if (!words.every(w => all.includes(w))) continue;
    hits.push({ url, page, head, text, score: words.filter(w => title.includes(w)).length * 2 + (head ? 0 : 1) });
  }
  if (!hits.length) return say('찾는 말이 든 곳이 없습니다. 낱말을 줄여 보세요.');
  hits.sort((a, b) => b.score - a.score);
  $('hits').replaceChildren(...hits.slice(0, 20).map(h => {
    const a = document.createElement('a'), b = document.createElement('b');
    a.href = h.url; b.append(h.head || h.page);
    if (h.head) { const s = document.createElement('span'); s.textContent = '  ' + h.page; b.append(s); }
    a.append(b, marked(h.text, words));
    a.onclick = () => $('search').close();
    return a;
  }));
}
$('q').addEventListener('input', search);
$('q').addEventListener('keydown', e => { if (e.key === 'Enter' && !e.isComposing) { e.preventDefault(); $('hits').querySelector('a')?.click(); } });
$('search').addEventListener('keydown', e => {
  if (e.isComposing || e.key !== 'ArrowDown' && e.key !== 'ArrowUp') return;
  const list = [$('q'), ...$('hits').querySelectorAll('a')];
  const next = list[list.indexOf(document.activeElement) + (e.key === 'ArrowDown' ? 1 : -1)];
  if (next) { e.preventDefault(); next.focus(); }
});
$('find').onclick = openSearch;
$('find').hidden = false;
if (/Mac|iPhone|iPad/.test(navigator.platform)) $('find').querySelector('kbd').textContent = '⌘ K';
addEventListener('keydown', e => { if ((e.ctrlKey || e.metaKey) && !e.shiftKey && !e.altKey && e.key.toLowerCase() === 'k') { e.preventDefault(); openSearch(); } });
