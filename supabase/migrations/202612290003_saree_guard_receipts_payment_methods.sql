-- 202612290003 — حاجز إيصالات الدفع يقرا مفاتيح «طرق الدفع» الحقيقية
--
-- المشكلة: public.saree_guard_receipts كان بيرفض أي إيصال دفع من عميل طول ما
-- saree_app_config.customer_wallet_enabled مقفول، ومش بيبص على مفاتيح «طرق الدفع»
-- اللي الإدارة بتتحكم فيها فعلاً في public.saree_app_settings
-- (mobile_wallet_enabled / instapay_enabled). يعني لو الإدارة فتحت إنستا باي،
-- رفع الإيصال كان بيترفض من السيرفر برسالة «الدفع الإلكتروني متوقف حاليا».
--
-- الحل: الحاجز بقى بيبص على مفتاح الطريقة المختارة نفسها:
--   instapay                       → saree_app_settings.instapay_enabled
--   mobile_wallet / vodafone_cash  → saree_app_settings.mobile_wallet_enabled
-- ويرفض برسالة عربية واضحة لما الطريقة نفسها مقفولة.
--
-- اللي زي ما هو:
-- - الإدارة (public.shifa_is_admin()) بتعدي من غير حاجز زي الأول.
-- - الإيصالات اللي مش مربوطة بطلب (order_id فاضي) بتعدي زي الأول.
-- - مفيش أي تغيير في أي مفتاح أو إعداد ولا في أي دالة تانية.

create or replace function public.saree_guard_receipts()
returns trigger
language plpgsql
security definer
set search_path to 'public'
as $function$
declare
  v_method text := lower(btrim(coalesce(to_jsonb(new) ->> 'payment_method', '')));
  v_wallet_on boolean := false;
  v_instapay_on boolean := false;
begin
  -- مش مسار دفع عميل: مفيش طلب مربوط
  if to_jsonb(new) ->> 'order_id' is null then
    return new;
  end if;

  -- الإدارة بتضيف/تعدّل من غير حاجز
  if public.shifa_is_admin() then
    return new;
  end if;

  select coalesce(s.mobile_wallet_enabled, false),
         coalesce(s.instapay_enabled, false)
    into v_wallet_on, v_instapay_on
    from public.saree_app_settings s
   where s.id is true;

  if v_method = 'instapay' then
    if not coalesce(v_instapay_on, false) then
      raise exception 'الدفع بإنستا باي متوقف حاليا. اختار الدفع كاش عند الاستلام أو طريقة دفع تانية.';
    end if;
  elsif v_method in ('mobile_wallet', 'vodafone_cash') then
    if not coalesce(v_wallet_on, false) then
      raise exception 'الدفع بالمحفظة الإلكترونية متوقف حاليا. اختار الدفع كاش عند الاستلام أو طريقة دفع تانية.';
    end if;
  else
    raise exception 'طريقة الدفع غير متاحة حاليا. اختار الدفع كاش عند الاستلام.';
  end if;

  return new;
end $function$;
