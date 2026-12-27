/**
 * Python for the browser: copy the runtime out of the `pyodide` package (npm checked its
 * hash against pnpm-lock.yaml) into static/, under its version. ~12 MB, never committed.
 */
import { copyFileSync, mkdirSync, readFileSync, readdirSync, realpathSync, rmSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const from = dirname(fileURLToPath(import.meta.resolve("pyodide/package.json")));
const { version } = JSON.parse(readFileSync(join(from, "package.json"), "utf8"));
const root = join(here, "..", "static", "pyodide");
const to = join(root, version);

const expected = /PYODIDE_VERSION = "([^"]+)"/.exec(readFileSync(join(here, "..", "src", "lib", "python.svelte.ts"), "utf8"))?.[1];
if (expected !== version) throw new Error(`src/lib/python.svelte.ts loads Pyodide ${expected}, but the package is ${version}: change PYODIDE_VERSION to match`);

mkdirSync(to, { recursive: true });
for (const old of readdirSync(root)) if (old !== version) rmSync(join(root, old), { recursive: true });
for (const file of ["pyodide.js", "pyodide.asm.js", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json"]) {
	copyFileSync(join(from, file), join(to, file));
}

// Everyone whose work the built site carries, in one file it serves.
const site = join(here, "..");
const text = (path) => readFileSync(path, "utf8").trim();
/** A package svelte depends on: pnpm keeps them side by side. */
const near = (name) => {
	const dir = join(realpathSync(join(site, "node_modules/svelte")), "..", name);
	return join(dir, readdirSync(dir).find((f) => /^licen[cs]e/i.test(f)));
};
const parts = [
	["Pathway: code (MIT). The writing is CC BY 4.0: https://creativecommons.org/licenses/by/4.0/", join(site, "../LICENSE")],
	["Red Hat fonts (SIL Open Font License 1.1)", join(site, "src/lib/fonts/OFL.txt")],
	["Svelte (MIT)", join(site, "node_modules/svelte/LICENSE.md")],
	["SvelteKit (MIT)", join(site, "node_modules/@sveltejs/kit/LICENSE")],
	["clsx (MIT)", near("clsx")],
	["devalue (MIT)", near("devalue")],
	["esm-env (MIT)", near("esm-env")],
	[`Pyodide ${version} (Mozilla Public License 2.0), unmodified. Source: https://github.com/pyodide/pyodide/tree/${version}`, join(site, "licenses/pyodide-MPL-2.0.txt")],
	["Python and its standard library, inside Pyodide", join(site, "licenses/python-PSF.txt")],
	["Emscripten's runtime, inside Pyodide", join(site, "licenses/emscripten-MIT.txt")],
];
const rule = "=".repeat(80);
writeFileSync(join(site, "static", "licenses.txt"), parts.map(([name, path]) => `${rule}\n${name}\n${rule}\n\n${text(path)}\n`).join("\n\n"));
