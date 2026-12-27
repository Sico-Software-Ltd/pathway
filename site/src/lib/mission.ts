import type { Link, Mission } from "./types.js";

export const LINK_KIND: Readonly<Record<Link["k"], string>> = { lesson: "Academy", course: "Academy", doc: "Docs", web: "Web" };
export const TRACK = { dev: "Developer", sec: "Security", arch: "Architect", fde: "FDE" } as const;
export const STATUS = { todo: "to do", doing: "in progress", done: "reviewed", self: "done (self)", known: "proven", skip: "skipped" } as const;

/** A step's first sentence is the step; the rest is detail. */
export function splitStep(text: string): { head: string; rest: string[] } {
	const [head = "", ...rest] = text.split(/(?<=[.!?)])\s+(?=[A-Z])/);
	return { head, rest };
}
export const sprintCommand = (m: Mission, step: number): string => `/sprint ${m.id} ${Math.min(step + 1, m.steps.length)}`;

export function kickoff(m: Mission, step: number, repo: string, pair: string): string {
	const i = Math.min(step, m.steps.length - 1);
	return `In my ${repo} repo (Python 3.12, uv, FastAPI, SQLite). Mission: ${m.t}. Step ${i + 1} of ${m.steps.length}: ${m.steps[i]}\n\nThe whole mission is done when: ${m.done}\n\nOnly this step for now. ${pair}`;
}
export function reviewRequest(m: Mission): string {
	return `Review my work on Course Coach mission "${m.t}" (${m.id}) in this repo.\n\nDone when: ${m.done}\n\nRubric:\n${m.rubric.map((r, i) => `${i + 1}. ${r}`).join("\n")}\n\nInspect the relevant code and git log, run the tests, and judge each rubric item with evidence (file:line or command output). Then ask me this question, wait for my answer, and grade it: "${m.ask}"\n\nBe strict: verdict "pass" only if every item is "yes", or "partial" with a good reason.\nFinish by printing ONLY this JSON:\n{"mission":"${m.id}","verdict":"pass|revise","checks":[{"check":"…","met":"yes|partial|no","evidence":"…"}],"explain":{"verdict":"solid|shaky|gap","note":"…"},"next":"one concrete next step"}`;
}
