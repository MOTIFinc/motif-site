"""英語版（/en/）を、日本語のページから作る。公開の前に、wbr.py と stamp.py のあとで実行する。
文の対訳は T にまとめてある。日本語を直したら、ここの対訳も合わせて直す。
事例（CASE STUDY）は日本語のまま残す（2026-12-28 Akiさん「事例はこのままで大丈夫」）。"""
import re, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
T = {
 'メニューを開く': 'Open menu', '見つける・魅せる・届けるの3つの円が重なり、真ん中にMOTIF': 'Three overlapping circles, Find, Show and Deliver, with MOTIF at the center', '水谷彬人': 'Akito Mizutani', 'ページの先頭へ戻る': 'Back to top',
 'ブランドの当たり前を、振り向かれる理由に。': 'What your brand takes for granted,<br>made the reason people turn around.',
 '海外で積んできた目で、見慣れた良さを見つけ直す。キャスティングから撮影、SNS、イベントまで形にします。': 'With an eye trained abroad, we rediscover the strengths you no longer see,<br>and bring them to life, from casting and photography to social media and events.',
 'その良さに、まだ出会っていない人がいる。': 'There are people who have yet<br>to discover what makes you good.',
 'MOTIFは、パリと東京を拠点に活動するクリエイティブチームです。代表の水谷彬人は、GUCCIやLouis Vuittonなど海外ブランドの撮影にモデルとして参加してきました。そこで、光の当て方から人物の仕草まで、ブランドが自らの見え方を細かく設計する現場を経験しています。': 'MOTIF is a creative team based in Paris and Tokyo. Our founder, Akito Mizutani, has worked as a model on shoots for international brands such as GUCCI and Louis Vuitton. There he saw how brands design every detail of how they are seen, from the way the light falls to the gestures of the people in the frame.',
 '現在は撮影する側に立ち、パリを拠点に日本と海外を行き来しています。商品、サービス、空間。長く磨いてきた企業ほど、その良さが内側で当たり前になり、外に伝わりにくくなります。それは、誠実に積み重ねてきた結果でもあります。MOTIFは、その良さを外側の視点から見つけ直します。': 'Today he works behind the camera, based in Paris and moving between Japan and the rest of the world. Products, services, spaces: the longer a company has refined them, the more their strengths are taken for granted inside, and the harder they are to convey outside. That, too, is the result of years of honest work. MOTIF rediscovers those strengths from an outside point of view.',
 '撮られる側と撮る側、日本と海外。その両方を知る立場から、ブランドの良さをどこから見せれば届くかを定め、形にします。': 'In front of the camera and behind it, in Japan and abroad. Knowing both sides, we decide where to show your brand from so that it reaches people, and we make it happen.',
 '各都市に、MOTIFのチームがいます。窓口はひとつ。案件に合わせて都市をまたいで組み、企画から仕上げまで目を通します。': 'MOTIF has a team in each city, with one point of contact.<br>We build each project across cities and stay with it from planning to the finished work.',
 '立つ場所が、違う。': 'We stand somewhere different.',
 '撮られる側を、知っている。': 'We know what it is like to be photographed.',
 'カメラの前の緊張も、それがほどける瞬間も知っている。だから、ブランドに合う人を選び、その人らしさのまま撮れる。キャスティングから撮影まで、人を通してブランドを見せます。': 'We know the tension in front of the camera, and the moment it melts away. So we can choose people who fit your brand and photograph them as themselves. From casting to the shoot, we show your brand through people.',
 '離れているから、見えるものがある。': 'Distance shows you things.',
 'パリに暮らし、日本とその外を行き来しています。その距離で見つけたものを、届く形にします。': 'We live in Paris and move between Japan and the world beyond. What we find from that distance, we shape into something that reaches people.',
 '企画書がピークの仕事は、しない。': 'We don’t do work that peaks at the proposal.',
 '企画した人の目が、最後の一枚まで入ります。': 'The eye that shaped the idea stays on it until the very last image.',
 '見つける、魅せる、届ける': 'Find, show, deliver',
 '見つける': 'Find', '魅せる': 'Show', '届ける': 'Deliver',
 '何を、どこから見せるかを決める': 'Decide what to show, and from where',
 '適切な表現手法に落とし込む': 'Turn it into the right form of expression',
 '広告・SNS・イベントで届ける': 'Deliver it through advertising, social media and events',
 '撮影だけでも、企画から発信まで通しでも、お受けします。': 'We take on a single shoot, or everything from planning to publishing.',
 '一度の制作を、確かに。': 'One production, done right.',
 '商品撮影、映像制作など。': 'Product photography, video production and more.',
 'どれか一つを': 'One of the three',
 '一つの企画を、最後まで。': 'One campaign, all the way through.',
 'キャンペーン企画、複数媒体への展開など。': 'Campaign planning, roll-out across media and more.',
 '三つを、一度通して': 'All three, once through',
 'ブランドを、長く磨く。': 'Refining your brand over time.',
 'SNS表現の改善、定期撮影など。': 'Better social media, regular shoots and more.',
 '三つを、くり返し': 'All three, again and again',
 '依頼が固まっていなくても、大丈夫です。振り向かれる理由は、もう、そこにあります。': 'Your brief doesn’t need to be final.<br>The reason people turn around is already there.',
 '相談する': 'Get in touch',
 '必須の項目を入力してください。': 'Please fill in the required fields.',
 'ありがとうございます。': 'Thank you.',
 'メッセージを受け取りました。内容を確認して、5営業日以内にご連絡します。': 'We have received your message and will reply within 5 business days.',
 '← MOTIF トップへ': '← Back to MOTIF',
 '5営業日以内にご連絡します。メールでも受け付けています。': 'We reply within 5 business days. You can also email us at',
 'このサイトで受け取る情報の扱いについて。': 'How we handle the information this site receives.',
 'プライバシーポリシー': 'Privacy Policy',
 '受け取る情報': 'What we receive',
 'お問い合わせフォームに入れていただいた、お名前、会社名、メールアドレス、ご相談内容です。メールでお問い合わせいただいたときは、そのメールの内容です。': 'The name, company, email address and message you enter in the contact form. If you contact us by email, the contents of that email.',
 '使う目的': 'How we use it',
 'お問い合わせへのお返事と、ご相談への対応のためだけに使います。': 'Only to reply to you and to respond to your inquiry.',
 '外に渡さないこと': 'We do not share it',
 '法律で求められた場合を除き、ご本人の同意なく、ほかの人や会社に渡しません。フォームの受け取りと保管には、Googleのサービスを使っています。': 'Except where the law requires it, we do not pass it to any other person or company without your consent. We use Google services to receive and store form submissions.',
 'クッキーとアクセス解析': 'Cookies and analytics',
 'アクセス解析や広告のためのクッキーは使っていません。文字の表示に Google Fonts を使っているため、ページを開くと、IPアドレスなどの基本的な情報がGoogleに送られます。はじめの演出を一度だけにするため、ブラウザの一時的な保存領域を使いますが、個人を特定するものではありません。': 'We do not use cookies for analytics or advertising. We use Google Fonts to display text, so opening a page sends basic information such as your IP address to Google. We use your browser’s storage to show the opening animation only once; this does not identify you.',
 '確認、訂正、削除': 'Access, correction and deletion',
 'お送りいただいた情報の確認、訂正、削除のご希望は、下のアドレスへご連絡ください。': 'To see, correct or delete the information you sent us, please contact the address below.',
 'お問い合わせ': 'Contact',
 '2026年12月28日から使います。内容を変えるときは、このページでお知らせします。': 'Effective December 28, 2026. We will announce any changes on this page.',
}
L = {'お名前': 'Name', '会社名': 'Company', 'メールアドレス': 'Email', 'ご相談内容': 'Message', '必須': 'Required'}
def plain(s): return re.sub(r'\s+', '', re.sub(r'<[^>]+>', '', s)).strip()
TP = {re.sub(r'\s+', '', k): v for k, v in T.items()}
def tr(html):
    def rep(m):
        tag, attrs, inner = m.group(1), m.group(2), m.group(3)
        k = plain(inner)
        if k in TP: return '<%s%s>%s</%s>' % (tag, attrs, TP[k], tag)
        return m.group(0)
    for _ in range(2):
        html = re.sub(r'<(p|h1|h2|h3|h4|a|button|span|text|dt|dd|figcaption)(\s[^>]*)?>((?:(?!<(?:p|h1|h2|h3|div|section|svg)\b).)*?)</\1>', lambda m: rep(m) if m.group(2) is not None or True else m.group(0), html, flags=re.S)
    for k, v in L.items(): html = html.replace('>' + k + '<', '>' + v + '<')
    html = re.sub(r'<p class="r-note form-policy">.*?</p>', '<p class="r-note form-policy">We handle what you send in line with our <a href="privacy.html">Privacy Policy</a>.</p>', html, flags=re.S)
    html = re.sub(r'(<p class="r-note mail">).*?(<a class="js-mail")', r'\1We reply within 5 business days. You can also email us at \2', html, flags=re.S)
    html = re.sub(r'alt="([^"]+)"', lambda m: 'alt="%s"' % T.get(m.group(1), m.group(1)), html)
    html = re.sub(r'aria-label="([^"]+)"', lambda m: 'aria-label="%s"' % T.get(m.group(1), m.group(1)), html)
    return html
def build(name, title, desc):
    src = (root / name).read_text(encoding='utf-8')
    keep = ''
    if '<!-- CASE STUDY -->' in src:
        a = src.index('<!-- CASE STUDY -->'); b = src.index('<!-- MORE WORKS -->')
        keep = src[a:b]; src = src[:a] + '@@CASE@@' + src[b:]
    head, body = src.split('</head>', 1)
    body = tr(body).replace('@@CASE@@', keep)
    head = head.replace('<html lang="ja">', '<html lang="en">')
    head = re.sub(r'<title>.*?</title>', '<title>%s</title>' % title, head)
    head = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*"', r'\1%s"' % desc, head)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*"', r'\1%s"' % title, head)
    head = head.replace('content="ja_JP"', 'content="en_US"')
    page = '' if name == 'index.html' else name
    head = re.sub(r'(<link rel="canonical" href="|<meta property="og:url" content=")https://motif-tokyo\.com/' + re.escape(page) + r'"', r'\1https://motif-tokyo.com/en/' + page + '"', head)
    out = head + '</head>' + body
    out = re.sub(r'(?<![/\w.])assets/', '/assets/', out)
    out = out.replace('href="./"', 'href="/en/"').replace('href="contact.html"', 'href="/en/contact.html"').replace('href="privacy.html"', 'href="/en/privacy.html"')
    out = re.sub(r'\n\s*<a class="(?:r-h )?lang" href="/en/[^"]*" hreflang="en" lang="en">EN</a>', '', out)
    out = out.replace('<a href="/en/contact.html">CONTACT</a>\n    </nav>', '<a href="/en/contact.html">CONTACT</a>\n      <a class="lang" href="/' + page + '" hreflang="ja" lang="ja">JP</a>\n    </nav>')
    out = re.sub(r'<p class="r-note menu-lang">.*?</p>', '<p class="r-note menu-lang"><a href="/' + page + '" hreflang="ja" lang="ja">JP</a><span>EN</span></p>', out, flags=re.S)
    out = re.sub(r'<a class="foot-lang" href="[^"]*" hreflang="en" lang="en">English</a>', '<a class="foot-lang" href="/' + page + '" hreflang="ja" lang="ja">日本語</a>', out)
    (root / 'en').mkdir(exist_ok=True)
    (root / 'en' / name).write_text(out, encoding='utf-8')
    print('en/' + name)
build('index.html', 'MOTIF | A creative team in Paris and Tokyo', 'MOTIF is a creative team based in Paris and Tokyo. What your brand takes for granted, made the reason people turn around.')
build('contact.html', 'Contact | MOTIF', 'Contact MOTIF. Your brief doesn’t need to be final.')
build('privacy.html', 'Privacy Policy | MOTIF', 'How MOTIF handles the information this site receives.')
