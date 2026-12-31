-- 532: «إشعار لكل العملاء» — إضافة بس.
-- مفيش حذف، ومفيش أي تغيير في صف موجود. كل اللي بيعمله: جدولين جديدين،
-- عمودين جداد على saree_notifications، دالتين، وصف الكرت الافتراضي بتاع العجلة.

-- 1) الكروت المحفوظة
create table if not exists public.saree_notif_cards (
  id uuid primary key default gen_random_uuid(),
  name text not null default '',
  title text not null,
  body text not null,
  image_url text,
  link_to text,
  created_by uuid references public.profiles(id) on delete set null,
  created_at timestamptz not null default now()
);
alter table public.saree_notif_cards enable row level security;
do $$
begin
  if not exists (select 1 from pg_policies where schemaname = 'public' and tablename = 'saree_notif_cards' and policyname = 'saree_notif_cards_admin') then
    create policy saree_notif_cards_admin on public.saree_notif_cards
      for all using (public.shifa_is_admin()) with check (public.shifa_is_admin());
  end if;
end $$;

-- 2) سجل الإرسال
create table if not exists public.saree_broadcasts (
  id uuid primary key default gen_random_uuid(),
  title text not null,
  body text not null,
  image_url text,
  link_to text,
  audience_count int not null default 0,
  sent_by uuid references public.profiles(id) on delete set null,
  created_at timestamptz not null default now()
);
alter table public.saree_broadcasts enable row level security;
do $$
begin
  if not exists (select 1 from pg_policies where schemaname = 'public' and tablename = 'saree_broadcasts' and policyname = 'saree_broadcasts_admin') then
    create policy saree_broadcasts_admin on public.saree_broadcasts
      for all using (public.shifa_is_admin()) with check (public.shifa_is_admin());
  end if;
end $$;

-- 3) الإشعار نفسه بقى شايل صورة كرت ورابط توجيه
alter table public.saree_notifications add column if not exists image_url text;
alter table public.saree_notifications add column if not exists link_to text;

-- 4) عدد العملاء اللي هيوصلهم الإشعار
create or replace function public.saree_broadcast_audience()
returns int
language plpgsql
security definer
set search_path to 'public'
as $function$
begin
  if not public.shifa_is_admin() then
    raise exception 'not allowed';
  end if;
  return (
    select count(*)::int
      from public.profiles p
     where p.role = 'customer'
       and coalesce(p.notifications_enabled, true) = true
  );
end;
$function$;

-- 5) الإرسال: صف إشعار لكل عميل مسجّل، واللي قافل الإشعارات مستثنى، وبيرجع العدد
create or replace function public.saree_broadcast_send(
  p_title text,
  p_body text,
  p_image_url text default null,
  p_link_to text default null
)
returns jsonb
language plpgsql
security definer
set search_path to 'public'
as $function$
declare
  v_count int := 0;
  v_img text := nullif(btrim(coalesce(p_image_url, '')), '');
  v_link text := nullif(btrim(coalesce(p_link_to, '')), '');
begin
  if not public.shifa_is_admin() then
    return jsonb_build_object('ok', false, 'message', 'الإرسال للإدارة بس');
  end if;
  if coalesce(btrim(p_title), '') = '' or coalesce(btrim(p_body), '') = '' then
    return jsonb_build_object('ok', false, 'message', 'العنوان والنص مطلوبين');
  end if;
  insert into public.saree_notifications (user_id, title, body, kind, image_url, link_to)
  select p.id, btrim(p_title), btrim(p_body), 'broadcast', v_img, v_link
    from public.profiles p
   where p.role = 'customer'
     and coalesce(p.notifications_enabled, true) = true;
  get diagnostics v_count = row_count;
  insert into public.saree_broadcasts (title, body, image_url, link_to, audience_count, sent_by)
  values (btrim(p_title), btrim(p_body), v_img, v_link, v_count, auth.uid());
  return jsonb_build_object('ok', true, 'count', v_count);
end;
$function$;

grant execute on function public.saree_broadcast_audience() to authenticated;
grant execute on function public.saree_broadcast_send(text, text, text, text) to authenticated;

-- 6) الكرت الافتراضي بتاع العجلة (مرة واحدة بس)
insert into public.saree_notif_cards (name, title, body, image_url, link_to)
select 'عجلة واكسب',
       'اطلب اللي محتاجه وانت في مكانك',
       'لف العجلة واكسب جايزة النهاردة 🎁',
       'https://qfweejmqooojsedsypen.supabase.co/storage/v1/object/public/product-images/notif-cards/wheel-card.jpg',
       'carnival'
where not exists (select 1 from public.saree_notif_cards where link_to = 'carnival');
