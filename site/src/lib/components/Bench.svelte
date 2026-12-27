<script lang="ts">
	import { message } from "#lib/message.js";
	import { addDays, app, today } from "#lib/app.svelte.js";
	import { LONGEST_CODE } from "#lib/progress.js";
	import { python, runChecks } from "#lib/python.svelte.js";
	import type { Exercise, RunResult } from "#lib/types.js";
	import After from "./After.svelte";
	import Code from "./Code.svelte";
	import Copy from "./Copy.svelte";
	import Editor from "./Editor.svelte";
	import IdeaCard from "./IdeaCard.svelte";
	import Lines from "./Lines.svelte";
	import Rich from "./Rich.svelte";
	import Stepper from "./Stepper.svelte";
	/** One exercise: what to do, somewhere to write it, and as much explanation as you ask for. */
	let { x, onbuild }: { x: Exercise; onbuild: (mission: string) => void } = $props();

	/** The blank page lives on this screen only. */
	const inCourse = $derived(app.exercise.has(x.id));
	let local = $state({ hints: 0, seen: false });
	const p = $derived(app.ex(x.id));
	const hintsShown = $derived(inCourse ? (p?.hints ?? 0) : local.hints);
	const seen = $derived(inCourse ? !!p?.seen : local.seen);
	const solved = $derived(app.solved(x.id));
	const mission = $derived(app.mission.get(x.m));
	const pieces = $derived(x.m ? app.piecesOf(x.m) : []);
	const next = $derived(pieces.find((y) => !app.solved(y.id) && y.id !== x.id));

	// The parent re-creates this component for each exercise, so the first values are the right ones.
	// svelte-ignore state_referenced_locally
	let code = $state(app.drafts[x.id] ?? app.ex(x.id)?.code ?? x.start);
	let here = $state(0);
	let ran = $state.raw<{ code: string; r: RunResult } | null>(null);
	let running = $state(false);
	let problem = $state("");
	let panel = $state<"" | "lines" | "steps">("");
	let undo = $state<string | null>(null);

	const won = $derived(!!ran && !ran.r.error && ran.r.checks.length > 0 && ran.r.checks.every((c) => c.ok));
	const bad = $derived(ran && ran.code === code ? ((ran.r.error ? ran.r.error.line : ran.r.checks.find((c) => !c.ok)?.line) ?? 0) : 0);

	function help(patch: { hints?: number; seen?: boolean }): void {
		if (inCourse) app.setEx(x.id, patch);
		else local = { ...local, ...patch };
	}
	function edited(): void {
		undo = null;
		app.pin(inCourse ? x.id : app.at);
		app.draft(x.id, code === (p?.code ?? x.start) ? null : code);
	}
	async function run(): Promise<void> {
		if (running) return;
		running = true;
		problem = "";
		const text = code;
		try {
			const r = await runChecks(text, x.chk);
			ran = { code: text, r };
			if (inCourse) {
				app.pin(x.id);
				const ok = !r.error && r.checks.length > 0 && r.checks.every((c) => c.ok);
				app.setEx(x.id, { runs: (p?.runs ?? 0) + 1, code: text.slice(0, LONGEST_CODE), done: p?.done || (ok ? today() : null) });
				app.draft(x.id, null); // Saved with the exercise now.
				if (ok) for (const c of app.cards) if (c.x === x.id && !app.practice.cards[c.id]) app.setCard(c.id, { box: 0, due: addDays(today(), 1) });
			}
		} catch (e) {
			problem = `Python didn't start (${message(e)}). Your code is safe. Check your connection and press Run again.`;
		}
		running = false;
	}
	/** For whichever assistant you use: a nudge, not the answer. */
	const question = $derived.by(() => {
		const r = ran?.code === code ? ran.r : null;
		const wrong = r?.error ? r.error.raw || r.error.plain : (r?.checks ?? []).filter((c) => !c.ok).map((c) => `${c.label}: ${c.why ?? ""}`).join("\n");
		return `I'm learning Python and stuck on a small exercise. Give me one nudge about the first thing to fix, naming the line. Don't write the answer for me.\n\nExercise: ${x.t}\n${x.say}\n\nMy code:\n${code}${wrong ? `\n\nWhat happened when I ran it:\n${wrong}` : ""}`;
	});
	const show = (which: "lines" | "steps"): void => void (panel = panel === which ? "" : which);
</script>

<section class="bench" aria-label="Practice">
	<div class="stack brief">
		{#if mission}<p class="muted">Mission {app.number.get(mission.id)}: {mission.t}. Piece {pieces.findIndex((y) => y.id === x.id) + 1} of {pieces.length}</p>{/if}
		<h2 class="big">{x.t}</h2>
		<p class="ask"><Rich text={x.say} /></p>
		<h3>Python for this one</h3>
		<ul class="plain need">
			{#each x.need as [snippet, does], i (i)}
				{@const ideas = (x.ideas[i] ?? []).flatMap((id) => app.ideas.get(id) ?? [])}
				<li>
					{#if ideas.length}
						<details>
							<summary><code>{snippet}</code><span>{does}</span></summary>
							<div class="why">{#each ideas as idea (idea.id)}<IdeaCard {idea} />{/each}</div>
						</details>
					{:else}<code>{snippet}</code><span>{does}</span>{/if}
				</li>
			{/each}
		</ul>
		{#each x.hints.slice(0, hintsShown) as h, i (i)}<p class="sunk"><span><b>Hint {i + 1}.</b> <Rich text={h} /></span></p>{/each}
		{#if seen && x.sol}
			<h3>One way to do it</h3>
			<div class="sunk"><Code code={x.sol} /></div>
			<p class="small muted">Type it in rather than copying. Then open “What does each line do?” and check you'd have said the same.</p>
		{/if}
		{#if x.chk}
			<div class="row">
				{#if hintsShown < x.hints.length}<button class="btn" onclick={() => help({ hints: hintsShown + 1 })}>{hintsShown ? "Another hint" : "Give me a hint"}</button>
				{:else if !seen}<button class="btn" onclick={() => help({ seen: true })}>Show me one way</button>{/if}
				<Copy text={question} label="Copy a question for Claude" said="Copied: the exercise, your code and what went wrong. Paste it into any chat." />
			</div>
		{/if}
	</div>

	<div class="stack desk">
		<Editor bind:value={code} bind:here {bad} onrun={run} onedit={edited} />
		<div class="row">
			<button class="btn primary" onclick={run} disabled={running}>{running ? (python.up ? "Running…" : "Starting Python…") : "Run"}</button>
			<button class="btn" onclick={() => show("lines")} aria-expanded={panel === "lines"}>What does each line do?</button>
			<button class="btn" onclick={() => show("steps")} aria-expanded={panel === "steps"}>Watch it run</button>
			<button
				class="btn ghost"
				onclick={() => {
					undo = code;
					code = x.start;
					ran = null;
					app.draft(x.id, p?.code && p.code !== x.start ? x.start : null);
				}}>Start over</button>
		</div>
		{#if python.starting && python.percent > 0}<p class="muted small">Fetching Python, first time only: {python.percent}%</p>{/if}
		{#if undo !== null}<p class="muted">Back to the start. <button class="linkbtn" onclick={() => ((code = undo ?? code), edited())}>Undo</button></p>{/if}
		{#if panel === "lines"}<Lines {code} {here} />{:else if panel === "steps"}<Stepper {code} example={x.example} />{/if}
		{#if problem}<p class="oops">{problem}</p>{/if}

		{#if ran}
			{@const r = ran.r}
			<div class="stack" aria-live="polite">
				{#if r.out}<h3>Printed</h3><pre class="sunk">{r.out}</pre>{/if}
				{#if r.error}
					<div class="oops"><p>{#if r.error.line}<b>Line {r.error.line}.</b>{" "}{/if}<Rich text={r.error.plain} /></p>
						{#if r.error.raw}<details><summary class="small muted">What Python said</summary><pre>{r.error.raw}</pre></details>{/if}</div>
				{:else if r.checks.length}
					<ul class="plain marks">
						{#each r.checks as c, i (i)}
							<li><span class={c.ok ? "t-ok" : "t-bad"} aria-label={c.ok ? "Passed" : "Not yet"}>{c.ok ? "✓" : "✗"}</span>
								<div>{c.label}{#if !c.ok}<p>{#if c.line}<b>Line {c.line}.</b>{" "}{/if}<Rich text={c.why ?? ""} /></p>{#if c.raw}<details><summary class="small muted">What Python said</summary><pre>{c.raw}</pre></details>{/if}{/if}</div></li>
						{/each}
					</ul>
				{:else if !r.out}<p class="muted">It ran, and printed nothing.</p>{/if}
			</div>
		{/if}
		{#if (won || (solved && !ran)) && x.chk}
			<div class="won">
				<p><b>{won ? "That works." : "You've solved this one."}</b> <Rich text={x.then} /></p>
				<div class="row">
					{#if next}<button class="btn primary" onclick={() => app.pin(next.id)}>Next: {next.t}</button>
					{:else if x.m}<button class="btn primary" onclick={() => onbuild(x.m)}>Now build it in the repo</button>{/if}
				</div>
			</div>
			{#if inCourse && x.example}<After {x} {code} />{/if}
		{/if}
		{#if !ran}<p class="small muted">Real Python, running in this page. Claude's replies here are scripted, so practising costs nothing, and your code stays on this device.</p>{/if}
	</div>
</section>

<style>
	.bench {
		display: grid;
		grid-template-columns: minmax(0, 5fr) minmax(0, 7fr);
		gap: 20px 44px;
		align-items: start;
	}
	@media (max-width: 860px) {
		.bench {
			grid-template-columns: minmax(0, 1fr);
		}
	}
	.ask {
		max-width: 60ch;
	}
	.need {
		display: grid;
		gap: 8px;
	}
	.need li > code,
	.need summary > code {
		font-weight: 600;
		background: var(--sunk);
		padding: 4px 8px;
		border-radius: 4px;
		white-space: pre-wrap;
		justify-self: start;
	}
	.need li > span,
	.need summary > span {
		color: var(--muted);
		font-size: 15px;
		font-weight: 400;
	}
	.need summary {
		display: grid;
		grid-template-columns: minmax(0, 1fr) auto;
		gap: 2px 10px;
		padding-block: 4px;
	}
	.need summary::after {
		content: "Explain";
		grid-area: 1 / 2;
		color: var(--link);
		font-size: 14px;
		font-weight: 500;
		text-decoration: underline;
	}
	.need details[open] > summary::after {
		content: "Close";
	}
	.need summary > span {
		grid-column: 1 / -1;
	}
	.why {
		border-inline-start: 3px solid var(--link);
		padding: 4px 0 4px 14px;
		margin-block: 8px;
		display: grid;
		gap: 14px;
	}
	.marks {
		display: grid;
		gap: 8px;
	}
	.marks li {
		display: grid;
		grid-template-columns: 22px minmax(0, 1fr);
		font-weight: 500;
	}
	.marks p {
		font-weight: 400;
	}
	.won {
		background: var(--band);
		color: #fff;
		padding: 16px;
		border-radius: 8px;
		display: grid;
		gap: 12px;
	}
	.won .btn:not(.primary) {
		background: none;
		color: #fff;
		border-color: #ffffff80;
	}
	.won .primary {
		background: var(--pop);
		border-color: var(--pop);
		color: #24020f;
	}
</style>
