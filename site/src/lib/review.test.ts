import { describe, expect, it } from "vitest";
import { readPastedReview, shapeReview } from "./review.js";

describe("reviews", () => {
	it("reads the JSON out of a whole pasted message", () => {
		const r = readPastedReview('Here you go:\n```json\n{"mission":"dev-tools","verdict":"pass","checks":[{"check":"a","met":"yes","evidence":"x.py:3"}],"next":"n"}\n```\nDone.', "dev-tools");
		expect(r).toMatchObject({ verdict: "pass", next: "n", explain: null });
	});
	it("refuses another mission's review, and things that aren't JSON", () => {
		expect(() => readPastedReview('{"mission":"dev-mcp","verdict":"pass"}', "dev-tools")).toThrow(/dev-mcp/);
		for (const bad of ["looks great!", "", "{nope}", "[1]", "null"]) expect(() => readPastedReview(bad, "dev-tools")).toThrow();
	});
	it("can't pass with an item marked no, whatever the verdict says", () => {
		expect(shapeReview({ verdict: "pass", checks: [{ check: "a", met: "no" }] }).verdict).toBe("revise");
	});
	it("keeps only the fields it knows, as text of a sensible length", () => {
		const r = shapeReview({ verdict: "pass", evil: 1, checks: [{ check: "x".repeat(9_999), met: "<img>", evidence: { a: 1 }, more: 1 }], next: ["y"] });
		expect(Object.keys(r).sort()).toEqual(["at", "checks", "explain", "next", "verdict"]);
		expect(Object.keys(r.checks[0] ?? {}).sort()).toEqual(["check", "evidence", "met"]);
		expect(r.checks[0]?.met).toBe("unknown");
		expect(r.checks[0]?.check.length).toBeLessThan(1_000);
		for (const v of [r.checks[0]?.evidence, r.next]) expect(typeof v).toBe("string");
	});
});
