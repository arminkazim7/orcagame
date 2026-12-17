#!/usr/bin/env node
/**
 * Export the source-authored campaign puzzle contract for the Pygame drift test.
 *
 * Run from the repository root:
 *   node --experimental-default-type=module tools/export-puzzle-data-parity.mjs \
 *     > ports/pygame/tests/fixtures/puzzle-data-parity.json
 *
 * The Python test reads only the checked-in JSON; Node is needed only when
 * deliberately refreshing this reference after a JavaScript puzzle-data change.
 */
import { createHash } from "node:crypto";
import { readFile } from "node:fs/promises";
import { fileURLToPath, pathToFileURL } from "node:url";
import { dirname, resolve } from "node:path";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const sourcePath = resolve(root, "src/worlds/puzzle-data.js");
const sourceBytes = await readFile(sourcePath);
const sourceText = sourceBytes.toString("utf8");
const sourceBlobSha = createHash("sha1")
  .update(Buffer.from(`blob ${sourceBytes.length}\0`))
  .update(sourceBytes)
  .digest("hex");

// The repository's browser source is native ESM but intentionally has no
// package.json solely to configure Node. Invoke this script with
// --experimental-default-type=module so the reference module loads unchanged.
const { PUZZLE_LEVELS } = await import(pathToFileURL(sourcePath).href);

const levels = {};
for (const [key, level] of Object.entries(PUZZLE_LEVELS)) {
  const number = Number(key);
  if (!Number.isInteger(number) || number < 1 || number > 21) continue;
  const constants = {};
  if (Number.isFinite(level.sonarRange)) constants.sonar_range = level.sonarRange;
  if (Number.isFinite(level.bossWeakness?.windowMs)) {
    constants.boss_weakness_window_ms = level.bossWeakness.windowMs;
  }
  if (level.gateTarget && Number.isFinite(level.gateTarget.x) &&
      Number.isFinite(level.gateTarget.y)) {
    constants.gate_target = [level.gateTarget.x, level.gateTarget.y];
  }
  levels[number] = {
    id: level.id,
    title: level.title,
    device_ids: (level.devices ?? []).map((device) => device.id),
    required: (level.required ?? []).map(({ deviceId, value }) => ({
      device_id: deviceId,
      value,
    })),
    sequence: level.sequence ?? [],
    constants,
  };
}

const output = {
  format_version: 1,
  source_path: "src/worlds/puzzle-data.js",
  source_blob_sha: sourceBlobSha,
  levels,
};
process.stdout.write(JSON.stringify(output, null, 2) + "\n");
