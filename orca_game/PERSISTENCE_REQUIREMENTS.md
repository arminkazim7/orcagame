# Persistence and import requirements

These IDs are the normative implementation contracts for the five persistence/import modules. They describe the existing shipped baseline and have status **implemented-unverified** unless a section explicitly states otherwise. Keep each field's schema, limits, failure semantics and acceptance evidence here; do not generate or add persisted behavior from implementation convenience. Status is not proof of test execution.

Package-local contract for save_data.py, resume_data.py, save_transfer.py, import_transaction.py and javascript_live_import.py. Keep these requirements beside the owning persistence modules; the repository audit remains a traceability index, not the sole source.

## OG-PERSIST-001 — save_data.py: portable profile/progression *(implemented-unverified baseline)*
- Keep profile/progression data separate from active campaign resume state.
- Validate complete documents before acceptance: supported schema version, exact bool/int distinctions, finite bounded numbers, known unique IDs, allowlists, real calendar dates and cross-player control-binding uniqueness.
- Migrations are explicit and deterministic. Reject unknown future versions and malformed records without overwriting valid existing data or fabricating progression.
- Desktop writes use same-directory temporary files, flush/fsync and atomic replacement; failed writes preserve the previous file and clean temporary files. Browser localStorage is a separate persistence path, not filesystem atomicity.
- save_if_changed distinguishes unchanged data from failure using its return value and last_error; callers must inspect last_error.
- Boss Mode clears, Explorer records, badges, Journal discoveries, cosmetics, accessibility, controls, touch layouts and Tide Trial records stay in validated owning fields. Standalone boss victories never award campaign clears, badges or campaign resume.

## OG-PERSIST-002 — resume_data.py: active-run snapshots *(implemented-unverified baseline)*
- Serialize JSON primitives within the payload ceiling. Validate identity, types, finite values, bounds, known IDs, actor ownership and mode constraints before live mutation.
- Keep campaign/custom resume paths separate; custom resume identity is bound to source-document content. Editing a level invalidates its old run. Tide Trials are not resumable.
- Preserve supported deterministic continuation state without inventing fields absent from source snapshots. Level 17 Black Smoker resume validates and stores the linked core position and elapsed phase time; core velocity, pressure burst windows, thermal exposure/warnings and sonar reveal are transient and reset. The Level 17 phase-active flag is derived from saved elapsed time.
- Co-op snapshots preserve both actors and per-diver survival state. Validate diver indices for solo/co-op and validate breath/surface state before applying either.
- Level 2 predator/prey snapshots must validate roster, species, relationship IDs, hunt ownership/state, event ledger and actors against a fresh authored runtime. Never synthesize a campaign ecosystem where none is authored.
- Desktop writes use temp-file plus atomic replace; browser writes use the dedicated localStorage key. Surface errors through last_error.

## OG-PERSIST-003 — save_transfer.py: platform file adapters *(implemented-unverified baseline)*
- Export complete portable saves without mutating live stores. Desktop replacement is atomic and preserves an existing destination on failure.
- Browser upload/download and desktop path dialogs remain distinct. Validate imported content before store mutation.
- Transfer success is not schema-validation or transaction success; those belong to the import pipeline. Desktop tests do not establish browser acceptance.

## OG-PERSIST-006 — save_transfer.py: bounded and safe transport *(implemented-unverified)*
- All imported/exported text is UTF-8 and at most 1,000,000 bytes. Desktop import reads at most limit+1 bytes before rejecting oversize files; desktop/browser exports reject non-string or oversize content before writing.
- Browser export filename is a non-empty safe basename ending in `.json`; reject slash/backslash path components and ASCII control characters. Browser upload listener requires a callable callback. Browser-only operations fail clearly outside Emscripten; desktop picker operations fail clearly inside it.
- Desktop import/export picker cancellation returns `None`; Tk roots are always destroyed after a dialog. Selected import text must decode as UTF-8. Browser download returns the validated filename after invoking the Pygbag download hook.
- Desktop export writes a temporary file in the destination directory, flushes and fsyncs it, atomically replaces the destination, and removes the temporary file on every failure. An existing valid destination remains untouched if replacement fails.
- Transfer helpers do not parse or authorize save schema, do not mutate save stores and do not claim a successful import transaction; callers validate content and commit through the import transaction.

## OG-PERSIST-004 — import_transaction.py: multi-store commit *(implemented-unverified baseline)*
- Profile and resume stores are independent; there is no cross-file or cross-key atomic transaction. Back up prior raw documents before destructive import where supported.
- Read/check both stores before mutation. Commit resume before profile progression; if a later step fails, attempt to restore every changed store and surface rollback failure.
- Profile-only imports preserve resume. Explicit resume clearing must be rolled back if profile writing fails. A false save_if_changed is a failure only when last_error is set.
- Fake-based rollback tests do not establish real backup-file, os.replace, browser localStorage or rollback failure behavior.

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