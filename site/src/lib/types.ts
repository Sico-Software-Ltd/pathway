/** The course, exactly as content/build.py writes it. */
export type Track = "dev" | "sec" | "arch" | "fde";
export interface Link { t: string; u: string; c: string; k: "lesson" | "course" | "doc" | "web" }
export interface Mission {
	id: string; tr: Track; arc: number; t: string; why: string; start: string; steps: string[]; reads: (Link | null)[];
	done: string; rubric: string[]; ask: string; pre: string[]; learn: Link[];
}
export interface Proof { id: string; tr: Track; t: string; q: string; a: string; learn: Link[] }
export interface Exercise {
	id: string; m: string; s: number; mins: number; t: string; say: string; need: [string, string][]; ideas: string[][];
	start: string; hints: string[]; sol: string; chk: string; then: string;
	/** Code that uses the solution, a question about it, and the answer to check yourself against. */
	example: string; ask: string; answer: string;
}
export interface Idea { id: string; name: string; what: string; why: string; trap: string; demo: string }
export interface Card { id: string; x: string; q: string; code: string; a: string[]; why: string }
export interface Arc { name: string; demo: string; ids: string[] }
export interface Later { id: string; what: string; why: string; created_in: string | null; fixed_by: string }
/** A free lesson, and the missions or proofs that cover it. */
export interface Lesson { t: string; course: string; ids: string[]; src: Link }
export interface Content {
	practice: { ex: Exercise[]; cards: Card[]; concepts: Idea[]; py: Record<string, string> };
	missions: Mission[]; proofs: Proof[]; arcs: Arc[]; later: Later[]; lessons: Lesson[];
	repo: string; pair: string;
}

/** What comes back from Python (practice/harness.py). */
export interface PyError { kind: string; line: number | null; plain: string; raw: string; src?: "code" | "example" }
export interface Check { label: string; ok: boolean; why?: string; line?: number | null; raw?: string }
export interface RunResult { out: string; error: PyError | null; checks: Check[] }
export interface PlayStep { src: "code" | "example"; line: number; kind: "line" | "return" | "error"; fn: string | null; vars: Record<string, string>; changed: string[]; value: string | null; out: number }
export interface PlayResult { out: string; error: PyError | null; steps: PlayStep[]; full: boolean }
export interface ReadResult { rows: { line: number; end: number; text: string; ids: string[] }[]; error: { line: number; text: string } | null }
