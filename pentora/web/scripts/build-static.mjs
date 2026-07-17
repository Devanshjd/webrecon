#!/usr/bin/env node
/**
 * Builds a marketing-only static export for GitHub Pages.
 *
 * Because Next.js `output: export` doesn't support middleware or dynamic API-backed
 * pages, we temporarily remove:
 *  - src/middleware.ts
 *  - src/app/{sign-in,sign-up,dashboard,targets,scans,settings}
 *
 * Files are restored on exit (even on failure) so local development isn't affected.
 *
 * In CI the source is already a fresh checkout so restoration is a nice-to-have,
 * but running locally without restoration would nuke your working tree.
 */
import { execSync } from "node:child_process";
import { existsSync, mkdirSync, renameSync } from "node:fs";
import { rm, cp } from "node:fs/promises";
import { join, resolve } from "node:path";

const ROOT = resolve(process.cwd());
const SRC = join(ROOT, "src");
const APP = join(SRC, "app");
const STASH = join(ROOT, ".static-stash");

const APP_DIRS_TO_STASH = [
  "sign-in", "sign-up",
  "dashboard", "targets", "scans", "settings",
];
const FILES_TO_STASH = [
  { from: join(SRC, "middleware.ts"), to: join(STASH, "middleware.ts") },
  { from: join(APP, "layout.tsx"),    to: join(STASH, "layout.tsx") },
];
// After stashing, copy layout.static.tsx → layout.tsx for the build
const OVERLAYS = [
  { from: join(APP, "layout.static.tsx"), to: join(APP, "layout.tsx") },
];

function log(...args) { console.log("[build-static]", ...args); }

async function stash() {
  if (existsSync(STASH)) await rm(STASH, { recursive: true, force: true });
  mkdirSync(STASH, { recursive: true });
  mkdirSync(join(STASH, "app"), { recursive: true });

  for (const dir of APP_DIRS_TO_STASH) {
    const from = join(APP, dir);
    const to = join(STASH, "app", dir);
    if (existsSync(from)) {
      log(`stashing app/${dir}`);
      renameSync(from, to);
    }
  }
  for (const { from, to } of FILES_TO_STASH) {
    if (existsSync(from)) {
      log(`stashing ${from}`);
      renameSync(from, to);
    }
  }
  for (const { from, to } of OVERLAYS) {
    if (existsSync(from)) {
      log(`overlay ${from} -> ${to}`);
      await cp(from, to);
    }
  }
}

async function restore() {
  if (!existsSync(STASH)) return;
  for (const dir of APP_DIRS_TO_STASH) {
    const from = join(STASH, "app", dir);
    const to = join(APP, dir);
    if (existsSync(from)) renameSync(from, to);
  }
  // remove overlay first (in case an original file is being restored on top)
  for (const { to } of OVERLAYS) {
    if (existsSync(to)) await rm(to, { force: true });
  }
  for (const { from, to } of FILES_TO_STASH) {
    if (existsSync(to)) renameSync(to, from);
  }
  await rm(STASH, { recursive: true, force: true });
  log("restored source tree");
}

process.on("SIGINT", () => restore().finally(() => process.exit(1)));

try {
  await stash();
  log("running next build (STATIC_EXPORT=1)");
  execSync("npx next build", {
    stdio: "inherit",
    env: { ...process.env, STATIC_EXPORT: "1" },
  });
  log("static export written to out/");
} catch (e) {
  log("build failed:", e?.message || e);
  await restore();
  process.exit(1);
}
await restore();
