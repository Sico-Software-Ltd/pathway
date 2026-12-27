import adapter from "@sveltejs/adapter-static";
import { sveltekit } from "@sveltejs/kit/vite";
import { vitePreprocess } from "@sveltejs/vite-plugin-svelte";
import { defineConfig } from "vite";

// "/pathway" on GitHub Pages, where the site lives under its repo's name. Empty at the top of a domain.
const base = (process.env["BASE_PATH"] ?? "") as "" | `/${string}`;

export default defineConfig({
	plugins: [
		sveltekit({
			preprocess: vitePreprocess(),
			adapter: adapter({ fallback: "404.html" }),
			paths: { base, relative: false },
			/**
			 * The page may only talk to its own site. Python runs in a worker started from a
			 * blob: URL, which takes on this policy, so code typed or pasted into the editor
			 * can't send anything elsewhere (python.svelte.ts).
			 * "wasm-unsafe-eval" lets Python's WebAssembly start. It doesn't allow eval().
			 */
			csp: {
				mode: "hash",
				directives: {
					"default-src": ["none"],
					"script-src": ["self", "wasm-unsafe-eval"],
					// Svelte sets style attributes (progress widths).
					"style-src": ["self", "unsafe-inline"],
					"img-src": ["self", "data:"],
					"font-src": ["self"],
					"connect-src": ["self"],
					"worker-src": ["blob:"],
					"manifest-src": ["self"],
					"base-uri": ["none"],
					"form-action": ["none"],
					"object-src": ["none"],
				},
			},
		}),
	],
	assetsInclude: ["**/*.zip"],
	server: { port: 5173, strictPort: true },
	build: { target: "es2022" },
});
