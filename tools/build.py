#!/usr/bin/env python3
"""tools/source.html → 웹앱 index.html 로 바꿉니다.
(source.html 은 아티팩트에서 시작했지만 사진 여러 장 기능이 들어가 웹앱 전용이 되었어요.
 화면을 고칠 때는 이 파일을 고친 뒤 build.py 를 실행하세요.)

사용법: python3 tools/build.py [아티팩트.html]
  - 인자를 주면 그 파일을 tools/source.html 로 복사한 뒤 변환합니다.
  - 소식 게시판 저장 방식을 claude.ai 전용 → Supabase 로 바꾸고, 웹앱(PWA) 태그를 넣습니다.
"""
import hashlib, pathlib, re, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / 'tools' / 'source.html'
if len(sys.argv) > 1:
    shutil.copyfile(sys.argv[1], SRC)
s = SRC.read_text(encoding='utf-8')

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'바꿀 곳을 찾지 못했습니다({n}회): {old[:70]}')
    s = s.replace(old, new)

def cut(start, end_marker):
    """start 부터 end_marker 끝까지 잘라내고 그 자리를 돌려줍니다."""
    global s
    a = s.index(start); b = s.index(end_marker, a) + len(end_marker)
    s = s[:a] + '\0' + s[b:]

# 1) head: 검색·공유·웹앱 태그
s = re.sub(r'<meta name="claude:search"[^>]*>\n?', '', s)
HEAD = '''<meta name="description" content="인천 스쿠버다이빙 교육센터 유에스오코리아(USO KOREA). SDI·TDI 공식 교육과정으로 체험 다이빙부터 오픈워터, 어드밴스드, 레스큐, 마스터 스쿠버 다이버, 스페셜티, 테크니컬 다이빙까지 쉽고 재밌고 자신있게 배워요.">
<meta property="og:type" content="website">
<meta property="og:title" content="유에스오코리아 · 인천 스쿠버다이빙 교육센터">
<meta property="og:description" content="쉽고, 재밌고, 자신있게 배우는 스쿠버다이빙 · SDI·TDI 교육과정">
<meta property="og:image" content="icons/icon-512.png">
<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" content="#ffffff">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="유에스오코리아">
<link rel="apple-touch-icon" href="icons/icon-180.png">
<link rel="icon" type="image/png" href="icons/icon-192.png">
<script type="application/ld+json">{"@context":"https://schema.org","@type":"SportsActivityLocation","name":"유에스오코리아 (USO KOREA)","description":"인천 스쿠버다이빙 교육센터 · SDI·TDI 교육과정","url":"https://scientificdivingkorea.github.io/usokorea-home/","logo":"https://scientificdivingkorea.github.io/usokorea-home/icons/icon-512.png","telephone":"+82-70-4239-5236","address":{"@type":"PostalAddress","streetAddress":"소래역서로2번길 23, 102호","addressLocality":"남동구","addressRegion":"인천광역시","addressCountry":"KR"},"sameAs":["https://www.instagram.com/uso_korea/","https://blog.naver.com/usokoea","https://pf.kakao.com/_GeGgG"]}</script>
'''
rep('<title>유에스오코리아 홈페이지</title>\n', '<title>유에스오코리아 · 인천 스쿠버다이빙 교육센터 (SDI·TDI)</title>\n' + HEAD)

# 2) claude.ai 전용 코드 빼기
s = re.sub(r'<script type="module">const h=self\.claude\?\.hot.*?</script>\n?', '', s, flags=re.S)
s = re.sub(r'addEventListener\("claude:export".*?\n', '', s)

# 3) 소식 저장소: claude db → Supabase
cut('(async()=>{\n  const cl=window.claude;', '\n})();\n')
s = s.replace('\0', (ROOT / 'tools' / 'notices_data.js').read_text(encoding='utf-8'))
rep('let posts=[],ncat="all",ni=0,isAdmin=false,ndb=null,nassets=null,loaded=false,loadErr="";',
    'let posts=[],ncat="all",ni=0,isAdmin=false,loaded=false,loadErr="";const NSTORE={ready:false};')
rep('if(!ndb){m.textContent=', 'if(!NSTORE.ready){m.textContent=')
rep('if(!cur||!ndb)return;', 'if(!cur||!NSTORE.ready)return;')
rep('await ndb.doc("notices/"+cur.id).delete();', 'await NSTORE.remove(cur.id);')
rep('for(const m of [nm,nv,ne,nc])m.addEventListener', 'for(const m of document.querySelectorAll(".modal"))m.addEventListener')
rep('for(const m of [nc,ne,nv,nm])if(m.classList.contains("open"))', 'for(const m of [...document.querySelectorAll(".modal")].reverse())if(m.classList.contains("open"))')
rep('''isAdmin?"오른쪽 위 '새 글 쓰기'로 첫 글을 올려보세요.":''', '''isAdmin?"'새 글 쓰기'로 첫 글을 올려보세요.":''')

# 4) 관리자 로그인 화면·버튼
rep('<button class="btn c nadmin" id="nNew" hidden>새 글 쓰기</button>',
    '<span class="nadmin"><span id="nOutMsg" class="nout-msg"></span><button class="btn c" id="nNew" hidden>새 글 쓰기</button><button class="btn o2" id="nOut" hidden>로그아웃</button></span>')
LOGIN = '''<div class="modal" id="nlogin" role="dialog" aria-modal="true" aria-labelledby="lHead">
  <form class="mbox small" id="lForm"><button class="x" type="button" data-mclose aria-label="닫기">×</button>
    <h3 id="lHead">관리자 로그인</h3>
    <div class="egrid" style="grid-template-columns:minmax(0,1fr)">
      <label>이메일 (아이디)<input id="lEmail" name="username" type="email" autocomplete="username" required></label>
      <label>비밀번호<input id="lPw" name="password" type="password" autocomplete="current-password" required></label>
      <label class="chk"><input type="checkbox" id="lSave">아이디 저장</label>
    </div>
    <p class="lnote">비밀번호는 브라우저가 "비밀번호 저장"을 물어볼 때 <b>저장</b>을 누르면 다음부터 자동으로 채워져요. 로그인하면 로그아웃할 때까지 이 기기에서는 로그인 상태가 유지돼요.</p>
    <p class="emsg" id="lMsg" role="status"></p>
    <div class="eact"><button class="btn c" type="submit" id="lBtn">로그인</button></div>
  </form>
</div>
'''
rep('<div class="modal" id="nconfirm"', LOGIN + '<div class="modal" id="nconfirm"')
rep('<a href="https://www.instagram.com/uso_korea/" rel="noopener">인스타그램</a>',
    '<a href="https://www.instagram.com/uso_korea/" rel="noopener">인스타그램</a><a href="#admin" id="aLink">관리자 로그인</a>')
rep('.nadmin{margin-left:auto}', '.nadmin{margin-left:auto;display:flex;flex-wrap:wrap;align-items:center;gap:8px}.nout-msg{font-size:13px;color:#c0331a}.lnote{margin-top:12px;font-size:13px;color:var(--sub);line-height:1.6}')

# 4-1) 자주 묻는 질문 → 검색엔진용 FAQ 구조화 데이터
import json as _json
_m = re.search(r'const faq=\[(.*?)\n\];', s, flags=re.S)
if _m:
    _qa = re.findall(r'\["([^"]+)","([^"]+)"\]', _m.group(1))
    _ld = {"@context": "https://schema.org", "@type": "FAQPage",
           "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in _qa]}
    s = s.replace('</head>', '<script type="application/ld+json">' + _json.dumps(_ld, ensure_ascii=False).replace('<', '\\u003c') + '</script>\n</head>', 1)

# 5) 스크립트 파일: 설정·Supabase·웹앱
i = s.index('const NCATS'); j = s.rfind('<script>', 0, i)
s = s[:j] + '<script src="config.js"></script>\n<script src="vendor/supabase.js"></script>\n' + s[j:]
k = s.lower().rfind('</body>')
s = s[:k] + '<script>if("serviceWorker"in navigator&&location.protocol==="https:")navigator.serviceWorker.register("sw.js",{updateViaCache:"none"}).catch(()=>{});</script>\n' + s[k:]
if 'claude' in s.replace('Claude Code', ''):
    print('주의: claude 관련 코드가 남아 있어요')

(ROOT / 'index.html').write_text(s, encoding='utf-8')
h = hashlib.sha256()
for n in ['index.html', 'config.js', 'manifest.webmanifest']:
    h.update((ROOT / n).read_bytes())
sw = ROOT / 'sw.js'
sw.write_text(re.sub(r"const VERSION = '[^']*';", f"const VERSION = '{h.hexdigest()[:10]}';", sw.read_text(encoding='utf-8')), encoding='utf-8')
print('완료: index.html, sw.js')
