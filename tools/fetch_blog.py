#!/usr/bin/env python3
"""네이버 블로그 RSS → blog.json (홈페이지 '블로그 이야기' 칸에 보여줄 최신 글)

GitHub Actions(.github/workflows/blog.yml)가 1시간마다 실행합니다.
직접 실행: python3 tools/fetch_blog.py
"""
import html, json, pathlib, re, sys, urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

BLOG_ID = 'usokoea'
RSS = f'https://rss.blog.naver.com/{BLOG_ID}.xml'
OUT = pathlib.Path(__file__).resolve().parent.parent / 'blog.json'
MAX = 12
EXCLUDE = {'씨슐랭', '리뷰', '여행'}  # 홈페이지에 보이지 않을 블로그 카테고리 (다이빙과 관계없는 글)
EXCLUDE_TITLE = ('마이 블로그 리포트',)  # 제목에 이 말이 들어간 글도 빼요 (네이버 자동 글)

def text(s):
    s = re.sub(r'<[^>]+>', ' ', s or '')
    return re.sub(r'\s+', ' ', html.unescape(s)).strip()

def plain(s):
    return re.sub(r'\s+', ' ', html.unescape(s or '')).strip()

def https(u):
    u = html.unescape(u or '').strip()
    if u.startswith('http://'):
        u = 'https://' + u[7:]
    return u if u.startswith('https://') else ''

req = urllib.request.Request(RSS, headers={'User-Agent': 'Mozilla/5.0 (compatible; uso-homepage-blog/1.0)'})
try:
    raw = urllib.request.urlopen(req, timeout=30).read()
    root = ET.fromstring(raw)
except Exception as e:
    sys.exit(f'RSS를 가져오지 못했습니다: {e}')

posts = []
for it in root.iter('item'):
    title = plain(it.findtext('title'))
    link = https(it.findtext('link'))
    if not title or not link.startswith('https://blog.naver.com/'):
        continue
    link = re.sub(r'\?.*$', '', link)
    if plain(it.findtext('category')) in EXCLUDE:
        continue
    if any(w in plain(it.findtext('title')) for w in EXCLUDE_TITLE):
        continue
    desc = it.findtext('description') or ''
    m = re.search(r'<img[^>]+src=["\']([^"\']+)', desc, flags=re.I)
    try:
        date = parsedate_to_datetime(it.findtext('pubDate')).strftime('%Y-%m-%d')
    except Exception:
        date = ''
    summary = text(desc)
    posts.append({
        'title': title[:120],
        'link': link,
        'img': https(m.group(1)) if m else '',
        'summary': (summary[:140] + '…') if len(summary) > 140 else summary,
        'category': plain(it.findtext('category'))[:30],
        'date': date,
    })
    if len(posts) >= MAX:
        break

data = {'blog': f'https://blog.naver.com/{BLOG_ID}', 'posts': posts}
new = json.dumps(data, ensure_ascii=False, indent=1) + '\n'
if OUT.exists() and OUT.read_text(encoding='utf-8') == new:
    print(f'바뀐 글 없음 ({len(posts)}개)')
else:
    OUT.write_text(new, encoding='utf-8')
    print(f'blog.json 저장: 글 {len(posts)}개')
