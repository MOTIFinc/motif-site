"""公開の前に最後に実行する（wbr.py → stamp.py → en.py → fresh.py）。
公開サイトのページは、ブラウザ（特にiPhoneのSafari）が最大10分ほど古い版を持ち続けることがある。
各ページに自分の版の番号を埋め込み、build.json に最新の番号を書く。開いたページが古ければ、1回だけ新しい版を読み直す。"""
import hashlib, json, pathlib, re
root = pathlib.Path(__file__).resolve().parent.parent
PAGES = {'/': 'index.html', '/contact.html': 'contact.html', '/privacy.html': 'privacy.html',
         '/en/': 'en/index.html', '/en/contact.html': 'en/contact.html', '/en/privacy.html': 'en/privacy.html',
         '/members/': 'members/index.html', '/members/card/': 'members/card/index.html', '/invite/': 'invite/index.html'}
MARK = '<script id="fresh">'
JS = ("(function(){var v='%s',p=location.pathname.replace(/index\\.html$/,''),k='fresh:'+p;"
      "if(/[?&]b=/.test(location.search)&&window.URL&&history.replaceState){var u=new URL(location.href);u.searchParams.delete('b');history.replaceState(null,'',u)}"
      "if(!window.fetch)return;fetch('/build.json?t='+Date.now(),{cache:'no-store'}).then(function(r){return r.json()}).then(function(j){var n=j[p];"
      "if(n&&n!==v&&sessionStorage.getItem(k)!==n){sessionStorage.setItem(k,n);var u=new URL(location.href);u.searchParams.set('b',n);location.replace(u)}})['catch'](function(){})})();")
out = {}
for key, rel in PAGES.items():
    f = root / rel; s = f.read_text(encoding='utf-8')
    s = re.sub(r'\s*<script id="fresh">.*?</script>\s*', '\n', s, flags=re.S)
    s = re.sub(r'\s*</head>', '\n</head>', s, count=1)   # 何度実行しても同じ形・同じ番号になるように
    h = hashlib.sha1(s.encode()).hexdigest()[:10]
    s = s.replace('\n</head>', '\n' + MARK + (JS % h) + '</script>\n</head>', 1)
    f.write_text(s, encoding='utf-8'); out[key] = h
(root / 'build.json').write_text(json.dumps(out, indent=1) + '\n', encoding='utf-8')
print(out)
