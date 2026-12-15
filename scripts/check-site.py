"""Check the built site: required pages, redirects, head tags, links, the apply link and words that must not appear."""
import json, re, sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit, parse_qs

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / 'content/site.json').read_text(encoding='utf-8'))
BANNED = re.compile(r'\bfounders?\b|nicholas|melnichenko|philip|\bphil\b|gary|china|project 42|investor|ucdavis|fieldworks|aggiebillhelp|community|communities|\bthis\b|\bdecades\b|new company', re.I)
HIRING_OPEN = bool(CONFIG.get('hiring_open', False))
HIRING_PAGES = {'careers/index.html', 'interns/index.html', 'interns/thanks/index.html'}
CLOSED_HIRING_SITEWIDE = re.compile(
    r'\$\s*\d+(?:\.\d+)?\s*(?:(?:to|–|-)\s*\$?\d+(?:\.\d+)?\s*)?(?:per\s+hour|an\s+hour|hourly|/hr\b|/hour\b)'
    r'|\b(?:per\s+hour|hourly\s+rate|an\s+hour|stipend|salary\s+range)\b'
    r'|\bvest(?:ing|ed)?\b|\bprofit[- ]shar|\bthree-hour\b'
    r'|\b(?:we(?:[\'’]re|\s+are)|ferdant\s+is)\s+hiring\b'
    r'|(?<!\bnot\s)\b(?:currently|now)\s+hiring\b'
    r'|\b(?:we(?:[\'’]re|\s+are)|ferdant\s+is)\s+accepting\s+(?:job\s+)?applications\b'
    r'|(?<!\bnot\s)\b(?:now|currently)\s+accepting\s+(?:job\s+)?applications\b'
    r'|\bapplications?\s+(?:are|is)\s+open\b'
    r'|\bapply\s+(?:now|today|below|here)\b'
    r'|\b(?:email|send|submit)\s+(?:us\s+)?(?:your\s+)?(?:application|r[eé]sum[eé]s?|cv|cover\s+letter)\b'
    r'|\b(?:future\s+opportunities|introduce\s+yourself)\b',
    re.I,
)
CLOSED_HIRING_PAGE = re.compile(r'\$\s*\d|\bequity\b', re.I)
CLOSED_HIRING_SITEWIDE_FAIL = (
    'We are hiring interns at $25 per hour. Email your résumé.',
    'We’re hiring interns.',
    "We're hiring engineering interns.",
    'Now hiring analysts.',
    'Paid $25/hr for summer support.',
    'Email your résumé to hi@ferdant.com.',
    'We’re accepting applications for summer roles.',
    'Introduce yourself for future opportunities.',
)
CLOSED_HIRING_SITEWIDE_PASS = (
    'We seek businesses with $1 million in revenue.',
    'We acquire 100% of the equity in one independent business.',
    'No roles are open right now. Ferdant is not hiring while our search focuses directly on speaking with business owners.',
    'Ferdant is not hiring interns, analysts, operators, or search staff, and we are not accepting job applications. If we open roles later, we will post role descriptions and pay details here.',
    'Ferdant is not hiring interns or accepting applications, and the application form is closed.',
    'Active hiring and internships are closed. See hiring status for details.',
)
CLOSED_HIRING_PAGE_FAIL = (
    'Compensation is $5,000 for the summer.',
    'Selected roles include equity.',
)
PHONE = re.compile(r'\(?\b\d{3}\)?[ .-]\d{3}[ .-]\d{4}\b')
REQUIRED = ['index.html', 'what-we-do/index.html', 'owners/index.html', 'interns/index.html', 'careers/index.html', 'contact/index.html', 'privacy/index.html', 'interns/thanks/index.html', '404.html']
ANCHORS = {}
NOINDEX = ['interns/index.html', 'interns/thanks/index.html', '404.html']
FORM_PAGE = 'interns/index.html'
FORM_HIDDEN = {'subject': 'Internship application', 'from_name': CONFIG['name'] + ' interns page', 'redirect': CONFIG['url'] + '/interns/thanks/'}
HEAD = ['title', 'description', 'canonical', 'og:title', 'og:description', 'og:url', 'og:image', 'twitter:card', 'twitter:image']


class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.links, self.head, self.text, self._in = [], {}, [], None
        self.controls, self.label_for, self.label_depth, self.hidden, self.forms = [], set(), 0, {}, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'title': self._in = 'title'
        if tag == 'form': self.forms.append(a)
        if tag in ('label', 'legend'):
            self.label_depth += 1
            if a.get('for'): self.label_for.add(a['for'])
        if tag in ('input', 'textarea', 'select'):
            if a.get('type') == 'hidden': self.hidden[a.get('name')] = a.get('value', '')
            elif a.get('name') != 'botcheck': self.controls.append((a.get('name'), a.get('id'), self.label_depth > 0))
        if tag == 'meta' and a.get('content'):
            self.head[a.get('name') or a.get('property') or a.get('http-equiv')] = a['content']
        if tag == 'link' and a.get('rel') == 'canonical':
            self.head['canonical'] = a['href']; return
        if tag == 'a' and a.get('href', '').startswith('https://'):
            return
        for key in ('href', 'src'):
            if a.get(key): self.links.append(a[key])
        if a.get('srcset'):
            self.links += [part.split()[0] for part in a['srcset'].split(',')]

    def handle_endtag(self, tag):
        self._in = None
        if tag in ('label', 'legend'): self.label_depth -= 1

    def handle_data(self, data):
        if self._in == 'title': self.head['title'] = data
        self.text.append(data)


def resolves(url):
    parts = urlsplit(url)
    target = ROOT / unquote(parts.path).lstrip('/')
    page = target if target.is_file() else target / 'index.html'
    if not page.is_file(): return False
    return not parts.fragment or f'id="{parts.fragment}"' in page.read_text(encoding='utf-8')


def find_closed_hiring_violation(text, hiring_page=False):
    match = CLOSED_HIRING_SITEWIDE.search(text)
    if match: return match.group(0)
    if hiring_page:
        match = CLOSED_HIRING_PAGE.search(text)
        if match: return match.group(0)
    return None


def verify_closed_hiring_guard():
    issues = []
    for sample in CLOSED_HIRING_SITEWIDE_FAIL:
        if not find_closed_hiring_violation(sample):
            issues.append(f'closed-hiring guard missed sitewide fixture: {sample!r}')
    for sample in CLOSED_HIRING_SITEWIDE_PASS:
        found = find_closed_hiring_violation(sample)
        if found:
            issues.append(f'closed-hiring guard false-flagged {found!r} in: {sample!r}')
    for sample in CLOSED_HIRING_PAGE_FAIL:
        if not find_closed_hiring_violation(sample, hiring_page=True):
            issues.append(f'closed-hiring guard missed hiring-page fixture: {sample!r}')
    return issues


def main():
    problems = verify_closed_hiring_guard()
    for rel in REQUIRED:
        if not (ROOT / rel).is_file(): problems.append(f'missing page {rel}')
    redirects = {old.lstrip('/') + 'index.html': new for old, new in CONFIG['redirects'].items()}
    for text in (CONFIG['tagline'], CONFIG['descriptor'], CONFIG['place'], CONFIG['name']):
        if BANNED.search(text): problems.append(f'social image text contains "{BANNED.search(text).group(0)}"')
    built = [p for p in ROOT.rglob('*.html') if 'node_modules' not in p.parts]
    for path in built:
        rel = path.relative_to(ROOT).as_posix()
        source = path.read_text(encoding='utf-8')
        page = Page(); page.feed(source)
        if rel in redirects:
            refresh = page.head.get('refresh', '')
            if not refresh.endswith('url=' + redirects[rel]) or not resolves(redirects[rel]):
                problems.append(f'{rel}: redirect to {refresh!r} does not reach {redirects[rel]}')
        else:
            for key in HEAD:
                if not page.head.get(key): problems.append(f'{rel}: no {key}')
        if not page.head.get('canonical', '').startswith(CONFIG['url'] + '/'): problems.append(f'{rel}: canonical not on {CONFIG["url"]}')
        for url in page.links:
            parts = urlsplit(url)
            if parts.scheme == 'mailto':
                if parts.path != CONFIG['contact_email']: problems.append(f'{rel}: mailto to {parts.path}')
            elif parts.scheme or url.startswith('//'):
                problems.append(f'{rel}: external resource {url}')
            elif url.startswith(('/', '#')) and not resolves(url if url.startswith('/') else '/' + rel.removesuffix('index.html') + url):
                problems.append(f'{rel}: broken link {url}')
        for anchor in ANCHORS.get(rel, []):
            if f'id="{anchor}"' not in source: problems.append(f'{rel}: no #{anchor}')
        for name, cid, wrapped in page.controls:
            if not name: problems.append(f'{rel}: a form control has no name')
            if not wrapped and cid not in page.label_for: problems.append(f'{rel}: control {name} has no label')
        if rel == FORM_PAGE and HIRING_OPEN and CONFIG.get('form_access_key'):
            if [f.get('action') for f in page.forms] != ['https://api.web3forms.com/submit'] or page.forms[0].get('method', '').upper() != 'POST':
                problems.append(f'{rel}: expected one form posting to Web3Forms')
            expected = dict(FORM_HIDDEN, access_key=CONFIG['form_access_key'])
            if any(page.hidden.get(k) != v for k, v in expected.items()): problems.append(f'{rel}: hidden values {page.hidden} differ from {expected}')
            if 'name="botcheck"' not in source: problems.append(f'{rel}: no honeypot')
        elif '<form' in source:
            problems.append(f'{rel}: has a form while hiring is closed or form_access_key is empty')
        if not HIRING_OPEN and rel not in redirects:
            match = find_closed_hiring_violation(' '.join(page.text), hiring_page=rel in HIRING_PAGES)
            if match: problems.append(f'{rel}: hiring is closed but page contains "{match}"')
        if re.search(r'\{\{[a-z_]+\}\}', source):
            problems.append(f'{rel}: unexpanded template placeholder')
        if rel in NOINDEX and 'noindex' not in page.head.get('robots', ''): problems.append(f'{rel}: should be noindex')
        if BANNED.search(source): problems.append(f'{rel}: contains "{BANNED.search(source).group(0)}"')
        selects = re.findall(r'<select[^>]*name="([^"]*)"', source)
        if selects and (rel, selects) != (FORM_PAGE, ['role']): problems.append(f'{rel}: select elements {selects}; only the role field on the interns form may be one')
        if '→' in source or 'class="arrow"' in source: problems.append(f'{rel}: has an arrow')
        if PHONE.search(' '.join(page.text)) or 'tel:' in source: problems.append(f'{rel}: looks like a phone number')
    for p in problems: print(p)
    print(f'Checked {len(built)} pages: {"OK" if not problems else f"{len(problems)} problems"}')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
