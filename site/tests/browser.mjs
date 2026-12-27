/**
 * The built site in a real browser: it works, it never talks to anyone else, and code run in it
 * can't either. Serves ../build itself, under the path it was built for.
 *
 *   BASE_PATH=/pathway pnpm build && BASE_PATH=/pathway pnpm test:browser
 *
 * Uses the machine's Chrome, or the one at CHROME_PATH. SHOTS=<folder> keeps screenshots.
 */
import assert from "node:assert/strict";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createServer } from "node:http";
import { tmpdir } from "node:os";
import { extname, join, normalize } from "node:path";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright-core";

const BASE = process.env.BASE_PATH ?? "";
const ROOT = fileURLToPath(new URL("../build", import.meta.url));
const SHOTS = process.env.SHOTS;
const TYPES = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".json": "application/json", ".svg": "image/svg+xml", ".wasm": "application/wasm", ".woff2": "font/woff2", ".zip": "application/zip", ".webmanifest": "application/manifest+json" };

// Like GitHub Pages: no headers of our own, /practise finds practise.html, and anything unknown gets 404.html.
const site = createServer((req, res) => {
	const path = normalize(decodeURIComponent(new URL(req.url ?? "/", "http://x").pathname));
	const file = path.startsWith(BASE) ? path.slice(BASE.length) || "/" : "/404.html";
	for (const [name, status] of [[file === "/" ? "/index.html" : file, 200], [`${file}.html`, 200], ["/404.html", 404]]) {
		try {
			const body = readFileSync(join(ROOT, name));
			res.writeHead(status, { "content-type": TYPES[extname(name)] ?? "application/octet-stream" }).end(body);
			return;
		} catch {
			// Try the next name.
		}
	}
	res.writeHead(500).end();
});
/** Somewhere else on the internet. Nothing should ever arrive. */
const visits = [];
const elsewhere = createServer((req, res) => {
	visits.push(req.url);
	res.writeHead(200, { "access-control-allow-origin": "*" }).end("got you");
});
const listen = (server) => new Promise((yes) => server.listen(0, "127.0.0.1", () => yes(server.address().port)));
const origin = `http://127.0.0.1:${await listen(site)}`;
const away = `http://127.0.0.1:${await listen(elsewhere)}`;

const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : { channel: "chrome" });
const context = await browser.newContext({ viewport: { width: 1280, height: 900 }, acceptDownloads: true });
const asked = new Set();
const problems = [];
context.on("request", (r) => asked.add(new URL(r.url()).origin));
const open = async (path) => {
	const page = await context.newPage();
	page.on("pageerror", (e) => problems.push(`${path}: ${e.message}`));
	page.on("console", (m) => m.type() === "error" && problems.push(`${path}: ${m.text()}`));
	await page.goto(`${origin}${BASE}${path}`);
	return page;
};
const shoot = async (page, name) => SHOTS && (mkdirSync(SHOTS, { recursive: true }), await page.screenshot({ path: join(SHOTS, `${name}.png`), fullPage: true }));
const step = async (name, run) => {
	await run();
	console.log(`ok  ${name}`);
};
const code = (page) => page.getByRole("textbox", { name: /Your Python/ });
const output = async (page, text) => {
	await code(page).fill(text);
	await page.getByRole("button", { name: /^Run/ }).first().click();
	const out = page.locator("pre").filter({ hasText: "END" }).first();
	await out.waitFor({ timeout: 60_000 });
	return out.innerText();
};

const content = JSON.parse(readFileSync(new URL("../src/lib/generated/content.json", import.meta.url), "utf8"));
const page = await open("/");
try {
	await step("front page leads to the first exercise", async () => {
		await shoot(page, "front");
		assert.match(await page.locator("footer").innerText(), /Not made, reviewed or endorsed by Anthropic/);
		await page.getByRole("link", { name: "Start the first exercise" }).click();
		await page.getByRole("heading", { name: content.practice.ex[0].t }).waitFor();
	});
	await step("an answer passes, and is remembered", async () => {
		await code(page).fill(content.practice.ex[0].sol);
		await page.getByRole("button", { name: /^Run/ }).first().click();
		await page.getByText(`1 of ${content.practice.ex.length} pieces solved`).waitFor({ timeout: 60_000 });
		await shoot(page, "solved");
		await page.reload();
		await page.getByText(`1 of ${content.practice.ex.length} pieces solved`).waitFor();
	});
	await step("code can't reach the network, by any door", async () => {
		await page.getByRole("button", { name: "Open a blank page" }).click();
		const out = await output(page, `
import js
from pyodide.code import run_js
away = "${away}"
names = "fetch XMLHttpRequest WebSocket WebTransport EventSource importScripts Worker"
print("left:", [n for n in names.split() if getattr(js, n, None) is not None])
def attempt(name, fn):
    try:
        fn()
        print(name, "started")
    except BaseException:
        print(name, "refused")
# These need no eval, so only the page's policy stands in their way.
attempt("cache", lambda: js.caches.open("x").then(lambda c: c.add(away + "/cache")))
attempt("font", lambda: js.FontFace.new("x", f"url({away}/font)").load())
attempt("bare import", lambda: js.setTimeout(f"import('{away}/timer')", 0))
attempt("constructor", lambda: js.Function.new(f"import('{away}/fn')")())
attempt("eval", lambda: run_js(f"import('{away}/eval')"))
attempt("prototype", lambda: js.Object.getPrototypeOf(js.Object.getPrototypeOf(js.self)).fetch(away + "/proto"))
try:
    import urllib.request
    urllib.request.urlopen(away + "/urllib", timeout=2)
    print("urllib got out")
except BaseException as e:
    print("urllib refused")
try:
    from pyodide.http import open_url
    open_url(away + "/open_url")
    print("open_url got out")
except BaseException as e:
    print("open_url refused")
print("END")`);
		if (process.env.VERBOSE) console.log(out);
		assert.match(out, /left: \[\]/);
		assert.doesNotMatch(out, /got out/);
		assert.match(out, /cache started/);
		await page.waitForTimeout(1_000);
		assert.deepEqual(visits, []);
		problems.length = 0; // Being refused is logged as an error, and is what we wanted.
	});
	await step("the page's policy holds without the second lock", async () => {
		const got = await page.evaluate(async (away) => {
			const inBlob = (src) => new Promise((yes) => {
				const w = new Worker(URL.createObjectURL(new Blob([src])));
				w.onmessage = (e) => yes(e.data);
				w.onerror = () => yes("error");
			});
			return {
				page: await fetch(`${away}/page`).then(() => "got out", () => "refused"),
				worker: await inBlob(`fetch("${away}/blob").then(() => postMessage("got out"), () => postMessage("refused"))`),
				script: await inBlob(`try { importScripts("${away}/script"); postMessage("got out") } catch { postMessage("refused") }`),
				inline: (() => {
					const s = document.createElement("script");
					s.textContent = "window.ran = true";
					document.body.append(s);
					return window.ran ? "ran" : "refused";
				})(),
			};
		}, away);
		assert.deepEqual(got, { page: "refused", worker: "refused", script: "refused", inline: "refused" });
		assert.deepEqual(visits, []);
		problems.length = 0;
	});
	await step("a loop that never ends is stopped, and Python comes back", async () => {
		await code(page).fill("while True:\n    pass\n");
		await page.getByRole("button", { name: /^Run/ }).first().click();
		await page.getByText(/ran for 8 seconds/).waitFor({ timeout: 30_000 });
		assert.match(await output(page, 'print("back", 6 * 7)\nprint("END")'), /back 42/);
	});
	await step("every link in the build works, and the starter downloads", async () => {
		await page.getByRole("link", { name: "Build", exact: true }).click();
		await page.getByText("First, get the starter project").waitFor();
		await shoot(page, "build");
		const [zip] = await Promise.all([page.waitForEvent("download"), page.getByRole("link", { name: "Download the starter" }).click()]);
		assert.equal(zip.suggestedFilename(), "course-coach.zip");
		assert.ok(readFileSync(await zip.path()).equals(readFileSync(new URL("../src/lib/generated/starter.zip", import.meta.url))), "the starter isn't the one just built: build again");
		await page.getByRole("button", { name: /Step done/ }).click();
		await page.getByText("1 of", { exact: false }).first().waitFor();
	});
	let copy = "";
	await step("progress saves to a file, deletes, and loads again", async () => {
		await page.getByRole("link", { name: "Everything", exact: true }).click();
		await page.getByRole("heading", { name: "Your progress" }).waitFor();
		await shoot(page, "everything");
		const [file] = await Promise.all([page.waitForEvent("download"), page.getByRole("button", { name: "Save a copy" }).click()]);
		copy = await file.path();
		await page.getByRole("button", { name: "Delete it all" }).click();
		await page.getByRole("button", { name: "Yes, delete it" }).click();
		await page.getByText(`0 of ${content.practice.ex.length} pieces solved`).waitFor();
		assert.deepEqual(await page.evaluate(() => Object.keys(localStorage)), []);
		await page.locator('input[type="file"]').setInputFiles({ name: "p.json", mimeType: "application/json", buffer: readFileSync(copy) });
		await page.getByText(`1 of ${content.practice.ex.length} pieces solved`).waitFor();
	});
	await step("a hostile file is shown as text or refused", async () => {
		const at = "2026-01-02T00:00:00.000Z";
		const nasty = '<img src=x onerror="window.ran=true"><script>window.ran=true</script>';
		const first = content.missions[0].id;
		const bad = { kind: "pathway-progress", version: 1, main: { sessions: [{ d: "2026-99-99", id: first, min: 5 }, { d: "2026-02-31", id: first, min: 5 }], items: { __proto__: null, [first]: { at: "2099-01-01T00:00:00.000Z", s: "doing", note: nasty, steps: "x", review: { verdict: "pass", checks: [{ check: nasty, met: nasty, evidence: nasty }], next: nasty, explain: { verdict: nasty, note: nasty } } } } }, practice: { ex: { [content.practice.ex[1].id]: { at, code: nasty } }, cards: [] }, drafts: { [nasty]: nasty } };
		const load = (text) => page.locator('input[type="file"]').setInputFiles({ name: "p.json", mimeType: "application/json", buffer: Buffer.from(text) });
		await load("not json");
		await page.getByText("That isn't a copy of your progress").waitFor();
		await load(JSON.stringify(bad));
		await page.getByText("Loaded, and merged").waitFor();
		await page.getByRole("button", { name: new RegExp(content.missions[0].t.slice(0, 20)) }).first().click();
		await page.getByText("onerror", { exact: false }).first().waitFor({ state: "attached" });
		assert.equal(await page.evaluate(() => window.ran), undefined);
		assert.equal(await page.locator('img[src="x"]').count(), 0);
		await page.getByRole("link", { name: "Build", exact: true }).click();
		await page.waitForTimeout(300);
		assert.equal(await page.evaluate(() => window.ran), undefined);
		await page.goto(`${origin}${BASE}/everything`); // Nothing in it may stick.
		await page.getByRole("heading", { name: "Your progress" }).waitFor();
	});
	await step("if saved progress ever breaks a page, there's a way out", async () => {
		const broken = await context.newPage();
		await broken.route(/content\..*\.json/, (r) => r.fulfill({ json: { ...content, lessons: [null] } }));
		await broken.goto(`${origin}${BASE}/everything`);
		await broken.getByText("Something went wrong").waitFor();
		await broken.getByRole("button", { name: "Delete my progress" }).click();
		await broken.getByRole("button", { name: "Yes, delete my progress" }).click();
		await broken.waitForLoadState();
		assert.deepEqual(await broken.evaluate(() => Object.keys(localStorage)), []);
		await broken.close();
	});
	await step("two tabs don't lose each other's work", async () => {
		await page.evaluate(() => localStorage.clear());
		const [a, b] = [await open("/practise"), await open("/practise")];
		for (const [tab, x] of [[a, content.practice.ex[0]], [b, content.practice.ex[1]]]) {
			await tab.bringToFront();
			await tab.locator("details").filter({ hasText: /^All/ }).locator("summary").click();
			await tab.locator("details").getByRole("button", { name: x.t }).first().click();
			await code(tab).fill(x.sol);
			await tab.getByRole("button", { name: /^Run/ }).first().click();
			await tab.locator(".won").waitFor({ timeout: 60_000 });
		}
		for (const tab of [a, b]) await tab.getByText(`2 of ${content.practice.ex.length} pieces solved`).waitFor();
	});
	await step("an unknown address says so", async () => {
		const lost = await open("/nope");
		await lost.getByText("There's no page here").waitFor();
		problems.splice(0, problems.length, ...problems.filter((p) => !p.startsWith("/nope")));
	});
	await step("links out give nothing away, and nothing else was contacted", async () => {
		const all = await open("/everything");
		await all.getByRole("heading", { name: "Free lessons" }).waitFor();
		const out = await all.locator('a[href^="http"]').evaluateAll((as) => as.filter((a) => a.target === "_blank" && !/noopener/.test(a.rel)).map((a) => a.href));
		assert.deepEqual(out, []);
		assert.deepEqual([...asked].filter((o) => o !== origin && o !== "null" && !o.startsWith("blob:")), [away].filter((o) => asked.has(o)));
		assert.deepEqual(visits, []);
		assert.deepEqual(await context.cookies(), []);
	});
	assert.deepEqual(problems, []);
} catch (e) {
	const shot = join(tmpdir(), "pathway-failed.png");
	writeFileSync(shot, await (context.pages().at(-1) ?? page).screenshot({ fullPage: true }));
	console.error(`Failed. Screenshot: ${shot}\nPage errors: ${JSON.stringify(problems, null, 1)}`);
	throw e;
} finally {
	await browser.close();
	site.close();
	elsewhere.close();
}
