-- USO 소식 > 교육 소식: 오픈워터 주말반·자유일정반 글 올리기 (한 번만 실행)
-- 사진은 홈페이지 안(img/ow/)에 있는 카드뉴스를 씁니다. 이미 있는 평일반 글은 그대로 둡니다.
insert into public.notices (cat, title, sub, body, date, link, pinned, img_paths, img_path)
values
('edu', '오픈워터 주말반 모집', '매월 1·3주 주말반 개강 · 오전/오후 · 55만 원',
'인천 스쿠버다이빙 오픈워터 주말반을 모집합니다.

- 개강: 매월 1·3주 주말
- 수업: 토요일 수영장 2회(오전+오후), 일요일 수영장 2회(오전+오후), 토·일 중 수영장 1회(오전), 해양실습
- 교육 장소: LNG 송도 잠수풀, 시흥 파라다이브, 문학 박태환 수영장 잠수풀(3월부터)
- 교육비: 550,000원
- 친구와 함께 신청하면 2명 5%, 3명 10% 할인 + 장비 렌탈 무료

평일 연차나 쓰실 필요 없이 주말에 집중해서 배울 수 있어요. 카드뉴스를 옆으로 넘겨 자세한 내용을 확인하세요.',
'2027-01-01', '', true,
array['site:img/ow/we-1.webp','site:img/ow/we-2.webp','site:img/ow/we-3.webp','site:img/ow/we-4.webp','site:img/ow/we-5.webp','site:img/ow/we-6.webp'],
'site:img/ow/we-1.webp'),
('edu', '오픈워터 자유일정반 모집', '원하는 날 하루 1회 수업 · 일정 상담 · 60만 원',
'일정 때문에 미루셨나요? 이제 수업이 내 일정에 맞춥니다.

- 수업: 원하는 날 하루 1회, 수영장 1~5회차 후 해양실습
- 일정: 1타 강사와 날짜·시간을 직접 상의해서 정해요
- 교육 장소: LNG 송도 잠수풀, 시흥 파라다이브, 문학 박태환 수영장 잠수풀(3월부터)
- 교육비: 600,000원
- 친구와 함께 신청하면 2명 5%, 3명 10% 할인 + 장비 렌탈 무료

바쁜 직장인, 교대 근무자에게 맞춘 반이에요. 카드뉴스를 옆으로 넘겨 자세한 내용을 확인하세요.',
'2027-01-01', '', true,
array['site:img/ow/fr-1.webp','site:img/ow/fr-2.webp','site:img/ow/fr-3.webp','site:img/ow/fr-4.webp','site:img/ow/fr-5.webp','site:img/ow/fr-6.webp'],
'site:img/ow/fr-1.webp');

-- 이미 올린 평일반 글의 사진을 수정된 카드뉴스(교육 장소 이름 수정)로 바꾸기
update public.notices
set img_paths = array['site:img/ow/wd-1.webp','site:img/ow/wd-2.webp','site:img/ow/wd-3.webp','site:img/ow/wd-4.webp','site:img/ow/wd-5.webp','site:img/ow/wd-6.webp'],
    img_path = 'site:img/ow/wd-1.webp'
where id = '3c9af2f6-8662-4536-9363-8be61ab5c09c';
