-- SARI3-350: admin-editable settings (support phone), trip pricing, store delivery fee and min order.
-- Safe to run more than once. Changes nothing that exists today; it only adds one table and three functions.
do $$ begin
 if to_regprocedure('public.shifa_is_admin()') is null then
  raise exception 'SARI3-350: function shifa_is_admin() is missing. Nothing was changed.';
 end if;
end $$;

create table if not exists public.saree_app_config (
 key text primary key check (key ~ '^[a-z0-9_]{1,60}$'),
 value jsonb not null,
 updated_at timestamptz not null default now()
);
alter table public.saree_app_config enable row level security;
drop policy if exists "config readable" on public.saree_app_config;
create policy "config readable" on public.saree_app_config for select to anon, authenticated using (true);
revoke all on table public.saree_app_config from anon, authenticated;
grant select on table public.saree_app_config to anon, authenticated;

create or replace function public.saree_admin_set_config(p_key text, p_value jsonb)
returns void language plpgsql security definer set search_path = public as $$
begin
 if not public.shifa_is_admin() then raise exception 'not authorized' using errcode = '42501'; end if;
 insert into public.saree_app_config(key, value, updated_at) values (p_key, p_value, now())
 on conflict (key) do update set value = excluded.value, updated_at = now();
end $$;
revoke all on function public.saree_admin_set_config(text, jsonb) from public, anon;
grant execute on function public.saree_admin_set_config(text, jsonb) to authenticated;

create or replace function public.saree_admin_set_trip_pricing(p_price_per_km numeric, p_minimum_fare numeric, p_meter_start_fee numeric)
returns void language plpgsql security definer set search_path = public as $$
begin
 if not public.shifa_is_admin() then raise exception 'not authorized' using errcode = '42501'; end if;
 if to_regclass('public.private_trip_pricing_settings') is null then raise exception 'table private_trip_pricing_settings is missing'; end if;
 if p_price_per_km <= 0 or p_minimum_fare < 0 or p_meter_start_fee < 0 then raise exception 'invalid values'; end if;
 update public.private_trip_pricing_settings
    set price_per_km = p_price_per_km, minimum_fare = p_minimum_fare, meter_start_fee = p_meter_start_fee, is_configured = true
  where id = true;
 if not found then raise exception 'pricing row not found'; end if;
end $$;
revoke all on function public.saree_admin_set_trip_pricing(numeric, numeric, numeric) from public, anon;
grant execute on function public.saree_admin_set_trip_pricing(numeric, numeric, numeric) to authenticated;

create or replace function public.saree_admin_set_merchant_terms(p_merchant_id uuid, p_delivery_fee numeric, p_min_order numeric)
returns void language plpgsql security definer set search_path = public as $$
begin
 if not public.shifa_is_admin() then raise exception 'not authorized' using errcode = '42501'; end if;
 if p_delivery_fee < 0 or p_min_order < 0 then raise exception 'invalid values'; end if;
 update public.merchants set delivery_fee = p_delivery_fee, min_order = p_min_order where id = p_merchant_id;
 if not found then raise exception 'merchant not found'; end if;
end $$;
revoke all on function public.saree_admin_set_merchant_terms(uuid, numeric, numeric) from public, anon;
grant execute on function public.saree_admin_set_merchant_terms(uuid, numeric, numeric) to authenticated;
