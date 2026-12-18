#!/usr/bin/env node
/**
 * Export source-authored gameplay contracts for the Pygame drift tests.
 *
 * Run from the repository root:
 *   node --experimental-default-type=module tools/export-puzzle-data-parity.mjs \
 *     > ports/pygame/tests/fixtures/puzzle-data-parity.json
 *
 * Python tests consume the checked-in JSON. CI refreshes it from the current
 * JavaScript sources before pytest, so a source edit cannot leave a stale
 * fixture silently validating an old contract.
 */
import { createHash } from "node:crypto";
import { readFile } from "node:fs/promises";
import { fileURLToPath, pathToFileURL } from "node:url";
import { dirname, resolve } from "node:path";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const paths = {
  puzzle: "src/worlds/puzzle-data.js",
  layouts: "src/worlds/level-data.js",
  bosses: "src/enemies/bosses.js",
};

async function gitBlobSha(relativePath) {
  const workingCopy = await readFile(resolve(root, relativePath), "utf8");
  const bytes = Buffer.from(workingCopy.replace(/\r\n/g, "\n"), "utf8");
  return createHash("sha1")
    .update(Buffer.from(`blob ${bytes.length}\0`))
    .update(bytes)
    .digest("hex");
}

const [sourceBlobSha, layoutBlobSha, bossBlobSha] = await Promise.all([
  gitBlobSha(paths.puzzle),
  gitBlobSha(paths.layouts),
  gitBlobSha(paths.bosses),
]);

// The repository's browser source is native ESM but intentionally has no
// package.json solely to configure Node. Invoke with
// --experimental-default-type=module so the reference modules load unchanged.
const [
  { PUZZLE_LEVELS, BONUS_PUZZLE_LEVELS, FINAL_CONVERGENCE_PUZZLE },
  { AUTHORED_LEVELS },
  { BOSS_DEFS, DEFEAT_ANIMATION_DURATION },
] = await Promise.all([
  import(pathToFileURL(resolve(root, paths.puzzle)).href),
  import(pathToFileURL(resolve(root, paths.layouts)).href),
  import(pathToFileURL(resolve(root, paths.bosses)).href),
]);

const campaignPuzzles = {};
const campaignActors = {};
for (const [key, level] of Object.entries(PUZZLE_LEVELS)) {
  const number = Number(key);
  if (!Number.isInteger(number) || number < 1 || number > 21) continue;
  const constants = {};
  if (Number.isFinite(level.sonarRange)) constants.sonar_range = level.sonarRange;
  campaignPuzzles[number] = {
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
  campaignActors[number] = {
    schools: level.schools ?? [],
    companions: level.companions ?? [],
    light_network: level.lightNetwork ?? null,
    entity_groups: level.entityGroups ?? [],
    phases: level.phases ?? [],
  };
}

const campaignLayouts = {};
for (const layout of AUTHORED_LEVELS) {
  campaignLayouts[layout.number] = {
    platforms: (layout.platforms ?? []).map(({ id, x, y, w, h, oneWay }) => ({
      id, x, y, w, h, one_way: oneWay,
    })),
    hazards: (layout.hazards ?? []).map(({ id, type, x, y, w, h }) => ({
      id, type, x, y, w, h,
    })),
    decorations: (layout.decorations ?? []).map(({ type, x, y, scale }) => ({
      type, x, y, scale,
    })),
    enemy_spawn_points: (layout.enemySpawnPoints ?? []).map(({ x, y, platform }) => ({
      x, y, platform,
    })),
  };
}

const bonusPuzzles = {};
const bonusActors = {};
for (const [key, level] of Object.entries(BONUS_PUZZLE_LEVELS)) {
  const stage = Number(key);
  if (!Number.isInteger(stage) || stage < 1 || stage > 7) continue;
  bonusPuzzles[stage] = {
    id: level.id,
    title: level.title,
    device_ids: (level.devices ?? []).map((device) => device.id),
    required: (level.required ?? []).map(({ deviceId, value }) => ({
      device_id: deviceId,
      value,
    })),
    sequence: level.sequence ?? [],
  };
  bonusActors[stage] = {
    schools: level.schools ?? [],
    companions: level.companions ?? [],
    light_network: level.lightNetwork ?? null,
    phases: level.phases ?? [],
  };
}

const phaseRecords = {
  campaign_17: campaignActors[17]?.phases ?? [],
  echo_3: bonusActors[3]?.phases ?? [],
  echo_6: bonusActors[6]?.phases ?? [],
};

const output = {
  format_version: 2,
  source_path: paths.puzzle,
  source_blob_sha: sourceBlobSha,
  source_blob_shas: {
    [paths.puzzle]: sourceBlobSha,
    [paths.layouts]: layoutBlobSha,
    [paths.bosses]: bossBlobSha,
  },
  levels: campaignPuzzles,
  campaign_layouts: campaignLayouts,
  campaign_actors: campaignActors,
  bonus_levels: bonusPuzzles,
  bonus_actors: bonusActors,
  final_convergence: {
    id: FINAL_CONVERGENCE_PUZZLE.id,
    title: FINAL_CONVERGENCE_PUZZLE.title,
    device_ids: (FINAL_CONVERGENCE_PUZZLE.devices ?? []).map((device) => device.id),
    required: (FINAL_CONVERGENCE_PUZZLE.required ?? []).map(({ deviceId, value }) => ({
      device_id: deviceId,
      value,
    })),
    sequence: FINAL_CONVERGENCE_PUZZLE.sequence ?? [],
    light_network: FINAL_CONVERGENCE_PUZZLE.lightNetwork ?? null,
    phases: FINAL_CONVERGENCE_PUZZLE.phases ?? [],
  },
  boss_definitions: BOSS_DEFS,
  defeat_animation_duration: DEFEAT_ANIMATION_DURATION,
  phase_records: phaseRecords,
};
process.stdout.write(JSON.stringify(output, null, 2) + "\n");
