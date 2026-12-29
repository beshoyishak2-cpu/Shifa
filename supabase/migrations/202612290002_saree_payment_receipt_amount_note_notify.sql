-- 202612290002 — مسار دفع إنستاباي/المحفظة: المبلغ الخارجي + ملاحظة مراجعة الإيصال + إشعار العميل
--
-- ١) public.saree_submit_order_payment: بيسجّل external_payment_amount (إجمالي الطلب ناقص المحفظة)
--    وبيحوّل حالة الدفع لـ awaiting_review، وبيعيد استخدام إيصال مرفوض بدل ما يكرر صف جديد.
--    نفس منطق private.saree_submit_order_payment اللي كان شغال في السر ومش بيتنادى من التطبيق.
-- ٢) public.saree_admin_review_payment: بيخزّن ملاحظة الإدارة في review_note (وnote للتوافق)
--    وبيبعت إشعار للعميل في حالتي التأكيد والرفض مربوط بالطلب.
--
-- ملاحظات:
-- - تواقيع الدوال زي ما هي (نفس الاسم والباراميترات ونوع الإرجاع) فالتطبيق مش محتاج تغيير.
-- - الحالة بتفضل 'approved'/'rejected' زي ما شاشة الإدارة متوقعة (مش 'confirmed' زي الدالة الخاصة).
-- - طريقة الدفع بتتخزن زي الأول: instapay → instapay، mobile_wallet → vodafone_cash (عشان النص العربي في التطبيق).
-- - مفيش أي تغيير في مفاتيح التشغيل ولا في customer_wallet_enabled.

create or replace function public.saree_submit_order_payment(p_order_id uuid, p_method text, p_receipt_path text)
returns void
language plpgsql
security definer
set search_path to 'public'
as $function$
declare
  v_uid uuid := auth.uid();
  v_order public.orders%rowtype;
  v_amount numeric(10,2);
  v_existing public.payment_receipts%rowtype;
begin
  if v_uid is null then raise exception 'auth_required'; end if;
  if p_method not in ('mobile_wallet','instapay') then raise exception 'bad_method'; end if;
  if p_receipt_path is null or length(trim(p_receipt_path)) < 4 then raise exception 'receipt_required'; end if;

  select * into v_order from public.orders where id = p_order_id for update;
  if not found then raise exception 'order_not_found'; end if;
  if v_order.customer_id is distinct from v_uid then raise exception 'not_owner'; end if;
  if v_order.status = 'cancelled' then raise exception 'order_cancelled'; end if;

  v_amount := round(greatest(0, coalesce(v_order.total, 0) - coalesce(v_order.wallet_amount, 0)), 2);
  if v_amount <= 0 then raise exception 'order_already_paid'; end if;

  select * into v_existing from public.payment_receipts where order_id = p_order_id for update;
  if found and v_existing.status <> 'rejected' then raise exception 'payment_receipt_already_submitted'; end if;

  update public.orders
     set payment_method = (case when p_method = 'instapay' then 'instapay' else 'vodafone_cash' end)::public.shifa_payment_method,
         external_payment_amount = v_amount,
         payment_status = 'awaiting_review',
         updated_at = now()
   where id = p_order_id;

  if v_existing.id is not null then
    update public.payment_receipts
       set customer_id = v_uid,
           payment_method = p_method,
           amount = v_amount,
           storage_path = p_receipt_path,
           status = 'pending',
           review_note = null,
           note = null,
           reviewed_by = null,
           reviewed_at = null,
           created_at = now()
     where id = v_existing.id;
  else
    insert into public.payment_receipts (order_id, customer_id, amount, payment_method, storage_path, status)
    values (p_order_id, v_uid, v_amount, p_method, p_receipt_path, 'pending');
  end if;
end $function$;

create or replace function public.saree_admin_review_payment(p_receipt_id uuid, p_approve boolean, p_note text default null)
returns void
language plpgsql
security definer
set search_path to 'public'
as $function$
declare
  v_r public.payment_receipts%rowtype;
  v_note text := nullif(btrim(coalesce(p_note, '')), '');
begin
  if not public.shifa_is_admin() then raise exception 'not_admin'; end if;

  select * into v_r from public.payment_receipts where id = p_receipt_id for update;
  if not found then raise exception 'receipt_not_found'; end if;
  if v_r.status <> 'pending' then raise exception 'receipt_unavailable'; end if;

  update public.payment_receipts
     set status = case when p_approve then 'approved' else 'rejected' end,
         review_note = v_note,
         note = v_note,
         reviewed_at = now(),
         reviewed_by = auth.uid()
   where id = p_receipt_id;

  if p_approve then
    update public.orders set payment_status = 'paid', updated_at = now() where id = v_r.order_id;
    perform public.saree_notify(
      v_r.customer_id,
      'تم تأكيد استلام المبلغ',
      'تم تأكيد إيصال الدفع بتاع طلبك. شكرًا لك.',
      'order',
      v_r.order_id
    );
  else
    perform public.saree_notify(
      v_r.customer_id,
      'الإيصال اترفض — ارفع إيصال تاني',
      case when v_note is null
           then 'إيصال الدفع اترفض. ارفع صورة إيصال تانية من صفحة الطلب.'
           else 'إيصال الدفع اترفض. السبب: ' || v_note || ' — ارفع صورة إيصال تانية من صفحة الطلب.'
      end,
      'order',
      v_r.order_id
    );
  end if;
end $function$;

grant execute on function public.saree_submit_order_payment(uuid, text, text) to authenticated;
grant execute on function public.saree_admin_review_payment(uuid, boolean, text) to authenticated;
