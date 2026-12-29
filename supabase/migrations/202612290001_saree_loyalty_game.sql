-- 480: لعبة الولاء «كرنفال سريع» — جداول جديدة بس (نقاط العملاء + الكوبونات).
-- إضافي بالكامل: مفيش أي حذف أو تعديل على أي جدول موجود.
-- 1 نقطة لكل 10 ج.م من قيمة الطلب (بدون التوصيل)، تُحسب لما الطلب يوصل «delivered».
-- الكوبون: 100 نقطة = كوبون 10 ج.م، صالح 7 أيام، كوبون واحد في الأسبوع للعميل.

-- 1) سجل نقاط العميل (دفتر حركات: لفة العجلة، نقاط طلب، استبدال، تعديل يدوي)
create table if not exists public.saree_loyalty_points (
  id uuid primary key default gen_random_uuid(),
  customer_id uuid not null references auth.users(id) on delete cascade,
  kind text not null check (kind in ('spin', 'order', 'redeem', 'adjust')),
  points integer not null default 0,
  prize_kind text check (prize_kind in ('points', 'amount', 'percent')),
  prize_value numeric(10, 2),
  segment integer,
  order_id uuid,
  coupon_id uuid,
  created_at timestamptz not null default now()
);

create index if not exists saree_loyalty_points_customer_idx
  on public.saree_loyalty_points (customer_id, created_at desc);

-- لفة واحدة في اليوم (بتوقيت القاهرة)
create unique index if not exists saree_loyalty_points_spin_day_idx
  on public.saree_loyalty_points (customer_id, ((created_at at time zone 'Africa/Cairo')::date))
  where kind = 'spin';

-- نقاط الطلب مرة واحدة بس لكل طلب
create unique index if not exists saree_loyalty_points_order_idx
  on public.saree_loyalty_points (customer_id, order_id)
  where kind = 'order';

-- 2) كوبونات اللعبة
create table if not exists public.saree_loyalty_coupons (
  id uuid primary key default gen_random_uuid(),
  customer_id uuid not null references auth.users(id) on delete cascade,
  code text not null unique,
  kind text not null check (kind in ('amount', 'percent')),
  value numeric(10, 2) not null check (value > 0),
  min_order numeric(10, 2) not null default 100,
  source text not null check (source in ('points', 'wheel')),
  status text not null default 'active' check (status in ('active', 'used', 'expired')),
  issued_at timestamptz not null default now(),
  expires_at timestamptz not null default (now() + interval '7 days'),
  used_at timestamptz,
  used_order_id uuid
);

create index if not exists saree_loyalty_coupons_customer_idx
  on public.saree_loyalty_coupons (customer_id, status, issued_at desc);

alter table public.saree_loyalty_points enable row level security;
alter table public.saree_loyalty_coupons enable row level security;

drop policy if exists saree_loyalty_points_own_read on public.saree_loyalty_points;
create policy saree_loyalty_points_own_read on public.saree_loyalty_points
  for select to authenticated using (customer_id = auth.uid());

drop policy if exists saree_loyalty_coupons_own_read on public.saree_loyalty_coupons;
create policy saree_loyalty_coupons_own_read on public.saree_loyalty_coupons
  for select to authenticated using (customer_id = auth.uid());

-- 3) حساب نقاط الطلبات اللي وصلت (idempotent، بيتنادى مع أي فتح للعبة)
create or replace function public.saree_loyalty_sync_orders()
returns integer
language plpgsql
security definer
set search_path to 'public'
as $function$
declare
  uid uuid := auth.uid();
  added integer := 0;
  r record;
  pts integer;
begin
  if uid is null then return 0; end if;
  for r in
    select o.id, coalesce(o.subtotal, 0) as subtotal
      from public.orders o
     where o.customer_id = uid
       and o.status::text = 'delivered'
       and coalesce(o.subtotal, 0) >= 10
       and not exists (
         select 1 from public.saree_loyalty_points p
          where p.customer_id = uid and p.kind = 'order' and p.order_id = o.id
       )
     order by o.created_at
  loop
    pts := floor(r.subtotal / 10)::integer;
    if pts > 0 then
      begin
        insert into public.saree_loyalty_points (customer_id, kind, points, order_id)
        values (uid, 'order', pts, r.id);
        added := added + pts;
      exception when unique_violation then null;
      end;
    end if;
  end loop;
  return added;
end
$function$;

-- 4) حالة اللعبة للعميل الحالي
create or replace function public.saree_loyalty_state()
returns jsonb
language plpgsql
security definer
set search_path to 'public'
as $function$
declare
  uid uuid := auth.uid();
  bal integer := 0;
  spun boolean := false;
  act record;
  wk timestamptz;
  free_at timestamptz;
begin
  if uid is null then
    return jsonb_build_object('ok', false, 'signed_in', false);
  end if;
  perform public.saree_loyalty_sync_orders();
  select coalesce(sum(points), 0) into bal
    from public.saree_loyalty_points where customer_id = uid;
  select exists (
    select 1 from public.saree_loyalty_points
     where customer_id = uid and kind = 'spin'
       and (created_at at time zone 'Africa/Cairo')::date = (now() at time zone 'Africa/Cairo')::date
  ) into spun;
  select * into act
    from public.saree_loyalty_coupons
   where customer_id = uid and status = 'active' and expires_at > now()
   order by issued_at desc limit 1;
  select max(issued_at) into wk
    from public.saree_loyalty_coupons where customer_id = uid;
  if wk is not null and wk > now() - interval '7 days' then
    free_at := wk + interval '7 days';
  else
    free_at := null;
  end if;
  return jsonb_build_object(
    'ok', true,
    'signed_in', true,
    'points', bal,
    'spinned_today', spun,
    'week_used', free_at is not null,
    'week_free_at', free_at,
    'coupon', case when act.id is null then null else jsonb_build_object(
      'code', act.code, 'kind', act.kind, 'value', act.value, 'min_order', act.min_order,
      'expires_at', act.expires_at, 'source', act.source) end,
    'coupons', coalesce((
      select jsonb_agg(jsonb_build_object(
        'code', c.code, 'kind', c.kind, 'value', c.value, 'min_order', c.min_order,
        'expires_at', c.expires_at, 'status', c.status, 'source', c.source) order by c.issued_at desc)
        from public.saree_loyalty_coupons c
       where c.customer_id = uid and c.issued_at > now() - interval '60 days'
    ), '[]'::jsonb)
  );
end
$function$;

-- 5) لفة العجلة اليومية (السيرفر هو اللي بيحدد الجايزة)
-- قطاعات العجلة بالترتيب (8): 0=10 نقاط، 1=30 ج.م، 2=خصم 10%، 3=10 ج.م،
-- 4=5 نقاط، 5=25 ج.م، 6=20 ج.م، 7=10 نقاط
create or replace function public.saree_loyalty_spin()
returns jsonb
language plpgsql
security definer
set search_path to 'public'
as $function$
declare
  uid uuid := auth.uid();
  pick integer;
  seg integer;
  pk text;
  pv numeric;
  pts integer := 0;
  wk timestamptz;
  code text;
  cid uuid;
  exp_at timestamptz;
begin
  if uid is null then return jsonb_build_object('ok', false, 'message', 'سجّل الدخول الأول'); end if;
  if exists (
    select 1 from public.saree_loyalty_points
     where customer_id = uid and kind = 'spin'
       and (created_at at time zone 'Africa/Cairo')::date = (now() at time zone 'Africa/Cairo')::date
  ) then
    return jsonb_build_object('ok', false, 'already', true, 'message', 'لفة النهاردة خلصت — استناك بكرة');
  end if;

  -- وزن كل قطاع من 1000
  pick := floor(random() * 1000)::integer;
  seg := case
    when pick < 220 then 0   -- 10 نقاط
    when pick < 420 then 4   -- 5 نقاط
    when pick < 560 then 7   -- 10 نقاط
    when pick < 700 then 3   -- 10 ج.م
    when pick < 810 then 6   -- 20 ج.م
    when pick < 890 then 5   -- 25 ج.م
    when pick < 955 then 2   -- خصم 10%
    else 1                   -- 30 ج.م
  end;

  pk := case when seg in (0, 4, 7) then 'points' when seg = 2 then 'percent' else 'amount' end;
  pv := case seg
    when 0 then 10 when 4 then 5 when 7 then 10
    when 1 then 30 when 3 then 10 when 5 then 25 when 6 then 20 when 2 then 10 end;
  if pk = 'points' then pts := pv::integer; end if;

  select max(issued_at) into wk from public.saree_loyalty_coupons where customer_id = uid;
  -- كوبون واحد في الأسبوع: لو الكوبون اتاخد الأسبوع ده، الجايزة تتحوّل نقاط
  if pk <> 'points' and wk is not null and wk > now() - interval '7 days' then
    seg := case when random() < 0.5 then 0 else 4 end;
    pk := 'points';
    pts := case seg when 0 then 10 else 5 end;
    pv := pts;
  end if;

  if pk = 'points' then
    insert into public.saree_loyalty_points (customer_id, kind, points, prize_kind, prize_value, segment)
    values (uid, 'spin', pts, pk, pv, seg);
    return jsonb_build_object('ok', true, 'segment', seg, 'prize_kind', 'points', 'prize_value', pts, 'points', pts, 'coupon', null);
  end if;

  code := 'SAREE' || lpad((floor(random() * 900000) + 100000)::text, 6, '0');
  exp_at := now() + interval '7 days';
  insert into public.saree_loyalty_coupons (customer_id, code, kind, value, min_order, source, expires_at)
  values (uid, code, pk, pv, 100, 'wheel', exp_at)
  returning id into cid;
  insert into public.saree_loyalty_points (customer_id, kind, points, prize_kind, prize_value, segment, coupon_id)
  values (uid, 'spin', 0, pk, pv, seg, cid);
  return jsonb_build_object('ok', true, 'segment', seg, 'prize_kind', pk, 'prize_value', pv, 'points', 0,
    'coupon', jsonb_build_object('code', code, 'kind', pk, 'value', pv, 'min_order', 100, 'expires_at', exp_at, 'source', 'wheel'));
exception when unique_violation then
  return jsonb_build_object('ok', false, 'already', true, 'message', 'لفة النهاردة خلصت — استناك بكرة');
end
$function$;

-- 6) استبدال 100 نقطة بكوبون 10 ج.م (كوبون واحد في الأسبوع)
create or replace function public.saree_loyalty_redeem()
returns jsonb
language plpgsql
security definer
set search_path to 'public'
as $function$
declare
  uid uuid := auth.uid();
  bal integer := 0;
  wk timestamptz;
  code text;
  cid uuid;
  exp_at timestamptz;
begin
  if uid is null then return jsonb_build_object('ok', false, 'message', 'سجّل الدخول الأول'); end if;
  perform public.saree_loyalty_sync_orders();
  perform 1 from public.saree_loyalty_points where customer_id = uid for update;
  select coalesce(sum(points), 0) into bal from public.saree_loyalty_points where customer_id = uid;
  if bal < 100 then
    return jsonb_build_object('ok', false, 'message', 'محتاج 100 نقطة على الأقل');
  end if;
  select max(issued_at) into wk from public.saree_loyalty_coupons where customer_id = uid;
  if wk is not null and wk > now() - interval '7 days' then
    return jsonb_build_object('ok', false, 'week_used', true, 'week_free_at', wk + interval '7 days',
      'message', 'كوبونك الأسبوعي لسه شغال');
  end if;
  code := 'SAREE' || lpad((floor(random() * 900000) + 100000)::text, 6, '0');
  exp_at := now() + interval '7 days';
  insert into public.saree_loyalty_coupons (customer_id, code, kind, value, min_order, source, expires_at)
  values (uid, code, 'amount', 10, 100, 'points', exp_at)
  returning id into cid;
  insert into public.saree_loyalty_points (customer_id, kind, points, coupon_id)
  values (uid, 'redeem', -100, cid);
  return jsonb_build_object('ok', true, 'balance', bal - 100,
    'coupon', jsonb_build_object('code', code, 'kind', 'amount', 'value', 10, 'min_order', 100, 'expires_at', exp_at, 'source', 'points'));
end
$function$;

-- 7) تطبيق كوبون اللعبة على طلب لسه ما اتنفذش (يتنادى بعد إنشاء الطلب زي كوبونات المتجر)
create or replace function public.saree_loyalty_apply_coupon(p_order_id uuid)
returns jsonb
language plpgsql
security definer
set search_path to 'public'
as $function$
declare
  uid uuid := auth.uid();
  c record;
  o record;
  sub numeric;
  d numeric;
begin
  if uid is null then return jsonb_build_object('ok', false, 'message', 'سجّل الدخول الأول'); end if;
  select * into c from public.saree_loyalty_coupons
   where customer_id = uid and status = 'active' and expires_at > now()
   order by issued_at desc limit 1;
  if c.id is null then return jsonb_build_object('ok', false, 'message', 'مفيش كوبون شغال'); end if;
  select id, customer_id, status::text as st, total, coalesce(coupon_discount, 0) as cd into o
    from public.orders where id = p_order_id for update;
  if not found or o.customer_id is distinct from uid then
    return jsonb_build_object('ok', false, 'message', 'الطلب غير موجود');
  end if;
  if o.st <> 'pending' then return jsonb_build_object('ok', false, 'message', 'الطلب اتغيّرت حالته'); end if;
  if o.cd > 0 then return jsonb_build_object('ok', false, 'message', 'في كوبون مطبّق بالفعل'); end if;
  select coalesce(sum(line_total), 0) into sub from public.order_items where order_id = p_order_id;
  if sub < coalesce(c.min_order, 0) then
    return jsonb_build_object('ok', false, 'message', 'الكوبون بيشتغل على أوردر ' || c.min_order || ' جنيه وأكتر');
  end if;
  d := case when c.kind = 'amount' then c.value else round(sub * c.value / 100.0, 2) end;
  d := least(coalesce(d, 0), sub, coalesce(o.total, 0));
  if d <= 0 then return jsonb_build_object('ok', false, 'message', 'مفيش مبلغ يتخصم منه'); end if;
  update public.orders
     set total = total - d,
         coupon_discount = coalesce(coupon_discount, 0) + d
   where id = p_order_id;
  update public.saree_loyalty_coupons
     set status = 'used', used_at = now(), used_order_id = p_order_id
   where id = c.id;
  return jsonb_build_object('ok', true, 'discount', d, 'code', c.code, 'message', 'تم تطبيق كوبون كرنفال سريع');
end
$function$;

revoke all on function public.saree_loyalty_sync_orders() from anon;
revoke all on function public.saree_loyalty_state() from anon;
revoke all on function public.saree_loyalty_spin() from anon;
revoke all on function public.saree_loyalty_redeem() from anon;
revoke all on function public.saree_loyalty_apply_coupon(uuid) from anon;
grant execute on function public.saree_loyalty_sync_orders() to authenticated;
grant execute on function public.saree_loyalty_state() to authenticated;
grant execute on function public.saree_loyalty_spin() to authenticated;
grant execute on function public.saree_loyalty_redeem() to authenticated;
grant execute on function public.saree_loyalty_apply_coupon(uuid) to authenticated;
