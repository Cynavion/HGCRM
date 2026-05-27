#!/usr/bin/env node
/**
 * Copy only the Lucide icons actually referenced by templates into
 * static/icons/, and prune any that are no longer used.
 *
 * Scans templates/ for `{% icon "name" ... %}` usages, copies the matching
 * node_modules/lucide-static/icons/<name>.svg, and removes orphaned ones.
 * Exits non-zero (with a clear message) if a referenced icon doesn't exist
 * in Lucide, so typos surface immediately.
 *
 * Run:  npm run sync-icons
 */
import { readdirSync, readFileSync, writeFileSync, mkdirSync, existsSync, rmSync } from 'node:fs';
import { join, extname } from 'node:path';

const ROOT = process.cwd();
const TEMPLATES = join(ROOT, 'templates');
const SRC = join(ROOT, 'node_modules', 'lucide-static', 'icons');
const DEST = join(ROOT, 'static', 'icons');

const ICON_RE = /\{%\s*icon\s+["']([a-z0-9-]+)["']/g;

function walkHtml(dir) {
    const out = [];
    for (const entry of readdirSync(dir, { withFileTypes: true })) {
        const p = join(dir, entry.name);
        if (entry.isDirectory()) out.push(...walkHtml(p));
        else if (extname(entry.name) === '.html') out.push(p);
    }
    return out;
}

const used = new Set();
for (const file of walkHtml(TEMPLATES)) {
    const text = readFileSync(file, 'utf8');
    for (const m of text.matchAll(ICON_RE)) used.add(m[1]);
}

mkdirSync(DEST, { recursive: true });

const missing = [];
let copied = 0;
for (const name of used) {
    const src = join(SRC, `${name}.svg`);
    if (!existsSync(src)) { missing.push(name); continue; }
    writeFileSync(join(DEST, `${name}.svg`), readFileSync(src));
    copied++;
}

let pruned = 0;
for (const f of readdirSync(DEST)) {
    if (extname(f) === '.svg' && !used.has(f.slice(0, -4))) {
        rmSync(join(DEST, f));
        pruned++;
    }
}

console.log(`lucide: ${used.size} referenced · ${copied} copied · ${pruned} pruned → static/icons/`);

if (missing.length) {
    console.error(`\n✗ Unknown Lucide icon name(s): ${missing.join(', ')}`);
    console.error(`  Browse valid names at https://lucide.dev/icons/`);
    process.exit(1);
}
