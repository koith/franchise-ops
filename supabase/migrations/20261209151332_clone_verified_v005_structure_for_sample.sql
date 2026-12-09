
CREATE SCHEMA tenant_sample_v005;
SET check_function_bodies=off;
DO $clone$
DECLARE r record; q text;
BEGIN
 FOR r IN SELECT c.relname,s.* FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace JOIN pg_sequence s ON s.seqrelid=c.oid WHERE n.nspname='tenant_qa_v005' AND NOT EXISTS(SELECT 1 FROM pg_depend d WHERE d.objid=c.oid AND d.deptype='i') AND c.relname !~ '^e_[0-9]+$'
 LOOP EXECUTE format('CREATE SEQUENCE tenant_sample_v005.%I AS %s INCREMENT %s MINVALUE %s MAXVALUE %s START %s CACHE %s',r.relname,format_type(r.seqtypid,NULL),r.seqincrement,r.seqmin,r.seqmax,r.seqstart,r.seqcache); END LOOP;
 FOR r IN SELECT tablename FROM pg_tables WHERE schemaname='tenant_qa_v005'
 LOOP EXECUTE format('CREATE TABLE tenant_sample_v005.%I (LIKE tenant_qa_v005.%I INCLUDING ALL)',r.tablename,r.tablename); END LOOP;
 FOR r IN SELECT c.relname,co.conname,pg_get_constraintdef(co.oid) def FROM pg_constraint co JOIN pg_class c ON c.oid=co.conrelid JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='tenant_qa_v005' AND co.contype='f'
 LOOP EXECUTE format('ALTER TABLE tenant_sample_v005.%I ADD CONSTRAINT %I %s',r.relname,r.conname,replace(r.def,'tenant_qa_v005','tenant_sample_v005')); END LOOP;
 FOR r IN SELECT c.relname,pg_get_viewdef(c.oid,true) def FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='tenant_qa_v005' AND c.relkind='v'
 LOOP EXECUTE format('CREATE VIEW tenant_sample_v005.%I AS %s',r.relname,replace(r.def,'tenant_qa_v005','tenant_sample_v005')); END LOOP;
 FOR r IN SELECT pg_get_functiondef(p.oid) def FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='tenant_qa_v005' AND p.prokind='f'
 LOOP EXECUTE replace(r.def,'tenant_qa_v005','tenant_sample_v005'); END LOOP;
 FOR r IN SELECT c.relname,a.attname,pg_get_expr(d.adbin,d.adrelid) def FROM pg_attrdef d JOIN pg_attribute a ON a.attrelid=d.adrelid AND a.attnum=d.adnum JOIN pg_class c ON c.oid=d.adrelid JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='tenant_qa_v005' AND a.attgenerated='' AND a.attidentity=''
 LOOP EXECUTE format('ALTER TABLE tenant_sample_v005.%I ALTER COLUMN %I SET DEFAULT %s',r.relname,r.attname,replace(r.def,'tenant_qa_v005','tenant_sample_v005')); END LOOP;
 FOR r IN SELECT pg_get_triggerdef(t.oid) def FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='tenant_qa_v005' AND NOT t.tgisinternal
 LOOP EXECUTE replace(r.def,'tenant_qa_v005','tenant_sample_v005'); END LOOP;
 FOR r IN SELECT tablename FROM pg_tables WHERE schemaname='tenant_sample_v005'
 LOOP EXECUTE format('ALTER TABLE tenant_sample_v005.%I ENABLE ROW LEVEL SECURITY',r.tablename); END LOOP;
END $clone$;
REVOKE ALL ON SCHEMA tenant_sample_v005 FROM PUBLIC,anon,authenticated;
REVOKE ALL ON ALL TABLES IN SCHEMA tenant_sample_v005 FROM PUBLIC,anon,authenticated;
REVOKE ALL ON ALL FUNCTIONS IN SCHEMA tenant_sample_v005 FROM PUBLIC,anon,authenticated;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA tenant_sample_v005 FROM PUBLIC,anon,authenticated;

