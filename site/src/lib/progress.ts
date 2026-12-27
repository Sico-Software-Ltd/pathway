/**
 * Progress: two documents, merged entry by entry with the newest version of each winning, so two
 * tabs, or this browser and a saved copy, can't lose each other's work.
 */
import { shapeReview } from "./review.js";

export type Status = "todo" | "doing" | "done" | "self" | "known" | "skip";
export interface Review {
	at: string; verdict: "pass" | "revise";
	checks: { check: string; met: "yes" | "partial" | "no" | "unknown"; evidence: string }[];
	explain: { verdict: "solid" | "shaky" | "gap"; note: string } | null; next: string;
}
export interface Item { s?: Status; steps?: boolean[]; note?: string; review?: Review | null; at: string }
export interface Session { d: string; id: string; min: number }
export interface Main { items: Record<string, Item>; sessions: Session[] }

export interface ExProgress { at: string; runs?: number; hints?: number; seen?: boolean; code?: string; done?: string | null; predicted?: boolean; said?: boolean }
export interface CardProgress { at: string; box: number; due: string }
export interface Practice { ex: Record<string, ExProgress>; cards: Record<string, CardProgress> }

export const emptyMain = (): Main => ({ items: {}, sessions: [] });
export const emptyPractice = (): Practice => ({ ex: {}, cards: {} });

const newer = <T extends { at: string }>(a: Record<string, T>, b: Record<string, T>): Record<string, T> => {
	const out = { ...a };
	for (const [id, v] of Object.entries(b)) {
		const have = out[id];
		if (!have || v.at > have.at) out[id] = v;
	}
	return out;
};

export function mergeMain(a: Main, b: Main): Main {
	const seen = new Set<string>();
	const sessions = [...a.sessions, ...b.sessions].filter((s) => {
		const k = `${s.d}|${s.id}|${s.min}`;
		return seen.has(k) ? false : (seen.add(k), true);
	});
	return { items: newer(a.items, b.items), sessions };
}

/** As above, except that solving an exercise is never undone by a newer entry that hadn't heard about it. */
export function mergePractice(a: Practice, b: Practice): Practice {
	const ex = newer(a.ex, b.ex);
	for (const id of Object.keys(ex)) {
		const done = a.ex[id]?.done || b.ex[id]?.done;
		const v = ex[id];
		if (v && done && !v.done) ex[id] = { ...v, done };
	}
	return { ex, cards: newer(a.cards, b.cards) };
}

/** Everything that's kept, as it goes into a saved copy. */
export interface Backup { main: Main; practice: Practice; drafts: Record<string, string> }

// ---- Reading what was kept, or a file someone was sent. Nothing is trusted: every field is checked and rebuilt. ----
type Fields = Record<string, unknown>;
const isObj = (v: unknown): v is Fields => !!v && typeof v === "object" && !Array.isArray(v);
const ID = /^[a-z0-9][a-z0-9_-]{0,63}$/i;
const DAY = /^\d{4}-\d\d-\d\d$/;
const TIME = /^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(\.\d{1,3})?Z$/;
const STATUSES: readonly Status[] = ["todo", "doing", "done", "self", "known", "skip"];
/** Far more than the course has, and few enough that a silly file can't fill the browser. */
const MOST = 500;
const LONGEST_NOTE = 1_000;
export const LONGEST_CODE = 20_000;

/** A real day: 2026-02-31 looks like one, and a page that does sums with it would fall over. */
const day = (v: unknown): v is string => {
	if (typeof v !== "string" || !DAY.test(v)) return false;
	const t = new Date(`${v}T00:00:00Z`);
	return !Number.isNaN(t.getTime()) && t.toISOString().startsWith(v);
};
const count = (v: unknown, most: number): v is number => typeof v === "number" && Number.isInteger(v) && v >= 0 && v <= most;
/** A time from the future would beat every later change, so it becomes now. */
function when(v: unknown): string | null {
	if (typeof v !== "string" || !TIME.test(v) || Number.isNaN(Date.parse(v))) return null;
	const now = new Date().toISOString();
	return v > now ? now : v;
}
function entries<T>(v: unknown, read: (x: Fields, at: string) => T | null): Record<string, T> {
	const out: [string, T][] = [];
	for (const [id, x] of Object.entries(isObj(v) ? v : {}).slice(0, MOST)) {
		if (!ID.test(id) || !isObj(x)) continue;
		const at = when(x["at"]);
		const got = at && read(x, at);
		if (got) out.push([id, got]);
	}
	return Object.fromEntries(out);
}

function readItem(x: Fields, at: string): Item {
	const item: Item = { at };
	if (STATUSES.includes(x["s"] as Status)) item.s = x["s"] as Status;
	if (Array.isArray(x["steps"])) item.steps = x["steps"].slice(0, 30).map((s) => s === true);
	if (typeof x["note"] === "string") item.note = x["note"].slice(0, LONGEST_NOTE);
	if (isObj(x["review"])) item.review = shapeReview(x["review"], new Date(when(x["review"]["at"]) ?? at));
	return item;
}
function readEx(x: Fields, at: string): ExProgress {
	const ex: ExProgress = { at };
	if (count(x["runs"], 1e6)) ex.runs = x["runs"];
	if (count(x["hints"], 20)) ex.hints = x["hints"];
	if (typeof x["code"] === "string") ex.code = x["code"].slice(0, LONGEST_CODE);
	if (day(x["done"])) ex.done = x["done"];
	for (const k of ["seen", "predicted", "said"] as const) if (x[k] === true) ex[k] = true;
	return ex;
}

export function readMain(v: unknown): Main {
	const o = isObj(v) ? v : {};
	const sessions = (Array.isArray(o["sessions"]) ? o["sessions"].slice(-5_000) : []).flatMap((s: unknown) => {
		if (!isObj(s)) return [];
		const { d, id, min } = s;
		return day(d) && typeof id === "string" && ID.test(id) && count(min, 600) && min > 0 ? [{ d, id, min }] : [];
	});
	return { items: entries(o["items"], readItem), sessions };
}
export function readPractice(v: unknown): Practice {
	const o = isObj(v) ? v : {};
	return {
		ex: entries(o["ex"], readEx),
		cards: entries(o["cards"], (x, at): CardProgress | null => (count(x["box"], 20) && day(x["due"]) ? { at, box: x["box"], due: x["due"] } : null)),
	};
}
export function readDrafts(v: unknown): Record<string, string> {
	return Object.fromEntries(Object.entries(isObj(v) ? v : {}).slice(0, MOST).flatMap(([id, code]) => (ID.test(id) && typeof code === "string" ? [[id, code.slice(0, LONGEST_CODE)]] : [])));
}

const KIND = "pathway-progress";
export const LARGEST_FILE = 2_000_000;
export const writeBackup = (b: Backup): string => JSON.stringify({ kind: KIND, version: 1, ...b });
/** `known` is every id in the course: anything else in the file is left behind. */
export function readBackup(text: string, known: ReadonlySet<string>): Backup {
	let v: unknown;
	try {
		v = JSON.parse(text);
	} catch {
		v = null;
	}
	if (!isObj(v) || v["kind"] !== KIND) throw new Error("That isn't a copy of your progress from this site.");
	const ours = <T>(o: Record<string, T>): Record<string, T> => Object.fromEntries(Object.entries(o).filter(([id]) => known.has(id)));
	const main = readMain(v["main"]);
	const practice = readPractice(v["practice"]);
	return {
		main: { items: ours(main.items), sessions: main.sessions.filter((s) => known.has(s.id)) },
		practice: { ex: ours(practice.ex), cards: ours(practice.cards) },
		drafts: ours(readDrafts(v["drafts"])),
	};
}
