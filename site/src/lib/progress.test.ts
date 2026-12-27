import { describe, expect, it } from "vitest";
import { emptyMain, mergeMain, mergePractice, readBackup, readMain, readPractice, writeBackup, type Main } from "./progress.js";

const T1 = "2026-01-01T10:00:00.000Z";
const T2 = "2026-01-02T10:00:00.000Z";

describe("merging two copies", () => {
	it("keeps the newest version of each entry, in either order", () => {
		const one: Main = { items: { a: { s: "doing", at: T1 }, b: { s: "done", at: T2 } }, sessions: [{ d: "2026-01-01", id: "a", min: 25 }] };
		const two: Main = { items: { a: { s: "done", at: T2 }, c: { note: "x", at: T1 } }, sessions: [{ d: "2026-01-01", id: "a", min: 25 }, { d: "2026-01-02", id: "b", min: 10 }] };
		for (const m of [mergeMain(one, two), mergeMain(two, one)]) {
			expect(m.items).toEqual({ a: { s: "done", at: T2 }, b: { s: "done", at: T2 }, c: { note: "x", at: T1 } });
			expect(m.sessions).toHaveLength(2);
		}
	});
	it("never un-solves an exercise", () => {
		const solved = { ex: { x: { at: T1, done: "2026-01-01" } }, cards: {} };
		const newer = { ex: { x: { at: T2, runs: 3 } }, cards: {} };
		for (const m of [mergePractice(solved, newer), mergePractice(newer, solved)]) expect(m.ex["x"]).toMatchObject({ at: T2, runs: 3, done: "2026-01-01" });
	});
});

describe("reading a file someone was sent", () => {
	it("rebuilds every field, and drops what it doesn't know", () => {
		const m = readMain({
			extra: 1,
			items: {
				good: { at: T1, s: "done", steps: [true, "true", 1], note: "n".repeat(5_000), evil: "<img>", review: { verdict: "pass", checks: "no", evil: 1 } },
				"bad id!": { at: T1 }, untimed: { s: "done" }, nope: 3, odd: { at: T1, s: "<b>", steps: {}, note: 4, review: 5 },
			},
			sessions: [{ d: "yesterday", id: "a", min: 5 }, { d: "2026-01-01", id: "a", min: 25, extra: 1 }, { d: "2026-01-01", id: "a", min: -5 }, null],
		});
		expect(Object.keys(m)).toEqual(["items", "sessions"]);
		expect(Object.keys(m.items)).toEqual(["good", "odd"]);
		expect(Object.keys(m.items["good"] ?? {}).sort()).toEqual(["at", "note", "review", "s", "steps"]);
		expect(m.items["good"]?.steps).toEqual([true, false, false]);
		expect(m.items["good"]?.note).toHaveLength(1_000);
		expect(m.items["good"]?.review).toMatchObject({ checks: [] });
		expect(m.items["odd"]).toEqual({ at: T1 });
		expect(m.sessions).toEqual([{ d: "2026-01-01", id: "a", min: 25 }]);
		const p = readPractice({ ex: { x: { at: T1, runs: "9", hints: 2, code: 5, done: "soon", said: "yes", seen: true } }, cards: { c: { at: T1, box: 99, due: "2026-01-01" }, d: { at: T1, box: 1, due: "2026-01-01", z: 1 } } });
		expect(p).toEqual({ ex: { x: { at: T1, hints: 2, seen: true } }, cards: { d: { at: T1, box: 1, due: "2026-01-01" } } });
	});
	it("can't be used to reach an object's prototype", () => {
		const m = readMain(JSON.parse(`{"items":{"__proto__":{"at":"${T1}","s":"done"},"constructor":{"at":"${T1}","s":"done"}}}`));
		expect(Object.getPrototypeOf(m.items)).toBe(Object.prototype);
		expect(({} as Record<string, unknown>)["s"]).toBeUndefined();
		expect(Object.keys(m.items)).toEqual(["constructor"]);
	});
	it("won't let a time from the future beat everything after it", () => {
		expect((readMain({ items: { a: { at: "9999-01-01T00:00:00.000Z", s: "done" } } }).items["a"]?.at ?? "") <= new Date().toISOString()).toBe(true);
	});
	it("keeps a silly file from filling the browser", () => {
		const items = Object.fromEntries(Array.from({ length: 9_000 }, (_, i) => [`a${i}`, { at: T1 }]));
		expect(Object.keys(readMain({ items }).items)).toHaveLength(500);
	});
	it("refuses days that don't exist", () => {
		for (const d of ["2026-99-99", "2026-02-31", "0000-00-00", "2026-1-1"]) {
			expect(readMain({ sessions: [{ d, id: "a", min: 5 }] }).sessions).toEqual([]);
			expect(readPractice({ ex: { x: { at: T1, done: d } }, cards: { c: { at: T1, box: 1, due: d } } })).toEqual({ ex: { x: { at: T1 } }, cards: {} });
		}
	});
	it("copes with things that aren't progress at all", () => {
		for (const v of [null, "x", 3, [], { items: [], sessions: {} }]) expect(readMain(v)).toEqual(emptyMain());
		for (const text of ["", "hello", "null", "[]", "{}", '{"kind":"other"}']) expect(() => readBackup(text, new Set())).toThrow(/isn't a copy/);
	});
	it("gives back what was saved", () => {
		const b = { main: { items: { a: { at: T1, s: "done" as const } }, sessions: [] }, practice: { ex: { x: { at: T1, code: "print(1)" } }, cards: {} }, drafts: { y: "z = 1" } };
		expect(readBackup(writeBackup(b), new Set(["a", "x", "y"]))).toEqual(b);
		expect(readBackup(writeBackup(b), new Set(["a"]))).toEqual({ main: b.main, practice: { ex: {}, cards: {} }, drafts: {} });
	});
});
