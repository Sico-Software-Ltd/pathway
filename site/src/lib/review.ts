import type { Review } from "./progress.js";

const str = (v: unknown, max: number): string => String(v ?? "").slice(0, max);
const pick = <T extends string>(v: unknown, from: readonly T[], other: T): T => (from.includes(v as T) ? (v as T) : other);

/** One shape for every review, pasted or read back from storage. A review can't pass with an item marked "no". */
export function shapeReview(raw: unknown, now = new Date()): Review {
	if (!raw || typeof raw !== "object" || Array.isArray(raw)) throw new Error("That isn't a review.");
	const r = raw as Record<string, unknown>;
	const checks = (Array.isArray(r["checks"]) ? r["checks"] : []).slice(0, 8).map((c: unknown) => {
		const o = (c ?? {}) as Record<string, unknown>;
		return { check: str(o["check"], 200), met: pick(o["met"], ["yes", "partial", "no", "unknown"] as const, "unknown"), evidence: str(o["evidence"], 200) };
	});
	const e = r["explain"] && typeof r["explain"] === "object" ? (r["explain"] as Record<string, unknown>) : null;
	const explain = e ? { verdict: pick(e["verdict"], ["solid", "shaky", "gap"] as const, "shaky"), note: str(e["note"], 300) } : null;
	const pass = r["verdict"] === "pass" && !checks.some((c) => c.met === "no");
	return { at: now.toISOString(), verdict: pass ? "pass" : "revise", checks, explain, next: str(r["next"], 300) };
}

/** Claude Code prints its review as JSON at the end of a message; people paste the lot. */
export function readPastedReview(text: string, missionId: string): Review {
	const [from, to] = [text.indexOf("{"), text.lastIndexOf("}")];
	let raw: unknown;
	try {
		raw = JSON.parse(from < to ? text.slice(from, to + 1) : text);
	} catch {
		throw new Error("That didn't read as JSON. Paste the block Claude Code printed at the end.");
	}
	const mission = (raw as { mission?: unknown } | null)?.mission;
	if (mission && mission !== missionId) throw new Error(`That review is for the mission “${String(mission)}”, not this one.`);
	return shapeReview(raw);
}
