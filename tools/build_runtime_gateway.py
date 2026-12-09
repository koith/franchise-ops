"""Allowlisted, typed dispatch to the actual copied functions; no fallback implementations."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1]
fs=json.loads((R/'provenance/source-functions-v0392.json').read_text())
rows=[]
for f in fs:
 if f['nspname']!='public' or f['rettype']=='trigger' or not(f['anon'] or f['authenticated']):continue
 rows.append({'name':f['proname'],'identity':f['args'],'anon':f['anon'],'authenticated':f['authenticated']})
payload=json.dumps(rows).replace("'","''")
sql='''CREATE TABLE IF NOT EXISTS public.tenant_runtime_functions (
 name text NOT NULL, identity_args text NOT NULL, allow_anon boolean NOT NULL,
 allow_authenticated boolean NOT NULL, PRIMARY KEY(name,identity_args));
ALTER TABLE public.tenant_runtime_functions ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.tenant_runtime_functions FROM PUBLIC,anon,authenticated;
'''+f'''INSERT INTO public.tenant_runtime_functions
SELECT x.name,x.identity,x.anon,x.authenticated FROM jsonb_to_recordset('{payload}'::jsonb)
AS x(name text,identity text,anon boolean,authenticated boolean)
ON CONFLICT(name,identity_args) DO UPDATE SET allow_anon=excluded.allow_anon,allow_authenticated=excluded.allow_authenticated;
'''+'''CREATE OR REPLACE FUNCTION public.tenant_runtime_rpc(p_function text,p_args jsonb DEFAULT '{}'::jsonb)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public AS $gateway$
DECLARE s name; v_slug text; fn record; args_decl text; args_call text; result jsonb; candidates integer;
BEGIN
 IF jsonb_typeof(p_args) IS DISTINCT FROM 'object' THEN RAISE EXCEPTION 'INVALID_ARGUMENTS' USING ERRCODE='22023'; END IF;
 v_slug:=nullif(current_setting('request.headers',true),'')::jsonb->>'x-tenant-id';
 SELECT schema_name INTO s FROM public.tenants WHERE tenants.slug=v_slug AND active;
 IF s IS NULL THEN RAISE EXCEPTION 'TENANT_REQUIRED' USING ERRCODE='42501'; END IF;
 IF auth.uid() IS NOT NULL AND NOT EXISTS(SELECT 1 FROM public.tenant_memberships m JOIN public.tenants t ON t.id=m.tenant_id WHERE t.schema_name=s AND m.user_id=auth.uid()) THEN
  RAISE EXCEPTION 'TENANT_ACCESS_DENIED' USING ERRCODE='42501';
 END IF;
 SELECT count(*) INTO candidates FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
 JOIN public.tenant_runtime_functions a ON a.name=p.proname AND a.identity_args=pg_get_function_identity_arguments(p.oid)
 WHERE n.nspname=s AND p.proname=p_function AND p.prokind='f'
 AND NOT EXISTS(SELECT 1 FROM jsonb_object_keys(p_args) k WHERE NOT(k=ANY(p.proargnames[1:p.pronargs])))
 AND (SELECT count(*) FROM unnest(p.proargnames[1:p.pronargs-p.pronargdefaults]) k WHERE NOT(p_args ? k))=0;
 IF candidates<>1 THEN RAISE EXCEPTION 'RPC_SIGNATURE_NOT_FOUND' USING ERRCODE='42883'; END IF;
 SELECT p.*,a.allow_anon,a.allow_authenticated INTO fn FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
 JOIN public.tenant_runtime_functions a ON a.name=p.proname AND a.identity_args=pg_get_function_identity_arguments(p.oid)
 WHERE n.nspname=s AND p.proname=p_function AND p.prokind='f'
 AND NOT EXISTS(SELECT 1 FROM jsonb_object_keys(p_args) k WHERE NOT(k=ANY(p.proargnames[1:p.pronargs])))
 AND (SELECT count(*) FROM unnest(p.proargnames[1:p.pronargs-p.pronargdefaults]) k WHERE NOT(p_args ? k))=0;
 IF (auth.uid() IS NULL AND NOT fn.allow_anon) OR (auth.uid() IS NOT NULL AND NOT fn.allow_authenticated) THEN
  RAISE EXCEPTION 'RPC_ACCESS_DENIED' USING ERRCODE='42501'; END IF;
 SELECT string_agg(format('%I %s',fn.proargnames[i],format_type(fn.proargtypes[i-1],NULL)),',' ORDER BY i),
 string_agg(format('%I => args.%I',fn.proargnames[i],fn.proargnames[i]),',' ORDER BY i)
 INTO args_decl,args_call FROM generate_series(1,fn.pronargs) i WHERE p_args ? fn.proargnames[i];
 IF args_decl IS NULL THEN
  IF fn.proretset THEN EXECUTE format('SELECT coalesce(jsonb_agg(to_jsonb(r)),''[]''::jsonb) FROM %I.%I() r',s,p_function) INTO result;
  ELSE EXECUTE format('SELECT to_jsonb(%I.%I())',s,p_function) INTO result; END IF;
 ELSE
  IF fn.proretset THEN EXECUTE format('SELECT coalesce(jsonb_agg(to_jsonb(r)),''[]''::jsonb) FROM jsonb_to_record($1) AS args(%s), LATERAL %I.%I(%s) r',args_decl,s,p_function,args_call) INTO result USING p_args;
  ELSE EXECUTE format('SELECT to_jsonb(%I.%I(%s)) FROM jsonb_to_record($1) AS args(%s)',s,p_function,args_call,args_decl) INTO result USING p_args; END IF;
 END IF;
 RETURN result;
END $gateway$;
REVOKE ALL ON FUNCTION public.tenant_runtime_rpc(text,jsonb) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION public.tenant_runtime_rpc(text,jsonb) TO anon,authenticated;
'''
(R/'backend/runtime-gateway.sql').write_text(sql)
print(len(rows),'explicit original ACL signatures')
