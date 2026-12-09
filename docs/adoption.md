# Publish and adopt

2026-12-08에 README에서 옮긴 문서다.

1. Review the foundation PR in this repository.
2. Run `validate-workflows.yml` on that PR. This checks helpers, fixtures and YAML, **not platform builds**.
3. Review callers' existing tests, source pins, locale resources and export/build settings first.
4. After review, use the tested destination commit in both starter `uses: ...@SHA` and
   `with.automation-ref: SHA`. `REPLACE_WITH_TESTED_HUB_SHA` is intentionally not runnable.
   Test a real caller on that SHA before broadly adopting or tagging a release.
5. Private caller access and cross-repository dependency credentials need separate verification.
   Public website callers cannot use a private common workflow repository.
6. Preserve existing `check`/`verify` protection checks with stable aggregator jobs where necessary.
   The reusable job's nested name may differ. Keep website Pages upload/deploy gated in the caller;
   this foundation never deploys Pages. Do not replace its workflow blindly.

The workflow and helper SHA inputs must match. A reusable workflow's relative paths
refer to the caller checkout, so helpers are explicitly checked out separately under `automation/`;
the caller is under `project/`. Product format/lint globs cannot accidentally include helper code.

### Static-site artifact handoff

The web contract's `output` (default `docs`) must stay inside the project and cannot
be the checkout root. After all checks, locale validation and advisory auditing succeed,
the web workflow validates a nonempty index and rejects symlinks/Git metadata before
uploading `verified-static-site` (including `.nojekyll`, retention 3 days).
The caller can download this artifact in its gated main-only deployment job and pass it
to upload-pages-artifact/deploy-pages. The reusable workflow does not publish Pages,
request Pages permissions or rebuild the site after verification. Keep a stable `verify`
gate and require that gate before deployment. Existing partial localization needs an
explicit caller inventory; checking exported dictionaries does not certify full page coverage.
