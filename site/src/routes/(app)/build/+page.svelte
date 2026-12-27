<script lang="ts">
	import { goto } from "$app/navigation";
	import { resolve } from "$app/paths";
	import { app } from "#lib/app.svelte.js";
	import { LINK_KIND, TRACK, kickoff, splitStep, sprintCommand } from "#lib/mission.js";
	import starter from "#lib/generated/starter.zip?url";
	import type { Proof } from "#lib/types.js";
	import Checklist from "#lib/components/Checklist.svelte";
	import Copy from "#lib/components/Copy.svelte";
	import MissionMore from "#lib/components/MissionMore.svelte";
	import ProofDialog from "#lib/components/ProofDialog.svelte";
	import ReviewDialog from "#lib/components/ReviewDialog.svelte";
	import Status from "#lib/components/Status.svelte";
	import Timer from "#lib/components/Timer.svelte";

	const m = $derived(app.next ? app.mission.get(app.next) : undefined);
	const k = $derived(m ? app.stepAt(m.id) : 0);
	const step = $derived(m && k < m.steps.length ? splitStep(m.steps[k] ?? "") : null);
	const read = $derived(m?.reads[k]);
	const arc = $derived(app.arcs[m?.arc ?? app.arcs.length - 1]);
	const here = $derived(m ? app.piecesOf(m.id).filter((x) => x.s === k) : []);
	const topractise = $derived(here.filter((x) => !app.solved(x.id)));
	const proof = $derived(app.proofs.find((p) => app.status(p.id) === "todo"));
	/** Someone new has no project to build in yet. */
	const fresh = $derived(!app.steps(app.missions[0]?.id ?? "")[0]);
	const parked = $derived(app.content?.later ?? []);
	let sprint = $state<{ id: string; min: number } | null>(null);
	let note = $state("");
	let reviewing = $state(false);
	let proving = $state.raw<Proof | null>(null);

	function practise(id: string): void {
		app.pin(id);
		void goto(resolve("/(app)/practise"));
	}
	function saveSprint(id: string): void {
		app.set(id, { s: app.status(id) === "todo" ? "doing" : app.status(id), note: note.trim() });
		sprint = null;
		app.say("Saved. Good sprint.");
	}
</script>

<svelte:head><title>Build | Pathway</title></svelte:head>

{#snippet num(id: string)}<a class="num" class:on={app.finished(id)} href="{resolve("/(app)/everything")}#{id}" title={app.mission.get(id)?.t}>{app.number.get(id)}</a>{/snippet}

<div class="build">
	{#if arc}
		<section class="arc muted" aria-label="Current arc">
			<p>Arc {app.arcs.indexOf(arc) + 1} of {app.arcs.length}: <b>{arc.name}</b></p>
			<div class="row dots" role="img" aria-label="{arc.ids.filter(app.finished).length} of {arc.ids.length} missions done">{#each arc.ids as id (id)}<span class:on={app.finished(id)} class:cur={id === m?.id} title={app.mission.get(id)?.t}></span>{/each}</div>
			<p class="small">Show when done: {arc.demo}</p>
		</section>
	{/if}

	<section class="next stack" aria-label="Do this next">
		{#if !m}
			<h2 class="big">Every mission is done or skipped.</h2>
		{:else}
			<div class="row between">
				<div class="row"><span class="chip t-{m.tr}">{TRACK[m.tr]}</span><Status id={m.id} /></div>
				<div class="row"><button class="btn ghost" onclick={() => app.swap++}>Not this one</button><button class="btn ghost" onclick={() => (app.set(m.id, { s: "skip" }), (app.swap = 0), app.say("Skipped. Coverage still counts it."))}>I already know this</button></div>
			</div>
			<p class="lab">Mission {app.number.get(m.id)} of {app.missions.length}</p>
			<h2 class="big">{m.t}</h2>
			<p class="muted small">{m.why}</p>

			{#if fresh}
				<div class="sunk">
					<p class="lab">First, get the starter project</p>
					<p>The missions all build one app, Course Coach, on your own computer. <a href={starter} download="course-coach.zip">Download the starter</a>, unzip it and follow its README.</p>
					<p class="small muted">This part needs Claude Code and your own Claude API key, and both cost money: set a spend limit on the key. The Practise tab needs neither.</p>
				</div>
			{/if}

			{#if sprint?.id === m.id}
				<div class="sunk">
					<p class="lab">Sprint over: {sprint.min} min logged</p>
					<p><b>Tick what you finished.</b> Partial progress counts: leave a breadcrumb.</p>
					<Checklist {m} />
					<label for="crumb" class="muted small">Breadcrumb: the exact next thing to do</label>
					<input type="text" id="crumb" bind:value={note} />
					<div class="row"><button class="btn primary" onclick={() => saveSprint(m.id)}>Save</button><button class="btn ghost" onclick={() => ((sprint = null), app.swap++)}>Didn't get going: show me a different one</button></div>
				</div>
			{:else if step}
				{#if k === 0}<div class="sunk"><p class="lab">Start here: 2 minutes</p><p>{m.start}</p></div>{/if}
				<div class="step stack">
					<p class="lab">Step {k + 1} of {m.steps.length}, about 10 to 25 minutes</p>
					<h3>{step.head}</h3>
					{#if step.rest.length}<ul>{#each step.rest as r, i (i)}<li>{r}</li>{/each}</ul>{/if}
					{#if topractise.length}<p class="sunk"><span>Practise it here first: {#each topractise as x, i (x.id)}{i ? ", " : ""}<button class="linkbtn" onclick={() => practise(x.id)}>{x.t}</button>{/each}</span></p>
					{:else if here.length}<p class="t-ok">Practice for this step: done.</p>{/if}
					{#if read}<p><span class="small muted">{LINK_KIND[read.k]}</span> <a href={read.u} target="_blank" rel="noopener noreferrer"><b>Read first: {read.t}</b></a> <span class="muted small">{read.c}</span></p>{/if}
					<div class="row"><button class="btn primary" onclick={() => app.tick(m.id, k)}>Step done ✓</button><Copy text={sprintCommand(m, k)} label="Copy {sprintCommand(m, k)}" /><Copy text={kickoff(m, k, app.content?.repo ?? "", app.content?.pair ?? "")} label="Copy full prompt" /></div>
					{#if k > 0}<p class="small muted">Step {k} done ✓ <button class="linkbtn" onclick={() => app.tick(m.id, k - 1)}>Undo</button></p>{/if}
				</div>
				{#key m.id}<Timer id={m.id} onend={(min) => ((note = app.item(m.id)?.note ?? ""), (sprint = { id: m.id, min }))} />{/key}
				{#if app.item(m.id)?.note}<div class="sunk"><p class="lab">Where you stopped</p><p>{app.item(m.id)?.note}</p></div>{/if}
				<details><summary>All steps ({k} of {m.steps.length} done)</summary><Checklist {m} /></details>
			{:else}
				<div class="step stack">
					<p class="lab">All {m.steps.length} steps ticked</p>
					<h3>Get it reviewed</h3>
					<p class="small">The review checks the rubric and asks you one question about the concept.</p>
					<div class="row"><button class="btn primary" onclick={() => (reviewing = true)}>Submit for review</button></div>
					<Checklist {m} />
				</div>
			{/if}
			{#key m.id}<MissionMore {m} />{/key}
		{/if}
	</section>

	<div class="side stack">
		{#if proof}<p>Low energy? Do a 2-minute proof: <button class="linkbtn" onclick={() => (proving = proof)}>{proof.t}</button></p>{/if}
		<details>
			<summary>Parked for later ({parked.filter((l) => !app.finished(l.fixed_by)).length})</summary>
			<ul class="plain">{#each parked as l (l.id)}<li class:gone={app.finished(l.fixed_by)}><span>{l.what}</span><span class="row route">{#if l.created_in}{@render num(l.created_in)}{/if}<span aria-hidden="true">→</span>{@render num(l.fixed_by)}</span></li>{/each}</ul>
			<p class="muted small">Number = mission. Tagged <code># LATER(id)</code> in code.</p>
		</details>
	</div>
</div>

{#if reviewing && m}<ReviewDialog {m} onclose={() => (reviewing = false)} />{/if}
{#if proving}<ProofDialog k={proving} onclose={() => (proving = null)} />{/if}

<style>
	.build {
		display: grid;
		gap: 24px;
	}
	@media (min-width: 1000px) {
		.build {
			grid-template-columns: minmax(0, 860px) minmax(0, 300px);
			grid-template-rows: auto 1fr;
			column-gap: 56px;
			align-items: start;
		}
		.next {
			grid-area: 1 / 1 / 3 / 2;
		}
		.arc,
		.side {
			grid-column: 2;
		}
	}
	.arc,
	.next {
		display: grid;
		gap: 8px;
	}
	.next {
		gap: 16px;
	}
	.arc b {
		color: var(--ink);
	}
	.dots {
		gap: 6px;
	}
	.dots span {
		width: 14px;
		height: 14px;
		border-radius: 50%;
		border: 2px solid var(--line);
	}
	.dots .on {
		background: var(--ok);
		border-color: var(--ok);
	}
	.dots .cur {
		border-color: var(--accent);
	}
	.between {
		justify-content: space-between;
	}
	.step {
		padding: clamp(16px, 3vw, 26px);
		border: 2px solid var(--frame);
		border-radius: 10px;
	}
	.step h3 {
		font: 700 20px/1.35 var(--f-body);
		max-width: 60ch;
	}
	.step ul {
		padding-left: 20px;
		display: grid;
		gap: 6px;
		max-width: 66ch;
	}
	.side li {
		display: flex;
		justify-content: space-between;
		gap: 12px;
		align-items: center;
		border-bottom: 1px solid var(--line);
		padding-block: 4px;
	}
	.gone {
		color: var(--muted);
		text-decoration: line-through;
	}
	.route {
		flex: none;
		flex-wrap: nowrap;
		gap: 6px;
	}
	.num {
		width: 36px;
		height: 36px;
		border-radius: 50%;
		border: 2px solid var(--accent);
		font-weight: 700;
		display: grid;
		place-items: center;
		text-decoration: none;
		color: var(--ink);
	}
	.num.on {
		border-color: var(--ok);
		background: var(--ok);
		color: var(--surface);
	}
</style>
