-- 유에스오코리아 소식 게시판 설정
-- Supabase → SQL Editor 에 통째로 붙여넣고 Run 을 누르세요. (여러 번 실행해도 안전해요)

-- 1) 관리자 목록
create table if not exists public.admins (
  user_id uuid primary key references auth.users(id) on delete cascade
);
alter table public.admins enable row level security;  -- 정책이 없으므로 홈페이지에서는 읽거나 쓸 수 없어요

create or replace function public.is_admin() returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from public.admins where user_id = auth.uid());
$$;
grant execute on function public.is_admin() to anon, authenticated;

-- 2) 소식 글
create table if not exists public.notices (
  id uuid primary key default gen_random_uuid(),
  cat text not null check (cat in ('edu','tour','gear')),
  title text not null check (char_length(title) between 1 and 60),
  sub text default '' check (char_length(sub) <= 80),
  body text default '' check (char_length(body) <= 5000),
  date date not null default current_date,
  link text default '' check (link = '' or link like 'https://%'),
  pinned boolean not null default false,
  img_path text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
alter table public.notices enable row level security;

-- 사진 여러 장 (최대 10장, 첫 번째가 대표 사진)
alter table public.notices add column if not exists img_paths text[] not null default '{}';
alter table public.notices drop constraint if exists notices_img_paths_max;
alter table public.notices add constraint notices_img_paths_max check (cardinality(img_paths) <= 10);

-- 새 Supabase 프로젝트는 표 권한을 자동으로 주지 않아요. 아래 권한 + 정책(RLS)이 함께 있어야 동작해요.
grant usage on schema public to anon, authenticated;
grant select on public.notices to anon, authenticated;
grant insert, update, delete on public.notices to authenticated;

drop policy if exists "누구나 읽기" on public.notices;
create policy "누구나 읽기" on public.notices for select using (true);
drop policy if exists "관리자 쓰기" on public.notices;
create policy "관리자 쓰기" on public.notices for insert to authenticated with check (public.is_admin());
drop policy if exists "관리자 수정" on public.notices;
create policy "관리자 수정" on public.notices for update to authenticated using (public.is_admin()) with check (public.is_admin());
drop policy if exists "관리자 삭제" on public.notices;
create policy "관리자 삭제" on public.notices for delete to authenticated using (public.is_admin());

-- 3) 소식 이미지 저장소 (누구나 보기, 관리자만 올리기)
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('notice-images', 'notice-images', true, 5242880, array['image/jpeg','image/png','image/webp'])
on conflict (id) do update set public = true, file_size_limit = 5242880;

drop policy if exists "관리자 이미지 올리기" on storage.objects;
create policy "관리자 이미지 올리기" on storage.objects for insert to authenticated
  with check (bucket_id = 'notice-images' and public.is_admin());
drop policy if exists "관리자 이미지 지우기" on storage.objects;
create policy "관리자 이미지 지우기" on storage.objects for delete to authenticated
  using (bucket_id = 'notice-images' and public.is_admin());

-- 4) 관리자 등록: Authentication → Users 에서 관리자 계정을 만든 뒤,
--    아래 줄의 이메일을 바꾸고 맨 앞 -- 를 지워 한 번 더 실행하세요.
-- insert into public.admins (user_id) select id from auth.users where email = '관리자이메일@example.com' on conflict do nothing;
