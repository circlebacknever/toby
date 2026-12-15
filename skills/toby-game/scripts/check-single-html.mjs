#!/usr/bin/env node
// Check the scripts in a single HTML game without executing them or fetching dependencies.
// Pass --emit out.js to extract the longest inline program for the local test harness.

import { spawnSync } from "node:child_process";
import { readFileSync, writeFileSync } from "node:fs";
import vm from "node:vm";

const [, , file, flag, output] = process.argv;
if (!file || (flag && (flag !== "--emit" || !output))) {
  console.error("usage: node check-single-html.mjs <file.html> [--emit out.js]");
  process.exit(2);
}

// Node versions that gate the module parser need the flag at process startup.
if (!vm.SourceTextModule && !process.execArgv.includes("--experimental-vm-modules")) {
  const child = spawnSync(process.execPath, [
    "--experimental-vm-modules", "--no-warnings", ...process.argv.slice(1),
  ], { stdio: "inherit" });
  process.exit(child.status ?? 1);
}

const html = readFileSync(file, "utf8");
const problems = [];
const programs = [];
const aliases = new Set();
let external = 0;

function attributes(text) {
  const fields = new Map();
  const attribute = /([^\s=]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s]+)))?/g;
  for (const [, name, double, single, bare] of text.matchAll(attribute)) {
    fields.set(name.toLowerCase(), double ?? single ?? bare ?? "");
  }
  return fields;
}

function checkPin(specifier) {
  if (typeof specifier === "string" && specifier.startsWith("https://") && URL.canParse(specifier)) {
    const { pathname } = new URL(specifier);
    if (/(?:@|\/v?)\d+\.\d+\.\d+(?:-[\w.-]+)?(?:\/|$)/.test(pathname)) return;
  }
  problems.push("Expected a pinned HTTPS module URL: " + specifier);
}

function checkMappings(entries, global) {
  if (!entries || typeof entries !== "object" || Array.isArray(entries)) {
    throw Error("Expected an object of module names and URLs");
  }
  for (const [name, url] of Object.entries(entries)) {
    checkPin(url);
    if (global) aliases.add(name);
  }
}

function checkMap(source) {
  const map = JSON.parse(source);
  if (!map || typeof map !== "object" || Array.isArray(map)) throw Error("Expected an object");
  if ("imports" in map) checkMappings(map.imports, true);
  if ("scopes" in map) {
    if (!map.scopes || typeof map.scopes !== "object" || Array.isArray(map.scopes)) {
      throw Error("Expected an object of scopes");
    }
    for (const entries of Object.values(map.scopes)) checkMappings(entries, false);
  }
}

function checkImport(name) {
  if (aliases.has(name)) return;
  for (const prefix of aliases) {
    if (prefix.endsWith("/") && name.startsWith(prefix)) return;
  }
  checkPin(name);
}

function checkProgram(source, type, index) {
  const filename = "script-" + index + ".js";
  if (type === "module") {
    const module = new vm.SourceTextModule(source, { identifier: filename });
    for (const name of module.dependencySpecifiers) checkImport(name);
  } else {
    new vm.Script(source, { filename });
  }
  // The module parser lists static imports. Check literal dynamic imports separately.
  for (const [, name] of source.matchAll(/\bimport\s*\(\s*["']([^"']+)["']/g)) checkImport(name);
}

const tags = /<script\b((?:[^>"']|"[^"]*"|'[^']*')*)>([\s\S]*?)<\/script\s*>/gi;
let index = 0;
for (const [, raw, source] of html.matchAll(tags)) {
  index++;
  const attrs = attributes(raw);
  const type = (attrs.get("type") ?? "").split(";")[0].trim().toLowerCase();
  if (type === "importmap") {
    try {
      checkMap(source);
    } catch (error) {
      problems.push("Invalid importmap in script " + index + ": " + error.message);
    }
    continue;
  }
  if (type && type !== "module" && !/^(text|application)\/(x-)?(java|ecma)script$/.test(type)) continue;
  if (attrs.has("src")) {
    external++;
    checkPin(attrs.get("src"));
    continue;
  }
  if (!source.trim()) continue;
  programs.push(source);
  try {
    checkProgram(source, type, index);
  } catch (error) {
    problems.push("Syntax error in script " + index + ": " + error.message);
  }
}
if (!programs.length) problems.push("Expected an inline game script");

// Literal lookups catch stale handlers. Computed IDs still need a browser check.
const markup = html.replace(tags, "");
const ids = new Set([...markup.matchAll(/\sid\s*=\s*["']([^"']+)["']/gi)].map(m => m[1]));
const reached = new Set();
for (const source of programs) {
  for (const [, id] of source.matchAll(/getElementById\(\s*["']([^"']+)["']/g)) reached.add(id);
  for (const [, id] of source.matchAll(/\$\(\s*["']([A-Za-z][\w-]*)["']/g)) reached.add(id);
  for (const [, id] of source.matchAll(/(?:\$|querySelector(?:All)?)\(\s*["']#([\w-]+)["']/g)) reached.add(id);
}
for (const id of reached) {
  if (!ids.has(id)) problems.push("Missing HTML id for handler #" + id);
}

console.log("inline scripts:", programs.length, " external:", external, " ids:", ids.size, " handler ids:", reached.size);
if (problems.length) {
  console.error(problems.join("\n"));
  process.exit(1);
}
if (output) {
  const game = programs.reduce((a, b) => a.length >= b.length ? a : b);
  writeFileSync(output, game);
}
console.log("Script checks passed.");
