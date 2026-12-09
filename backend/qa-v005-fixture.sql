INSERT INTO public.tenants(slug,name,schema_name,reference_data)
VALUES('qa-v005','격리 검증 프랜차이즈','tenant_qa_v005','{"inventory":[],"recipes":[],"shelf_life":[],"recipe_categories":["검증 품목"]}')
ON CONFLICT(slug) DO NOTHING;
DO $fixture$
DECLARE sid bigint;
BEGIN
 INSERT INTO tenant_qa_v005.settings(id,enabled) VALUES(true,true) ON CONFLICT(id) DO NOTHING;
 FOR sid IN SELECT id FROM tenant_qa_v005.stores LOOP
  RAISE EXCEPTION 'QA_FIXTURE_ALREADY_PRESENT';
 END LOOP;
 INSERT INTO tenant_qa_v005.stores(name,code,source_store_key,is_active,onboarding_status)
 VALUES('격리 검증점','ISOLATION','qa-v005-isolation',true,'READY') RETURNING id INTO sid;
 INSERT INTO tenant_qa_v005.store_settings(store_id,open_minute,close_minute) VALUES(sid,0,1439);
 INSERT INTO tenant_qa_v005.employees(name,pin_bcrypt,store_id,wage,memo)
 VALUES('격리 검증 직원',extensions.crypt('8642',extensions.gen_salt('bf')),sid,10320,'Synthetic QA fixture; not a real employee');
 INSERT INTO tenant_qa_v005.stores(name,code,source_store_key,is_active,onboarding_status)
 VALUES('두 번째 검증점','SECOND','qa-v005-second',true,'READY') RETURNING id INTO sid;
 INSERT INTO tenant_qa_v005.store_settings(store_id,open_minute,close_minute) VALUES(sid,0,1439);
 INSERT INTO tenant_qa_v005.employees(name,pin_bcrypt,store_id,wage,memo)
 VALUES('두 번째 검증 직원',extensions.crypt('9753',extensions.gen_salt('bf')),sid,10320,'Synthetic QA fixture; not a real employee');
END $fixture$;
