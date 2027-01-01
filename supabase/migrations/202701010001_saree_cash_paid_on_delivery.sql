-- 539: الطلب الكاش بيتعلّم «مدفوع» لحظة التسليم.
-- المشكلة: transition_shifa_order بتحدّث status بس، ومفيش أي مسار بيكتب payment_status للكاش،
-- فالطلب بيفضل unpaid للأبد وحسابات المتجر والتسويات بتقراه غلط.
-- الحل: trigger BEFORE UPDATE على orders. مش بيلغي أي دالة موجودة، ومفيش حذف بيانات.
-- القيم: payment_method في orders ممكن تكون cash أو cod (من pg_enum) — الاتنين متغطيين.

create or replace function private.saree_mark_cash_paid_on_delivery()
returns trigger
language plpgsql
security definer
set search_path = public, private
as $$
begin
  if new.status = 'delivered'
     and old.status is distinct from 'delivered'
     and new.payment_method::text in ('cash','cod')
     and coalesce(new.payment_status, 'unpaid') <> 'paid' then
    new.payment_status := 'paid';
    new.updated_at := now();
  end if;
  return new;
end $$;

drop trigger if exists saree_cash_paid_on_delivery on public.orders;
create trigger saree_cash_paid_on_delivery
before update of status on public.orders
for each row execute function private.saree_mark_cash_paid_on_delivery();
