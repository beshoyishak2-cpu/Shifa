-- 511: تفضيل الإشعارات في profiles + جدول طلبات حذف الحساب.
-- الحذف مش فوري: العميل بيسجّل طلب، والإدارة بتراجعه وتوافق. مفيش حذف بيانات هنا.

-- 1) تفضيل الإشعارات (مفتوح افتراضيًا)
alter table public.profiles
  add column if not exists notifications_enabled boolean not null default true;

-- 2) طلبات حذف الحساب
create table if not exists public.saree_account_deletion_requests (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  phone text,
  full_name text,
  reason text,
  status text not null default 'pending' check (status in ('pending', 'approved', 'rejected')),
  created_at timestamptz not null default now(),
  reviewed_at timestamptz,
  reviewed_by uuid,
  admin_note text
);

create index if not exists saree_account_deletion_requests_status_idx
  on public.saree_account_deletion_requests (status, created_at desc);

-- طلب واحد معلّق لكل حساب
create unique index if not exists saree_account_deletion_requests_one_pending
  on public.saree_account_deletion_requests (user_id)
  where status = 'pending';

alter table public.saree_account_deletion_requests enable row level security;

drop policy if exists "deletion request insert own" on public.saree_account_deletion_requests;
create policy "deletion request insert own"
  on public.saree_account_deletion_requests
  for insert to authenticated
  with check (user_id = auth.uid());

drop policy if exists "deletion request read own or admin" on public.saree_account_deletion_requests;
create policy "deletion request read own or admin"
  on public.saree_account_deletion_requests
  for select to authenticated
  using (user_id = auth.uid() or public.shifa_is_admin());

drop policy if exists "deletion request admin update" on public.saree_account_deletion_requests;
create policy "deletion request admin update"
  on public.saree_account_deletion_requests
  for update to authenticated
  using (public.shifa_is_admin())
  with check (public.shifa_is_admin());
