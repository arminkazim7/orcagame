## Requirements traceability

### Requirement IDs added or changed
<!-- List approved OG-* IDs and link the exact owning requirements document sections. -->

- 

### Source behavior changed
<!-- List every source file and the observable behavior, state, API, asset, or side effect changed. -->

- 

### Tests mapped to requirements
<!-- Map each changed requirement ID to tests that enforce its acceptance criteria. -->

- 

### Deferred or intentionally unsupported requirements
<!-- List relevant gaps. Write "None" only after checking the owning documents. -->

- 

## Verification evidence

### Automated checks
<!-- Record exact commands and actual pass/fail/skip results. Never infer a pass from test definitions or CI configuration. -->

- 

### Manual acceptance
<!-- State desktop, browser, visual, accessibility, gameplay, and co-op acceptance performed or still pending. -->

- 

## Requirements-first review

- [ ] Every new capability has an approved requirement ID; preservation/conformance fixes link to an implemented-unverified or verified baseline contract in its owning document.
- [ ] Every changed requirement maps to source code and at least one test or a documented reason no automated test is appropriate.
- [ ] No helper, fallback, default, state field, UI control, side effect, or capability was added without explicit requirement.
- [ ] Existing feature behavior not covered by a requirement was documented as an explicit legacy requirement or removed.
- [ ] Source and test module ownership maps and the central audit were updated where paths/ownership changed.
- [ ] Test success, build success, desktop acceptance, browser acceptance, visual review, and accessibility review are reported separately.
- [ ] The source review ledger status was updated only for modules whose scoped source and assertions were fully reviewed.
