"""毎朝、社内のニュース一覧（Slack の #news-* と同じ出どころ）から新しい記事を集め、members/news.json に書く。
メンバーのホームの「今日の記事」に混ぜて出す。見出し・出どころ・元の記事へのリンク・写真だけを持ち、本文は持たない。
写真が取れない記事は入れない（2026-12-28 Akiさん：写真のない記事は出さない）。
GitHub Actions（.github/workflows/news.yml）で動く。外部のライブラリは使わない。"""
import datetime as dt, email.utils, html, json, pathlib, re, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'members' / 'news.json'
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
GN = 'https://news.google.com/rss/search?hl=ja&gl=JP&ceid=JP:ja&q='
# 名前, 出どころの候補（上から試す）, ホーム（候補がだめなときにフィードを探す）, 1日に出す上限
SRC = [
    ('MarkeZine', ['https://markezine.jp/rss/new/20/index.xml'], 'https://markezine.jp/', 2),
    ('DIGIDAY［日本版］', ['https://digiday.jp/feed/'], 'https://digiday.jp/', 2),
    ('Retail Technology Innovation Hub', ['https://retailtechinnovationhub.com/home?format=rss'], 'https://retailtechinnovationhub.com/', 1),
    ('RTB SQUARE', ['https://rtbsquare.work/feed/'], 'https://rtbsquare.work/', 1),
    ('激しくウォルマートなアメリカ小売業ブログ', ['https://www.dfnt.net/t/atom.xml', 'https://www.dfnt.net/t/index.xml'], 'https://www.dfnt.net/t/', 1),
    ('フリークアウト', ['https://www.fout.co.jp/feed/', 'https://www.fout.co.jp/news/feed/'], 'https://www.fout.co.jp/', 1),
    ('生成AI マーケティング', [GN + urllib.parse.quote('"生成AI" マーケティング')], None, 2),
    ('インバウンド 消費', [GN + urllib.parse.quote('インバウンド 消費')], None, 1),
    ('地方創生', [GN + urllib.parse.quote('地方創生')], None, 1),
    ('人材育成 研修', [GN + urllib.parse.quote('人材育成 研修')], None, 1),
]
DAYS = 3   # これより古い記事は出さない


def get(url, data=None, ref=None, n=1500000):
    h = {'User-Agent': UA, 'Accept-Language': 'ja,en;q=0.8'}
    if ref: h['Referer'] = ref
    if data is not None: h['Content-Type'] = 'application/x-www-form-urlencoded;charset=UTF-8'
    r = urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h), timeout=15)
    b = r.read(n); cs = r.headers.get_content_charset()
    for c in [cs, 'utf-8', 'cp932', 'euc-jp']:
        if not c: continue
        try: return b.decode(c), r.geturl()
        except (UnicodeDecodeError, LookupError): pass
    return b.decode('utf-8', 'replace'), r.geturl()


def tag(e): return e.tag.rsplit('}', 1)[-1].lower()


def kids(e, name): return [c for c in e if tag(c) == name]


def text(e, *names):
    for n in names:
        for c in kids(e, n):
            if (c.text or '').strip(): return c.text.strip()
    return ''


def when(s):
    if not s: return None
    try: return email.utils.parsedate_to_datetime(s).astimezone(dt.timezone.utc)
    except (TypeError, ValueError): pass
    try: return dt.datetime.fromisoformat(s.replace('Z', '+00:00')).astimezone(dt.timezone.utc)
    except ValueError: return None


def img_in(s):
    m = re.search(r'<img[^>]+src=["\']([^"\']+)', s or '', re.I)
    return html.unescape(m.group(1)) if m else ''


def items(xml):
    root = ET.fromstring(xml.encode('utf-8') if isinstance(xml, str) else xml)
    out = []
    for it in root.iter():
        if tag(it) not in ('item', 'entry'): continue
        t = html.unescape(re.sub(r'<[^>]+>', '', text(it, 'title'))).strip()
        u = text(it, 'link')
        if not u:
            for l in kids(it, 'link'):
                if l.get('href') and l.get('rel', 'alternate') == 'alternate': u = l.get('href'); break
        d = when(text(it, 'pubdate', 'published', 'updated', 'date'))
        i = ''
        for c in it.iter():
            n = tag(c)
            ty = (c.get('type') or c.get('medium') or '').lower(); cu = c.get('url') or ''
            pic = 'image' in ty or (not ty and re.search(r'\.(jpe?g|png|webp|gif)(\?|$)', cu, re.I))
            if cu and (n == 'thumbnail' or (n in ('content', 'enclosure') and pic)): i = cu; break
        if not i:
            for c in it.iter():
                if tag(c) in ('encoded', 'content', 'description', 'summary') and c.text: i = img_in(c.text)
                if i: break
        src = text(it, 'source')
        if t and u: out.append({'t': t, 'u': u.strip(), 'd': d, 'i': i, 'src': src})
    return out


def feed(cands, home):
    for u in cands:
        try:
            x, _ = get(u)
            L = items(x)
            if L: return L
        except Exception as e:
            print('  feed failed', u, e)
    if home:
        try:
            h, base = get(home)
            for m in re.finditer(r'<link[^>]+>', h, re.I):
                s = m.group(0)
                if re.search(r'type=["\']application/(rss|atom)\+xml', s, re.I):
                    hr = re.search(r'href=["\']([^"\']+)', s)
                    if hr and 'comment' not in hr.group(1):
                        L = items(get(urllib.parse.urljoin(base, html.unescape(hr.group(1))))[0])
                        if L: return L
        except Exception as e:
            print('  home failed', home, e)
    return []


def og(url):
    """記事のページから、元の記事のURLと、紹介用の写真（og:image）を取る"""
    try:
        h, final = get(url, n=400000)
    except Exception:
        return url, ''
    for p in (r'<meta[^>]+(?:property|name)=["\'](?:og:image|twitter:image)(?::src)?["\'][^>]*content=["\']([^"\']+)',
              r'<meta[^>]+content=["\']([^"\']+)["\'][^>]*(?:property|name)=["\'](?:og:image|twitter:image)'):
        m = re.search(p, h, re.I)
        if m: return final, urllib.parse.urljoin(final, html.unescape(m.group(1)))
    return final, ''


def gnews(url):
    """Google ニュースのリンクを、元の記事のURLに直す。だめなら空"""
    try:
        aid = urllib.parse.urlparse(url).path.rsplit('/', 1)[-1]
        h, _ = get('https://news.google.com/articles/' + aid + '?hl=ja&gl=JP&ceid=JP:ja', n=600000)
        sg = re.search(r'data-n-a-sg="([^"]+)"', h); ts = re.search(r'data-n-a-ts="([^"]+)"', h)
        if not sg or not ts: return ''
        inner = json.dumps(['garturlreq', [['X', 'X', ['X', 'X'], None, None, 1, 1, 'US:en', None, 1, None, None, None, None, None, 0, 1], 'X', 'X', 1, [1, 1, 1], 1, 1, None, 0, 0, None, 0], aid, int(ts.group(1)), sg.group(1)], separators=(',', ':'))
        body = urllib.parse.urlencode({'f.req': json.dumps([[['Fbv4je', inner, None, 'generic']]], separators=(',', ':'))}).encode()
        r, _ = get('https://news.google.com/_/DotsSplashUi/data/batchexecute', data=body, ref='https://news.google.com/')
        part = r.split('\n\n', 1)[1]
        return json.loads(json.loads(part)[0][2])[1]
    except Exception as e:
        print('  gnews failed', e)
        return ''


def main():
    now = dt.datetime.now(dt.timezone.utc); old = now - dt.timedelta(days=DAYS)
    seen, L = set(), []
    for name, cands, home, k in SRC:
        print(name)
        got = 0
        for x in sorted(feed(cands, home), key=lambda x: x['d'] or now, reverse=True):
            if got >= k: break
            if x['d'] and x['d'] < old: continue
            u, s = x['u'], name
            if 'news.google.com' in u:
                u = gnews(u)
                if not u: continue
                s = x['src'] or urllib.parse.urlparse(u).hostname
                x['t'] = re.sub(r'\s+-\s+' + re.escape(x['src']) + r'$', '', x['t']) if x['src'] else x['t']
            i = x['i']
            if not i: u, i = og(u)
            if not i or not i.startswith('http') or u in seen: continue
            seen.add(u); got += 1
            L.append({'u': u, 't': x['t'][:140], 's': s[:40], 'i': i, 'd': (x['d'] or now).strftime('%Y-%m-%d')})
        print('  ->', got)
    day = (now + dt.timedelta(hours=9)).strftime('%Y-%m-%d')
    if not L and OUT.exists(): return print('nothing new; keep the old file')
    OUT.write_text(json.dumps({'day': day, 'L': L}, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    print(len(L), 'articles ->', OUT)


if __name__ == '__main__':
    main()
