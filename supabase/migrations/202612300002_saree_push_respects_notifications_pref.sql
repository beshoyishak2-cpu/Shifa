-- 512: الإشعارات المدفوعة (push) تحترم تفضيل profiles.notifications_enabled.
-- التغيير محدود بشرط التفضيل بس: مفيش أي تغيير تاني في الدوال، ومفيش أي كتابة أو حذف بيانات.
-- 1) ترجر الإشعارات: لو صاحب الإشعار قافل الإشعارات مفيش نداء للإيدج فانكشن.
-- 2) إعادة المحاولة: بتتخطى إشعارات العملاء اللي قافلين الإشعارات.
-- العملاء اللي مالهمش صف في profiles بيفضلوا بياخدوا إشعاراتهم زي الأول.

CREATE OR REPLACE FUNCTION public.saree_trg_push_notification()
 RETURNS trigger
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare v_anon text; v_secret text;
begin
  if new.user_id is null then return null; end if;

  -- 512: تفضيل الإشعارات — لو صاحب الإشعار قافل الإشعارات مفيش push
  if exists (
    select 1 from public.profiles p
     where p.id = new.user_id and coalesce(p.notifications_enabled, true) = false
  ) then
    return null;
  end if;
  begin
    if not exists (select 1 from public.saree_notifications n where n.id = new.id) then return null; end if;
  exception when others then null;
  end;
  begin
    select c.value #>> '{}' into v_anon from public.saree_app_config c where c.key = 'supabase_anon_key' limit 1;
    select s.value into v_secret from public.saree_internal_secrets s where s.key = 'push_internal_secret' limit 1;
  exception when others then v_anon := null; v_secret := null;
  end;
  if v_secret is null then
    raise warning 'saree push: internal secret missing, notification % not pushed', new.id;
    return null;
  end if;
  begin
    perform net.http_post(
      url := 'https://qfweejmqooojsedsypen.supabase.co/functions/v1/saree-push',
      headers := jsonb_build_object('Content-Type','application/json','Authorization','Bearer ' || coalesce(v_anon,''),'x-saree-push-secret', v_secret),
      body := jsonb_build_object('notification_id', new.id),
      timeout_milliseconds := 5000);
  exception when others then
    raise warning 'saree push: net.http_post failed - %', sqlerrm;
  end;
  return null;
end $function$;

CREATE OR REPLACE FUNCTION public.saree_push_retry()
 RETURNS integer
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public', 'pg_temp'
AS $function$
declare r record; n int := 0;
        v_url text := 'https://qfweejmqooojsedsypen.supabase.co/functions/v1/saree-push';
        v_secret text;
begin
  if to_regclass('public.saree_notifications') is null then return 0; end if;
  if not exists (select 1 from information_schema.columns c
                 where c.table_schema='public' and c.table_name='saree_notifications' and c.column_name='pushed_at') then
    return 0;
  end if;
  select s.value into v_secret from public.saree_internal_secrets s where s.key='push_internal_secret' limit 1;
  if coalesce(v_secret,'') = '' then return 0; end if;
  if to_regprocedure('net.http_post(text,jsonb,jsonb,jsonb,integer)') is not null then
    for r in select id from public.saree_notifications n where n.pushed_at is null and not exists (select 1 from public.profiles p where p.id = n.user_id and coalesce(p.notifications_enabled, true) = false) limit 20 loop
      begin
        perform net.http_post(url := v_url, body := jsonb_build_object('id', r.id),
          headers := jsonb_build_object('Content-Type','application/json','x-saree-push-secret', v_secret));
        n := n + 1;
      exception when others then null;
      end;
    end loop;
  elsif to_regprocedure('extensions.http_post(text,jsonb,jsonb,jsonb,integer)') is not null then
    for r in select id from public.saree_notifications n where n.pushed_at is null and not exists (select 1 from public.profiles p where p.id = n.user_id and coalesce(p.notifications_enabled, true) = false) limit 20 loop
      begin
        perform extensions.http_post(url := v_url, body := jsonb_build_object('id', r.id),
          headers := jsonb_build_object('Content-Type','application/json','x-saree-push-secret', v_secret));
        n := n + 1;
      exception when others then null;
      end;
    end loop;
  end if;
  return n;
end $function$;
