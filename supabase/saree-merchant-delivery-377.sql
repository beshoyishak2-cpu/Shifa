-- التوصيل من المتجر لو مفيش مندوب — الجزء الداتا (موافقة بشوي ٢٦ ديسمبر ٢٠٢٦)
-- الزرار مقفول افتراضيًا: merchant_delivery_fallback = '0'، وبالتالي مفيش أي تغيير في أي حساب أو شاشة.
-- كل السكربت آمن لإعادة التشغيل (idempotent) ومش بيلمس أي صف موجود.

-- ١) عمود نوع التوصيل على الطلب
alter table public.orders add column if not exists delivery_by text not null default 'courier';
do $$ begin
  if not exists (select 1 from pg_constraint where conname = 'orders_delivery_by_chk' and conrelid = 'public.orders'::regclass) then
    alter table public.orders add constraint orders_delivery_by_chk check (delivery_by in ('courier','merchant')) not valid;
    alter table public.orders validate constraint orders_delivery_by_chk;
  end if;
end $$;

-- ٢) صف الإعداد: مقفول
insert into public.saree_app_config(key, value) values ('merchant_delivery_fallback', '0'::jsonb)
on conflict (key) do nothing;

-- ٣) وسم الطلب الجديد وقت الإنشاء لما الزرار مفتوح
create or replace function public.sari3_md_tag_order() returns trigger
language plpgsql
security definer
set search_path to 'public', 'pg_temp'
as $fn$
declare v_on text;
begin
  select lower(coalesce(value::text,'0')) into v_on from public.saree_app_config where key = 'merchant_delivery_fallback';
  if v_on in ('1','true','"1"','"true"','on','yes') and coalesce(new.delivery_by,'courier') <> 'merchant' then
    new.delivery_by := 'merchant';
  end if;
  return new;
end $fn$;
drop trigger if exists sari3_md_tag_order_trg on public.orders;
create trigger sari3_md_tag_order_trg before insert on public.orders
for each row execute function public.sari3_md_tag_order();

-- ٤) حساب الفلوس: رسوم التوصيل للمتجر من غير عمولة، ومستحق المندوب صفر للطلب ده
create or replace function public.sari3_money_calc(p_kind text, p_id uuid)
 returns table(r_due numeric, r_base numeric, r_cnt integer, r_pct numeric, r_oldest timestamp with time zone)
 language plpgsql
 security definer
 set search_path to 'public', 'pg_temp'
as $function$
declare v_st timestamptz; v_mode text := 'percent'; v_val numeric := 0; v_sub numeric := 0; v_credits numeric := 0; v_deliv numeric := 0;
begin
  select coalesce((select a.settled_through from public.sari3_money_accounts a where a.kind = p_kind and a.party_id = p_id),
                  (select s.started_at from public.sari3_money_settings s where s.id)) into v_st;
  if p_kind = 'courier' then
    select coalesce(c.commission_mode, 'percent'), coalesce(c.commission_value, 0) into v_mode, v_val from public.saree_commission_settings c limit 1;
    select coalesce(sum(x.f), 0), count(*)::int, min(x.t) into r_base, r_cnt, r_oldest from (
      select o.delivery_fee f, o.updated_at t from public.orders o
       where o.courier_id = p_id and o.status::text = 'delivered' and o.updated_at > v_st
         and coalesce(o.delivery_by, 'courier') <> 'merchant'
      union all
      select e.delivery_fee, coalesce(e.updated_at, e.created_at) from public.errand_requests e
       where e.courier_id = p_id
         and lower(coalesce(e.status::text, '')) in ('delivered', 'تم التسليم', 'completed', 'done', 'مكتمل', 'تم التسليم للعميل')
         and coalesce(e.updated_at, e.created_at) > v_st) x;
    select coalesce(sum(cc.amount),0) into v_credits from public.saree_courier_credits cc where cc.courier_id = p_id and cc.created_at > v_st;
    if v_mode = 'percent' then r_pct := v_val; r_due := round(r_base * v_val / 100, 2);
    else r_pct := null; r_due := round(v_val * r_cnt, 2); end if;
    r_due := r_due - coalesce(v_credits,0);
  else
    select coalesce(m.commission_percent, 0), coalesce(m.subscription_fee, 0) into r_pct, v_sub from public.merchants m where m.id = p_id;
    r_pct := coalesce(r_pct, 0);
    select coalesce(sum(o.subtotal), 0), count(*)::int, min(o.updated_at) into r_base, r_cnt, r_oldest
      from public.orders o where o.merchant_id = p_id and o.status::text = 'delivered' and o.updated_at > v_st;
    select coalesce(sum(o.delivery_fee), 0) into v_deliv
      from public.orders o where o.merchant_id = p_id and o.status::text = 'delivered' and o.updated_at > v_st
        and coalesce(o.delivery_by, 'courier') = 'merchant';
    if coalesce(v_sub, 0) > 0 then r_pct := 0; end if;
    r_due := round(r_base * r_pct / 100, 2) + coalesce(v_deliv, 0);
  end if;
  return next;
end $function$;

-- ٥) طلب التوصيل من المتجر مايتعرضش على المناديب
create or replace function public.saree_order_offer_round(p_order_id uuid)
 returns integer
 language plpgsql
 security definer
 set search_path to 'public'
as $function$
declare
  v_order public.orders%rowtype;
  v_n int := 0;
begin
  select * into v_order from public.orders where id = p_order_id;
  if not found then return 0; end if;
  if coalesce(v_order.delivery_by, 'courier') = 'merchant' then return 0; end if;
  if v_order.status::text <> 'ready_for_pickup' or v_order.courier_id is not null then return 0; end if;

  insert into public.saree_order_offers (order_id, courier_id)
  select v_order.id, c.user_id
    from public.courier_profiles c
   where coalesce(c.is_verified,false) and coalesce(c.is_available,false)
     and not coalesce(c.locked_for_settlement,false)
     and (coalesce(trim(v_order.city),'') = '' or trim(coalesce(c.city,'')) = trim(v_order.city))
     and not exists (
       select 1 from public.saree_order_offers o
        where o.order_id = v_order.id and o.courier_id = c.user_id and o.response = 'pending'
     )
  on conflict (order_id, courier_id) where response = 'pending' do nothing;
  get diagnostics v_n = row_count;

  insert into public.saree_notifications (user_id, title, body, kind, order_id)
  select o.courier_id,
         'فيه طلب جديد للتوصيل',
         'طلب #' || coalesce(v_order.order_no::text, left(v_order.id::text,6))
           || ' من ' || coalesce((select m.name from public.merchants m where m.id = v_order.merchant_id), 'المتجر')
           || ' — ' || trim(to_char(coalesce(v_order.delivery_fee,0),'FM999999')) || ' ج.م توصيل. افتح التطبيق واقبله.',
         'courier_offer', v_order.id
    from public.saree_order_offers o
   where o.order_id = v_order.id
     and coalesce(o.response,'pending') = 'pending'
     and o.responded_at is null;

  insert into public.saree_order_dispatch (order_id, rounds, last_round_at)
  values (v_order.id, 1, now())
  on conflict (order_id) do update
    set rounds = public.saree_order_dispatch.rounds + 1,
        last_round_at = now();

  return v_n;
end $function$;

-- ٦) التاجر يقفل طلبه اللي بيتوصّل من المتجر (ومايقدرش يقفل طلب مندوب)
create or replace function private.transition_shifa_order(p_order_id uuid, p_next_status shifa_order_status)
 returns void
 language plpgsql
 security definer
 set search_path to 'public'
as $function$
declare
  v_order public.orders%rowtype;
  v_is_admin boolean;
  v_is_merchant boolean;
begin
  if auth.uid() is null then raise exception 'authentication required'; end if;
  select * into v_order from public.orders where id = p_order_id for update;
  if not found then raise exception 'order not found'; end if;

  v_is_admin := public.shifa_is_admin();
  v_is_merchant := public.shifa_is_merchant_member(v_order.merchant_id);

  if v_is_admin then
    if v_order.status::text in ('delivered','cancelled') then
      raise exception 'طلب منتهي لا يمكن تغيير حالته';
    end if;
    if p_next_status::text in ('accepted','preparing','ready_for_pickup','picked_up','delivered','cancelled') then
      update public.orders set status = p_next_status, updated_at = now() where id = p_order_id;
    else
      raise exception 'invalid status transition or insufficient permissions';
    end if;
  elsif v_is_merchant and (
    (v_order.status = 'pending' and p_next_status in ('accepted','cancelled')) or
    (v_order.status = 'accepted' and p_next_status in ('preparing','cancelled')) or
    (v_order.status = 'preparing' and p_next_status = 'ready_for_pickup')
  ) then
    update public.orders set status = p_next_status, updated_at = now() where id = p_order_id;
  elsif v_is_merchant and coalesce(v_order.delivery_by,'courier') = 'merchant' and p_next_status = 'delivered'
        and v_order.status::text in ('accepted','preparing','ready_for_pickup') then
    update public.orders set status = p_next_status, updated_at = now() where id = p_order_id;
  elsif v_order.courier_id = auth.uid() and (
    (v_order.status = 'ready_for_pickup' and p_next_status = 'picked_up') or
    (v_order.status = 'picked_up' and p_next_status = 'delivered')
  ) then
    update public.orders set status = p_next_status, updated_at = now() where id = p_order_id;
  else
    raise exception 'invalid status transition or insufficient permissions';
  end if;

  insert into public.order_status_events(order_id, changed_by, old_status, new_status)
  values (p_order_id, auth.uid(), v_order.status, p_next_status);
end;
$function$;
