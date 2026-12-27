/**
 * Everything the screens share: the course, your progress, what's next. It's all kept in this
 * browser. There is no server copy and no account.
 */
import { message } from "./message.js";
import contentUrl from "./generated/content.json?url";
import { emptyMain, emptyPractice, mergeMain, mergePractice, readBackup, readDrafts, readMain, readPractice, writeBackup, type CardProgress, type ExProgress, type Item, type Main, type Practice, type Status } from "./progress.js";
import { setPythonFiles } from "./python.svelte.js";
import type { Arc, Card, Content, Exercise, Idea, Mission, Proof } from "./types.js";

export const FINISHED: readonly Status[] = ["done", "self", "known", "skip"];

export const lsGet = <T>(k: string): T | null => {
	try {
		return JSON.parse(localStorage.getItem(k) ?? "null") as T | null;
	} catch {
		return null;
	}
};
/** False when the browser refuses: a private window, or no room left. */
export const lsSet = (k: string, v: unknown): boolean => {
	try {
		if (v == null) localStorage.removeItem(k);
		else localStorage.setItem(k, JSON.stringify(v));
		return true;
	} catch {
		return false;
	}
};
const NAMES = ["main", "practice", "drafts", "at", "timer"] as const;
export const key = (name: (typeof NAMES)[number]): string => `pathway-${name}`;
export const clearStored = (): void => NAMES.forEach((name) => void lsSet(key(name), null));

export const today = (): string => {
	const d = new Date();
	return new Date(d.getTime() - d.getTimezoneOffset() * 60_000).toISOString().slice(0, 10);
};
export const addDays = (d: string, n: number): string => {
	const x = new Date(`${d}T12:00:00Z`);
	x.setUTCDate(x.getUTCDate() + n);
	return x.toISOString().slice(0, 10);
};
export const plural = (n: number, w: string): string => `${n} ${w}${n === 1 ? "" : "s"}`;

class App {
	content = $state.raw<Content | null>(null);
	problem = $state("");
	main = $state.raw<Main>(emptyMain());
	practice = $state.raw<Practice>(emptyPractice());
	/** The browser won't store anything, so this visit is all there is. */
	forgetful = $state(false);
	toast = $state("");
	drafts = $state.raw<Record<string, string>>({});
	/** The exercise you're on, kept until you choose another. */
	at = $state<string | null>(null);
	/** "Not this one": how far down the list of what's next you've gone. */
	swap = $state(0);

	missions = $derived<Mission[]>(this.content?.missions ?? []);
	exercises = $derived<Exercise[]>(this.content?.practice.ex ?? []);
	cards = $derived<Card[]>(this.content?.practice.cards ?? []);
	arcs = $derived<Arc[]>(this.content?.arcs ?? []);
	proofs = $derived<Proof[]>(this.content?.proofs ?? []);
	ideas = $derived(new Map<string, Idea>((this.content?.practice.concepts ?? []).map((c) => [c.id, c])));
	mission = $derived(new Map(this.missions.map((m) => [m.id, m])));
	number = $derived(new Map(this.missions.map((m, i) => [m.id, i + 1])));
	exercise = $derived(new Map(this.exercises.map((x) => [x.id, x])));

	private toastTimer: ReturnType<typeof setTimeout> | undefined;

	async load(): Promise<void> {
		this.recall();
		this.at = lsGet<string>(key("at"));
		if (this.content) return;
		try {
			const res = await fetch(contentUrl);
			if (!res.ok) throw new Error(`the site answered ${res.status}`);
			const content = (await res.json()) as Content;
			setPythonFiles(content.practice.py);
			this.content = content;
		} catch (e) {
			this.problem = message(e);
		}
	}
	/** Take in what this browser holds, including what another tab just did. */
	recall(): void {
		this.main = mergeMain(readMain(lsGet(key("main"))), this.main);
		this.practice = mergePractice(readPractice(lsGet(key("practice"))), this.practice);
		this.drafts = { ...readDrafts(lsGet(key("drafts"))), ...this.drafts };
	}
	/** Another tab changed something, or cleared everything. */
	heard(e: StorageEvent): void {
		if (e.key === null || (e.key === key("main") && e.newValue === null)) this.forget();
		else if (e.key === key("main") || e.key === key("practice")) this.recall();
	}
	private touch(part: "main" | "practice"): void {
		// Merge first, so a second tab's work is never written over.
		if (part === "main") this.main = mergeMain(readMain(lsGet(key(part))), this.main);
		else this.practice = mergePractice(readPractice(lsGet(key(part))), this.practice);
		this.forgetful = !lsSet(key(part), this[part]);
	}

	/** Everything kept, as a file's text. */
	copy = (): string => writeBackup({ main: this.main, practice: this.practice, drafts: this.drafts });
	/** Add a saved copy to what's here. The newest version of each thing wins. */
	restore(text: string): void {
		const c = this.content;
		if (!c) return;
		const got = readBackup(text, new Set([...c.missions, ...c.proofs, ...c.practice.ex, ...c.practice.cards].map((x) => x.id)));
		this.main = mergeMain(this.main, got.main);
		this.practice = mergePractice(this.practice, got.practice);
		this.drafts = { ...got.drafts, ...this.drafts };
		this.touch("main");
		this.touch("practice");
		if (!lsSet(key("drafts"), this.drafts)) this.forgetful = true;
	}
	private forget(): void {
		this.main = emptyMain();
		this.practice = emptyPractice();
		this.drafts = {};
		this.at = null;
		this.swap = 0;
	}
	clear(): void {
		clearStored();
		this.forget();
	}

	say(text: string, ms = 2600): void {
		this.toast = text;
		clearTimeout(this.toastTimer);
		this.toastTimer = setTimeout(() => (this.toast = ""), ms);
	}

	// --- missions ---
	item = (id: string): Item | undefined => this.main.items[id];
	status = (id: string): Status => this.main.items[id]?.s ?? "todo";
	finished = (id: string): boolean => FINISHED.includes(this.status(id));
	steps = (id: string): boolean[] => (this.mission.get(id)?.steps ?? []).map((_, i) => !!this.main.items[id]?.steps?.[i]);
	/** The step you're on, or the number of steps when they're all ticked. */
	stepAt = (id: string): number => {
		const s = this.steps(id);
		const i = s.indexOf(false);
		return i < 0 ? s.length : i;
	};
	set(id: string, patch: Partial<Item>): void {
		const arc = this.arcs[this.mission.get(id)?.arc ?? -1];
		const whole = (): boolean => !arc || arc.ids.every(this.finished);
		const before = whole();
		this.main = { ...this.main, items: { ...this.main.items, [id]: { ...this.main.items[id], ...patch, at: new Date().toISOString() } } };
		this.touch("main");
		if (arc && !before && whole()) this.say(`Arc complete: ${arc.name}. Show it to someone.`, 5000);
	}
	tick(id: string, i: number): void {
		const steps = this.steps(id);
		steps[i] = !steps[i];
		this.set(id, { steps, ...(this.status(id) === "todo" && steps.some(Boolean) ? { s: "doing" as const } : {}) });
		if (steps[i]) this.say(steps.every(Boolean) ? "All steps done. Get it reviewed." : `Step ${i + 1} done`);
	}
	logSprint(id: string, min: number): void {
		this.main = { ...this.main, sessions: [...this.main.sessions, { d: today(), id, min }] };
		this.touch("main");
	}
	/** What you could work on: anything under way, then anything whose groundwork is finished. */
	candidates = $derived.by((): string[] => {
		const ready = this.missions.filter((m) => m.pre.every((p) => this.finished(p) || !this.mission.has(p)));
		return [...ready.filter((m) => this.status(m.id) === "doing"), ...ready.filter((m) => this.status(m.id) === "todo")].map((m) => m.id);
	});
	next = $derived(this.candidates.length ? (this.candidates[this.swap % this.candidates.length] ?? null) : null);

	// --- practice ---
	ex = (id: string): ExProgress | undefined => this.practice.ex[id];
	solved = (id: string): boolean => !!this.practice.ex[id]?.done;
	piecesOf = (mission: string): Exercise[] => this.exercises.filter((x) => x.m === mission);
	left = (mission: string): Exercise[] => this.piecesOf(mission).filter((x) => !this.solved(x.id));
	setEx(id: string, patch: Partial<ExProgress>): void {
		this.practice = { ...this.practice, ex: { ...this.practice.ex, [id]: { ...this.practice.ex[id], ...patch, at: new Date().toISOString() } } };
		this.touch("practice");
	}
	setCard(id: string, card: Omit<CardProgress, "at">): void {
		this.practice = { ...this.practice, cards: { ...this.practice.cards, [id]: { ...card, at: new Date().toISOString() } } };
		this.touch("practice");
	}
	due = $derived.by((): Card[] => {
		const now = today();
		const of = (c: Card): string => this.practice.cards[c.id]?.due ?? "9999";
		return this.cards.filter((c) => of(c) <= now).sort((a, b) => (of(a) < of(b) ? -1 : 1));
	});
	draft(id: string, code: string | null): void {
		const { [id]: _, ...rest } = { ...readDrafts(lsGet(key("drafts"))), ...this.drafts };
		this.drafts = code === null ? rest : { ...rest, [id]: code };
		if (!lsSet(key("drafts"), this.drafts)) this.forgetful = true;
	}
	pin(id: string | null): void {
		this.at = id;
		lsSet(key("at"), id);
	}
	/** The exercise to open: yours, else the next unsolved piece of your mission, else the next anywhere. */
	current = $derived.by((): Exercise | undefined => {
		const pinned = this.at ? this.exercise.get(this.at) : undefined;
		return pinned ?? (this.next ? this.left(this.next)[0] : undefined) ?? this.exercises.find((x) => !this.solved(x.id)) ?? this.exercises[0];
	});
}

export const app = new App();
