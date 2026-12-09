# Full reference port — IN PROGRESS

Source pinned on 2026-12-09: attendance-proto main 2c5b992326f0c638248d8e81b2e749c33d2cb849, v0.392.
Target main baseline: 97c18512ea0f33c1563fac12642c5c6da7cd4be5. Intended release v0.05.
PR #5 is the earlier v0.152-based port, not merged. This continuation integrates target main authorization changes and refreshes the real reference runtime with a three-way merge.

Only target Supabase xkeowpbbsllfuauifdqb is written. Source production repo/DB are read-only. Source catalog snapshots contain DDL metadata only; no production rows, credentials, Auth accounts, or Sheets are copied.

Verified this continuation:
- 107 current source runtime files refreshed; four textual merge conflicts resolved while retaining tenant boundary and config-driven reference data.
- Latest business schema staged separately in tenant_qa_v005: 64 tables, 282 original functions. Existing tenant_sample and tenant_qa are not switched.
- Typed RPC gateway uses registered tenant schemas, original function signature/role allowlist, and tenant membership checks for authenticated callers.
- qa-v005 synthetic two-store fixture created. Actual gateway store-list and public staff-card reads succeeded for generated store IDs 3 and 4; no store-ID-1 assumption in fixture.
- Removed imported store_settings id=1 constraint from the staged schema; this prevented a second store's hours from being stored.

Open release gates:
- Finish generic adaptations of source-specific store exceptions; verify manager/anonymous/cross-tenant boundaries and session revocation.
- Complete current server payroll/owner/report Edge integration, independent Google report destination, and real administrator setup.
- Refresh regression assets to latest source. Last run: 78/100 old manifest gates passed; failures include missing archived migration paths and old version/Sheet contract assertions. No failure waived.
- Browser interaction/screenshot parity, runtime API coverage, migration reproducibility, PR CI, merge, Pages, deployed verification remain.

Do not claim completion or merge this staged work until actual gates pass. No source production writes are authorized.
