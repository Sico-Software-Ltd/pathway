/**
 * Python, away from the page so a runaway loop can be stopped. A plain worker
 * script (not bundled) because Pyodide loads itself with importScripts.
 *
 * In:  {boot: {base, files}} once, then {id, job, args}
 * Out: {got: bytes}, {ready} or {dead: why}, then {id, res} or {id, fail}
 */
"use strict";
let harness = null;
let reader = null;

// Count bytes as they arrive, for the progress line.
const plainFetch = self.fetch.bind(self);
let got = 0;
self.fetch = async (url, options) => {
	const res = await plainFetch(url, options);
	if (!res.ok || !res.body) return res;
	const count = new TransformStream({
		transform(chunk, out) {
			got += chunk.length;
			postMessage({ got });
			out.enqueue(chunk);
		},
	});
	return new Response(res.body.pipeThrough(count), { headers: res.headers, status: res.status });
};

const jobs = {
	run: ({ code, checks }) => harness.run_json(code, checks),
	play: ({ code, example, trace }) => harness.play_json(code, example || "", !!trace),
	read: ({ code }) => reader.read_json(code),
};

let booted = null;
async function boot({ base, files }) {
	importScripts(`${base}pyodide.js`);
	const py = await self.loadPyodide({ indexURL: base });
	for (const [name, text] of Object.entries(files)) py.FS.writeFile(`/home/pyodide/${name}`, text);
	py.runPython("import sys; sys.path.insert(0, '/home/pyodide'); import harness, reader");
	harness = py.pyimport("harness");
	reader = py.pyimport("reader");
	// Python is in, so nothing here needs the network again. The page's content policy already
	// keeps this worker to its own site; this is the second lock (`import js` reaches these names).
	for (const name of ["fetch", "XMLHttpRequest", "WebSocket", "WebSocketStream", "WebTransport", "EventSource", "importScripts", "Worker"]) {
		for (let o = self; o; o = Object.getPrototypeOf(o)) delete o[name];
		Object.defineProperty(self, name, { value: undefined });
	}
}

onmessage = async ({ data }) => {
	if (data.boot) {
		booted = boot(data.boot);
		booted.then(
			() => postMessage({ ready: true }),
			(e) => postMessage({ dead: String((e && e.message) || e) }),
		);
		return;
	}
	try {
		await booted;
		postMessage({ id: data.id, res: JSON.parse(jobs[data.job](data.args)) });
	} catch (e) {
		postMessage({ id: data.id, fail: String((e && e.message) || e) });
	}
};
