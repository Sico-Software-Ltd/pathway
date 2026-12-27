/** The page's side of Python: starts the worker once, and stops it when code won't finish. */
import { asset } from "$app/paths";
import type { PlayResult, ReadResult, RunResult } from "./types.js";

/** Checked against the installed package by scripts/copy-python.mjs. */
export const PYODIDE_VERSION = "0.28.3";
const BYTES = 11_200_000;
const LIMIT_MS = 8_000;

interface Job {
	yes: (v: never) => void;
	no: (e: Error) => void;
}
interface Runtime {
	readonly worker: Worker;
	readonly ready: Promise<void>;
	readonly jobs: Map<number, Job>;
	stop: (why: string) => void;
}

export const python = $state({ up: false, starting: false, percent: 0 });
let runtime: Runtime | null = null;
let files: Record<string, string> = {};
let n = 0;

export function setPythonFiles(py: Record<string, string>): void {
	files = py;
}

/**
 * A worker loaded straight from the site would run with no content policy at all, because a
 * static host can't send one. One started from a blob: URL takes on the page's: Python can
 * load itself from this site and reach nothing else.
 */
function newWorker(): Worker {
	const from = new URL(asset("py-worker.js"), location.origin).href;
	const url = URL.createObjectURL(new Blob([`importScripts(${JSON.stringify(from)});`], { type: "text/javascript" }));
	const worker = new Worker(url);
	// It has fetched the script by the time it first answers.
	worker.addEventListener("message", () => URL.revokeObjectURL(url), { once: true });
	return worker;
}

export function startPython(): Runtime {
	if (runtime) return runtime;
	const worker = newWorker();
	const jobs = new Map<number, Job>();
	let yes!: () => void;
	let no!: (e: Error) => void;
	const ready = new Promise<void>((a, b) => ((yes = a), (no = b)));
	ready.catch(() => {});
	const me: Runtime = {
		worker, ready, jobs,
		stop(why) {
			if (runtime === me) {
				runtime = null;
				Object.assign(python, { up: false, starting: false, percent: 0 });
			}
			worker.terminate();
			no(new Error(why));
			for (const j of jobs.values()) j.no(new Error(why));
			jobs.clear();
		},
	};
	worker.onmessage = ({ data }: MessageEvent<{ got?: number; ready?: true; dead?: string; id?: number; res?: never; fail?: string }>) => {
		if (data.got !== undefined) python.percent = Math.min(99, Math.round((data.got / BYTES) * 100));
		else if (data.ready) {
			Object.assign(python, { up: true, starting: false, percent: 100 });
			yes();
		} else if (data.dead !== undefined) me.stop(data.dead);
		else if (data.id !== undefined) {
			const job = jobs.get(data.id);
			jobs.delete(data.id);
			if (data.fail !== undefined) job?.no(new Error(data.fail));
			else job?.yes(data.res as never);
		}
	};
	worker.onerror = (e) => me.stop(e.message || "Python stopped");
	Object.assign(python, { up: false, starting: true, percent: 0 });
	worker.postMessage({ boot: { base: new URL(`${asset("py-worker.js").replace("py-worker.js", "")}pyodide/${PYODIDE_VERSION}/`, location.origin).href, files: $state.snapshot(files) } });
	return (runtime = me);
}

async function ask<T>(job: "run" | "play" | "read", args: Record<string, unknown>, limit: number, tooLong: T): Promise<T> {
	const me = startPython();
	await me.ready;
	const id = ++n;
	return new Promise<T>((yes, no) => {
		const t = setTimeout(() => {
			me.jobs.delete(id);
			me.stop("stopped");
			startPython();
			yes(tooLong);
		}, limit);
		me.jobs.set(id, {
			yes: (v) => (clearTimeout(t), yes(v)),
			no: (e) => (clearTimeout(t), no(e)),
		});
		me.worker.postMessage({ id, job, args });
	});
}

const stuck = (plain: string) => ({ kind: "TooLong", line: null, plain, raw: "" });
const LOOP = "Your code ran for 8 seconds without finishing, so I stopped it. Look for a loop that never ends: something inside it has to change, or return.";

export const runChecks = (code: string, checks: string): Promise<RunResult> => ask("run", { code, checks }, LIMIT_MS, { out: "", error: stuck(LOOP), checks: [] });
export const play = (code: string, example: string, trace: boolean): Promise<PlayResult> => ask("play", { code, example, trace }, LIMIT_MS, { out: "", error: stuck(LOOP), steps: [], full: false });
export const readLines = (code: string): Promise<ReadResult> => ask("read", { code }, LIMIT_MS, { rows: [], error: null });
