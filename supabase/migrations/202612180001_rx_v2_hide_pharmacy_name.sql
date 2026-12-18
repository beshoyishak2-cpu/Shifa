-- Prescription list RPCs: the assigned pharmacy name stays hidden from the customer
-- unless the «إظهار الصيدلية» switch (rx_delivery_settings.show_pharmacy) is on.
-- Keeps every published shape (v1 + v2) and matches saree_customer_my_prescriptions_v3
-- in the project's rx-routing script, so re-applying any of them cannot leak the name.

create or replace function public.saree_customer_my_prescriptions()
returns table(id uuid, pharmacy_name text, status text, pharmacist_note text, created_at timestamptz, reviewed_at timestamptz)
language sql stable security definer set search_path = '' as $f$
  select p.id, null::text, p.status::text, p.pharmacist_note, p.created_at, p.reviewed_at
  from public.pharmacy_prescriptions p
  where p.customer_id = auth.uid()
  order by p.created_at desc
  limit 50;
$f$;

create or replace function public.saree_customer_my_prescriptions_v2()
returns table(id uuid, pharmacy_name text, status text, pharmacist_note text, created_at timestamptz, reviewed_at timestamptz, meds_total numeric, delivery_errand_id uuid)
language sql stable security definer set search_path = '' as $f$
  select p.id,
         case when exists (select 1 from public.rx_delivery_settings cfg where cfg.id is true and cfg.show_pharmacy is true)
              then m.name::text else null::text end,
         p.status::text, p.pharmacist_note, p.created_at, p.reviewed_at, p.meds_total, p.delivery_errand_id
  from public.pharmacy_prescriptions p
  left join public.merchants m on m.id = p.pharmacy_merchant_id
  where p.customer_id = auth.uid()
  order by p.created_at desc
  limit 50;
$f$;

revoke all on function public.saree_customer_my_prescriptions(), public.saree_customer_my_prescriptions_v2() from public, anon;
grant execute on function public.saree_customer_my_prescriptions(), public.saree_customer_my_prescriptions_v2() to authenticated;
