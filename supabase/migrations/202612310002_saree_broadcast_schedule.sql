-- 534: (1) وجهة كل إشعار بتتكتب وقت الإنشاء  (2) جدولة الإشعارات الجماعية.
-- إضافة بس: مفيش حذف، ومفيش تغيير في أي صف موجود، ومفيش دالة موجودة بتتغيّر.

-- ─────────────── 1) توجيه الإشعارات اللي مش مربوطة بطلب ───────────────
create or replace function public.saree_notification_route()
returns trigger
language plpgsql
security definer
set search_path to 'public'
as $function$
begin
  if new.link_to is not null and btrim(new.link_to) <> '' then return new; end if;
  -- أي إشعار مربوط بطلب بيفضل يفتح الطلب زي ما هو
  if new.order_id is not null then return new; end if;
  new.link_to := case
    when coalesce(new.kind, '') = 'ticket' then 'tickets'
    when coalesce(new.kind, '') = 'errand' then 'courier_tasks'
    when new.title ilike '%صيدلي%' or new.title ilike '%روشت%' then 'rx'
    when new.title ilike '%حجز%' or new.title ilike '%عياد%' or new.title ilike '%طبيب%' or new.title ilike '%دكتور%' then 'doctors'
    when new.title in ('مفيش مكان في اليوم ده', 'انتهى طلب الحجز') then 'doctors'
    when new.title ilike '%شراكة%' or new.title ilike '%انضمام%' then 'partner'
    when new.title ilike '%شكوى%' or new.title ilike '%شكاوي%' then 'tickets'
    else null
  end;
  return new;
end;
$function$;

do $$
begin
  if not exists (select 1 from pg_trigger where tgname = 'saree_notification_route_trg') then
    create trigger saree_notification_route_trg
      before insert on public.saree_notifications
      for each row execute function public.saree_notification_route();
  end if;
end $$;

-- ─────────────── 2) خطط الإرسال المجدول ───────────────
create table if not exists public.saree_broadcast_plans (
  id uuid primary key default gen_random_uuid(),
  title text not null,
  body text not null,
  image_url text,
  link_to text,
  times text[] not null default '{}',          -- مواعيد اليوم زي {'10:00','18:30'}
  start_date date not null default current_date,
  end_date date,
  is_active boolean not null default false,
  created_by uuid references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint saree_broadcast_plans_times_max check (coalesce(array_length(times, 1), 0) <= 6)
);
alter table public.saree_broadcast_plans enable row level security;
do $$
begin
  if not exists (select 1 from pg_policies where schemaname = 'public' and tablename = 'saree_broadcast_plans' and policyname = 'saree_broadcast_plans_admin') then
    create policy saree_broadcast_plans_admin on public.saree_broadcast_plans
      for all using (public.shifa_is_admin()) with check (public.shifa_is_admin());
  end if;
end $$;

-- ─────────────── 3) سجل الإرسال: نربط الصف بالخطة والموعد (منع التكرار) ───────────────
alter table public.saree_broadcasts add column if not exists plan_id uuid;
alter table public.saree_broadcasts add column if not exists slot_at timestamptz;
create unique index if not exists saree_broadcasts_plan_slot_uniq
  on public.saree_broadcasts (plan_id, slot_at) where plan_id is not null;

-- ─────────────── 4) اللي بيبعت في الميعاد ───────────────
create or replace function public.saree_broadcast_tick()
returns int
language plpgsql
security definer
set search_path to 'public'
as $function$
declare
  v_local timestamp := (now() at time zone 'Africa/Cairo');
  v_today date := (now() at time zone 'Africa/Cairo')::date;
  v_min int := extract(hour from (now() at time zone 'Africa/Cairo'))::int * 60
             + extract(minute from (now() at time zone 'Africa/Cairo'))::int;
  p record;
  t text;
  v_t int;
  v_slot timestamptz;
  v_count int;
  v_sent int := 0;
begin
  for p in
    select * from public.saree_broadcast_plans
     where is_active
       and v_today between start_date and coalesce(end_date, start_date)
  loop
    foreach t in array p.times loop
      begin
        v_t := extract(hour from t::time)::int * 60 + extract(minute from t::time)::int;
        -- الموعد بيتبعت في أول ١٠ دقايق بعده بس، عشان خطة جديدة ما تبعتش مواعيد عدّت
        if v_t > v_min or v_t < v_min - 10 then continue; end if;
        v_slot := (v_today + t::time) at time zone 'Africa/Cairo';
        if exists (select 1 from public.saree_broadcasts b where b.plan_id = p.id and b.slot_at = v_slot) then continue; end if;
        insert into public.saree_notifications (user_id, title, body, kind, image_url, link_to)
        select pr.id, p.title, p.body, 'broadcast', p.image_url, p.link_to
          from public.profiles pr
         where pr.role = 'customer'
           and coalesce(pr.notifications_enabled, true) = true;
        get diagnostics v_count = row_count;
        insert into public.saree_broadcasts (title, body, image_url, link_to, audience_count, plan_id, slot_at)
        values (p.title, p.body, p.image_url, p.link_to, v_count, p.id, v_slot);
        v_sent := v_sent + 1;
      exception when unique_violation then null;
      end;
    end loop;
  end loop;
  return v_sent;
end;
$function$;

-- ─────────────── 5) الجوب كل ٥ دقايق ───────────────
do $$
begin
  if not exists (select 1 from cron.job where jobname = 'saree-broadcast-tick') then
    perform cron.schedule('saree-broadcast-tick', '*/5 * * * *', 'select public.saree_broadcast_tick()');
  end if;
end $$;
