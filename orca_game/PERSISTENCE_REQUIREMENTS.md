# Persistence and import requirements

These IDs are the normative implementation contracts for the five persistence/import modules. They describe the existing shipped baseline and have status **implemented-unverified** unless a section explicitly states otherwise. Keep each field's schema, limits, failure semantics and acceptance evidence here; do not generate or add persisted behavior from implementation convenience. Status is not proof of test execution.

Package-local contract for save_data.py, resume_data.py, save_transfer.py, import_transaction.py and javascript_live_import.py. Keep these requirements beside the owning persistence modules; the repository audit remains a traceability index, not the sole source.

## OG-PERSIST-001 — save_data.py: portable profile/progression *(implemented-unverified baseline)*
- Keep profile/progression data separate from active campaign resume state.
- Validate complete documents before acceptance: supported schema version, exact bool/int distinctions, finite bounded numbers, known unique IDs, allowlists, real calendar dates and cross-player control-binding uniqueness.
- Migrations are explicit and deterministic. Reject unknown future versions and malformed records without overwriting valid existing data or fabricating progression.
- Desktop writes use same-directory temporary files, flush/fsync and atomic replacement; failed writes preserve the previous file and clean temporary files. Browser localStorage is a separate persistence path, not filesystem atomicity. When a load observes that the backing key/file is absent, invalidate the in-memory unchanged-write cache so a later save recreates the document.
- save_if_changed distinguishes unchanged data from failure using its return value and last_error; callers must inspect last_error.
- Boss Mode clears, Explorer records, badges, Journal discoveries, cosmetics, accessibility, controls, touch layouts and Tide Trial records stay in validated owning fields. Standalone boss victories never award campaign clears, badges or campaign resume.

## OG-PERSIST-002 — resume_data.py: active-run snapshots *(implemented-unverified baseline)*
- Serialize JSON primitives within the payload ceiling. Validate identity, types, finite values, bounds, known IDs, actor ownership and mode constraints before live mutation.
- Keep campaign/custom resume paths separate; custom resume identity is bound to source-document content. Editing a level invalidates its old run. Tide Trials are not resumable.
- Preserve supported deterministic continuation state without inventing fields absent from source snapshots. Level 17 Black Smoker resume validates and stores the linked core position and elapsed phase time; core velocity, pressure burst windows, thermal exposure/warnings and sonar reveal are transient and reset. The Level 17 phase-active flag is derived from saved elapsed time.
- Custom ecosystem schema-1 checkpoints that predate the top-level `movable_objects` payload retain compatibility through the legacy `campaign_object_positions` field. Restore those root-object positions only for matching authored movable-object IDs, then recompute stop state and clear transient ecosystem velocities. New checkpoints use the validated top-level movable-object position map; malformed new-format positions must fail before puzzle or object state is mutated.
- Co-op snapshots preserve both actors and per-diver survival state. Validate diver indices for solo/co-op and validate breath/surface state before applying either.
- Echo/Convergence encounter snapshots use the exact `EchoEncounter` DTO: top-level keys are `stage`, `boss`, `projectiles` and `rng_state`; stage is an exact integer bound to the active stage. The boss record has the exact identity, geometry, health, world, velocity/direction, attack timer, dash state, phase, defeat, hit-flash and guardian-specific bonus-state fields emitted by `EchoEncounter.resume_state`. Validate guardian ID, world, arena dimensions and difficulty-derived maximum health against a freshly authored encounter. Health must be in range and consistent with defeat/phase; timers, direction, phase and optional dash state must satisfy their exact types and bounds. Guardian bonus state must pass that guardian's registered exact schema.
- Echo hostile-projectile snapshots contain at most 256 records, each with the exact emitted position, velocity, damage, gravity, colour, radius, TTL and alive fields. Validate finite bounded motion values, exact integer damage 0–99, radius in (0,64], TTL in (0,30], exact `alive=True` and three exact integer RGB channels 0–255. The RNG state must be structurally bounded and accepted by a probe PRNG before restore. Validate the entire encounter DTO before mutating boss, projectile or RNG state; invalid restore fails without partial mutation. `validate_stage_snapshot` validates against a fresh authored stage/arena without mutating a live encounter.
- Level 2 predator/prey snapshots must validate roster, species, relationship IDs, hunt ownership/state, event ledger and actors against a fresh authored runtime. Never synthesize a campaign ecosystem where none is authored.
- Desktop writes use temp-file plus atomic replace; browser writes use the dedicated localStorage key. Surface errors through last_error. When a load observes an absent checkpoint file/key, invalidate the unchanged-write cache so a subsequent save can recreate it.

## OG-PERSIST-003 — save_transfer.py: platform file adapters *(implemented-unverified baseline)*
- Export complete portable saves without mutating live stores. Desktop replacement is atomic and preserves an existing destination on failure.
- Browser upload/download and desktop path dialogs remain distinct. Validate imported content before store mutation.
- Transfer success is not schema-validation or transaction success; those belong to the import pipeline. Desktop tests do not establish browser acceptance.

## OG-PERSIST-004 — import_transaction.py: multi-store commit *(implemented-unverified baseline)*
- Profile and resume stores are independent; there is no cross-file or cross-key atomic transaction. Back up prior raw documents before destructive import where supported.
- Read/check both stores before mutation. Commit resume before profile progression; if a later step fails, attempt to restore every changed store and surface rollback failure.
- Profile-only imports preserve resume. Explicit resume clearing must be rolled back if profile writing fails. A false save_if_changed is a failure only when last_error is set.
- Fake-based rollback tests do not establish real backup-file, os.replace, browser localStorage or rollback failure behavior.

## OG-PERSIST-006 — cross-module import eligibility and runtime identity *(implemented-unverified baseline)*
- Reject portable imports during an active custom-level run before parsing the payload or constructing a replacement game. Import eligibility is a caller/runtime gate; a valid profile document does not override it.
- Echo 3 `void-tide` and Echo 6 `deep-pressure-pulse` resume snapshots preserve validated phase identity, finite phase cursor, authored period, active/rest window and offset. Reject out-of-range or mismatched phase data before mutating live state.
- Hostile projectile snapshots retain the firing enemy/guardian identity. Validate it against the active roster and restore ownership to the matching runtime. Legacy snapshots without owner IDs may use only the documented conservative fallback; reject unknown owners and ambiguous attribution.
- Level 2 predator/prey resume state is accepted only when roster, actor references, hunt ownership, relationship IDs, hunt-state keys and event ledger validate against a fresh authored runtime. Do not synthesize a default ecosystem runtime when the campaign level has no authored profile; reject injected checkpoints before restore.
- These checks complement the general resume DTO validation in OG-PERSIST-002 and conversion rules in OG-PERSIST-005; they do not authorize new snapshot fields or cross-mode state transfer.

## OG-PERSIST-007 — import_transaction.py: backup and transaction preflight *(implemented-unverified)*
- `progress` must be a dict, `resume` a dict or None, and `clear_resume` an exact bool. Supplying a resume payload while also requesting `clear_resume=True` is ambiguous and rejected before reading or mutating stores.
- Read and check the existing profile before mutation. Read the resume only when a resume payload will be written or the existing resume will be cleared. A profile-only import must not read or back up the resume store and must preserve it byte-for-byte.
- Before changing any store, atomically back up each affected desktop raw document using a same-directory temporary file, flush/fsync and os.replace. Browser raw values are copied to their dedicated backup key. Backup failure aborts before profile/resume mutation.
- Commit a resume write/clear first, then profile progression. On any failure, attempt to restore every store that may have changed; surface rollback failures together with the original error. A successful rollback re-raises the original failure. The stores are not a true cross-file/cross-key atomic transaction.
- Backup and rollback are best effort where platform storage can fail; real disk-full, permission, localStorage quota and rollback failure remain explicit manual/host acceptance cases.

## OG-PERSIST-005 — javascript_live_import.py: archived-source conversion *(implemented-unverified baseline)*
- Accept only bounded JSON and supported source-save versions. Reject bool-as-number, non-finite/out-of-range coordinates, malformed actors, unsupported identities and unknown puzzle IDs.
- Convert only the supported subset to the current resume DTO and run validate_resume before returning it. Preserve campaign/Echo/finale identity, co-op actors, encounter phase identity and hostile projectile owner identity.
- Map puzzle state through authored stable IDs and exact value types. Unknown, contradictory or ambiguous metadata falls back to profile/progression-only; never guess projectile ownership or fabricate gameplay state.
- JavaScript Math.random state was not persisted; any derived Echo RNG state must be deterministic from documented source fields and not described as source-persisted RNG.
- Conversion returns a validated candidate; backup, confirmation and transactional commit belong to the caller. Converter tests do not prove the user-facing import flow.

## Acceptance boundaries
- Run focused tests, full pytest and compile checks on the exact candidate commit; record actual results.
- Browser storage/file transfer, desktop dialogs, permission/disk-full, real backup and rollback failures are separate acceptance cases.
- Unit-tested stores or a valid converted snapshot do not establish save-menu → export/import → reload → resume end-to-end behavior.