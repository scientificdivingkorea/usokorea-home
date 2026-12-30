# 유에스오코리아 홈페이지 (웹앱)

인천 스쿠버다이빙 교육센터 유에스오코리아(USO KOREA) 홈페이지입니다.
휴대폰 홈 화면에 설치해서 앱처럼 쓸 수 있고, 인터넷이 끊겨도 마지막으로 본 화면이 열립니다.

## 파일
- `index.html`: 홈페이지 본문 (`tools/build.py`로 만듭니다)
- `config.js`: Supabase 주소와 공개 키
- `manifest.webmanifest`, `icons/`, `sw.js`: 홈 화면 설치, 오프라인 실행
- `supabase/setup.sql`: 소식 게시판 데이터베이스 설정
- `vendor/supabase.js`: Supabase 라이브러리 (@supabase/supabase-js 2.121.0, MIT)

## 처음 한 번: 소식 게시판 준비 (Supabase, 무료)
1. https://supabase.com 에서 가입하고 **New project**를 만듭니다. 지역은 Northeast Asia (Seoul)을 고르세요.
2. **SQL Editor**에 `supabase/setup.sql` 내용을 붙여넣고 **Run**을 누릅니다.
3. **Authentication → Sign In / Providers**에서 **Allow new users to sign up**을 끕니다. 아무나 가입하지 못하게 막는 설정입니다.
4. **Authentication → Users → Add user**에서 관리자 이메일과 비밀번호로 계정을 만듭니다.
5. `setup.sql` 맨 아래 줄에 그 이메일을 넣고, 맨 앞 `--`를 지운 뒤 다시 **Run**을 누릅니다.
6. **Project Settings → API**에서 Project URL과 anon(public) 키를 복사해 `config.js`에 넣습니다.

## 관리자 글쓰기
홈페이지 맨 아래 **관리자 로그인**을 누르거나 주소 끝에 `#admin`을 붙여 엽니다. 로그인하면
USO 소식 옆에 **새 글 쓰기**가 보이고, 글을 열면 **수정·삭제** 버튼이 나옵니다.

## 화면을 고친 뒤 반영하기
`index.html`을 직접 고치지 말고 `tools/source.html`을 고친 뒤 아래를 실행합니다.
```
python3 tools/build.py
```
(source.html 은 Claude 아티팩트에서 시작했지만, 사진 여러 장 기능이 들어가면서 웹앱 전용이 되었어요.)
