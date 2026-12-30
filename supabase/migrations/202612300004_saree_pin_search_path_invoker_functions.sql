-- Pin search_path on public invoker-rights (non-SECURITY DEFINER) functions that have none set.
--
-- Follow-up to the security audit: 38 functions in public carry no search_path. All 214
-- SECURITY DEFINER functions already pin theirs, so they are deliberately left alone here.
--
-- Why a loop instead of a literal list: about 125 functions exist in the live database but
-- not in this repo, so the set cannot be enumerated from source. The loop resolves it at
-- apply time against pg_proc.
--
-- Safe to re-run: functions that already carry any proconfig are skipped, so a second run
-- is a no-op. Fails loudly (transaction rolls back) if an ALTER is rejected.
--
-- Extension-owned functions are excluded. public also holds ~31 pg_trgm functions that belong
-- to the extension and are owned by supabase_admin; altering them fails with
-- "must be owner of function set_limit". The pg_depend check (deptype = 'e') skips them.
-- That leaves the 7 functions of ours that are actually missing a search_path.
--
-- `extensions` is in the path on purpose. Supabase installs extension routines there, and
-- an invoker-rights function that calls one unqualified (uuid_generate_v4, crypt, digest,
-- trigram operators) would break at runtime if the path were `public, pg_temp` only.
-- Including it still removes the $user and temp-schema shadowing risk that pinning is for.

do $$
declare
  r record;
  pinned int := 0;
begin
  for r in
    select p.oid::regprocedure as sig
    from pg_proc p
    join pg_namespace ns on ns.oid = p.pronamespace
    where ns.nspname = 'public'
      and p.prokind = 'f'
      and not p.prosecdef
      and p.proconfig is null
      and not exists (select 1 from pg_depend d where d.objid = p.oid and d.deptype = 'e')
    order by 1
  loop
    execute format('alter function %s set search_path = public, extensions, pg_temp', r.sig);
    pinned := pinned + 1;
  end loop;

  raise notice 'pinned search_path on % invoker-rights function(s) in public', pinned;
end
$$;

-- Verification: should return 0 rows after the block above.
-- select ns.nspname, p.proname, pg_get_function_identity_arguments(p.oid)
-- from pg_proc p join pg_namespace ns on ns.oid = p.pronamespace
-- where ns.nspname = 'public' and not p.prosecdef and p.proconfig is null
--   and not exists (select 1 from pg_depend d where d.objid = p.oid and d.deptype = 'e')
-- order by 2;
