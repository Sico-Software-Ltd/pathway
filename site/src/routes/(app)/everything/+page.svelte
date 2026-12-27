<script lang="ts">
	import { onMount, tick } from "svelte";
	import { goto } from "$app/navigation";
	import { asset, resolve } from "$app/paths";
	import { page } from "$app/state";
	import { app, plural, today } from "#lib/app.svelte.js";
	import starter from "#lib/generated/starter.zip?url";
	import { message } from "#lib/message.js";
	import { TRACK } from "#lib/mission.js";
	import { LARGEST_FILE } from "#lib/progress.js";
	import { CHECKED, SOURCE } from "#lib/site.js";
	import type { Lesson, Mission, Proof, Track } from "#lib/types.js";
	import Checklist from "#lib/components/Checklist.svelte";
	import MissionMore from "#lib/components/MissionMore.svelte";
	import ProofDialog from "#lib/components/ProofDialog.svelte";
	import ReviewDialog from "#lib/components/ReviewDialog.svelte";
	import Status from "#lib/components/Status.svelte";

	const week = (d: string): string => {
		const x = new Date(`${d}T12:00:00Z`);
		x.setUTCDate(x.getUTCDate() - ((x.getUTCDay() + 6) % 7));
		return x.toISOString().slice(0, 10);
	};
	const stats = $derived.by(() => {
		const s = app.main.sessions;
		const rows = app.content?.lessons ?? [];
		return [
			[s.filter((x) => week(x.d) === week(today())).length, "sprints this week"],
			[`${app.missions.reduce((n, m) => n + app.steps(m.id).filter(Boolean).length, 0)}/${app.missions.reduce((n, m) => n + m.steps.length, 0)}`, "steps"],
			[`${app.missions.filter((m) => ["done", "self"].includes(app.status(m.id))).length}/${app.missions.length}`, "missions"],
			[`${Math.round((rows.filter((r) => r.ids.every(app.finished)).length / Math.max(1, rows.length)) * 100)}%`, "of the free lessons covered"],
		] as const;
	});
	let filter = $state<"all" | Track>("all");
	let open = $state<string | null>(null);
	let reviewing = $state.raw<Mission | null>(null);
	let proving = $state.raw<Proof | null>(null);
	const proofs = $derived([...app.proofs].sort((a, b) => Number(app.status(a.id) !== "todo") - Number(app.status(b.id) !== "todo")));

	const courses = $derived.by(() => {
		const by = new Map<string, Lesson[]>();
		for (const l of app.content?.lessons ?? []) by.set(l.course, [...(by.get(l.course) ?? []), l]);
		return [...by];
	});

	let picker: HTMLInputElement;
	let clearing = $state(false);
	let problem = $state("");
	function save(): void {
		const url = URL.createObjectURL(new Blob([app.copy()], { type: "application/json" }));
		const a = Object.assign(document.createElement("a"), { href: url, download: `pathway-progress-${today()}.json` });
		a.click();
		setTimeout(() => URL.revokeObjectURL(url), 1_000);
	}
	async function load(): Promise<void> {
		const file = picker.files?.[0];
		picker.value = "";
		problem = "";
		if (!file) return;
		try {
			if (file.size > LARGEST_FILE) throw new Error("That file is too big to be a copy of your progress.");
			app.restore(await file.text());
			app.say("Loaded, and merged with what was here.");
		} catch (e) {
			problem = message(e);
		}
	}
	async function show(id: string): Promise<void> {
		if (!app.mission.has(id)) return;
		filter = "all";
		open = id;
		await tick();
		document.getElementById(id)?.scrollIntoView({ block: "center" });
	}
	onMount(() => void show(page.url.hash.slice(1)));
	function focus(id: string): void {
		const i = app.candidates.indexOf(id);
		if (i >= 0) {
			app.swap = i;
			void goto(resolve("/(app)/build"));
			return;
		}
		const first = (app.mission.get(id)?.pre ?? []).filter((p) => !app.finished(p) && app.mission.has(p));
		app.say(first.length ? `Do first: ${first.map((p) => app.mission.get(p)?.t).join(", ")}` : "That one's already finished.");
	}
</script>

<svelte:head><title>Everything | Pathway</title></svelte:head>

<div class="all">
	<div class="row stats">{#each stats as [n, what] (what)}<span><b>{n}</b> <span class="muted">{what}</span></span>{/each}</div>

	<section class="stack" aria-labelledby="proofs-h">
		<div class="row between"><h2 id="proofs-h">2-minute proofs</h2><span class="muted">Know this already? Answer one to prove it.</span></div>
		<div class="grid">{#each proofs as k (k.id)}<button class="tile" onclick={() => (proving = k)}><span class="row between"><span class="chip t-{k.tr}">{TRACK[k.tr]}</span><Status id={k.id} proof /></span><b>{k.t}</b></button>{/each}</div>
	</section>

	<section class="stack" aria-labelledby="map-h">
		<div class="row between"><h2 id="map-h">Arcs and missions</h2>
			<div class="row" role="group" aria-label="Filter by track">{#each [["all", "All"], ...Object.entries(TRACK)] as [v, l] (v)}<button class="btn" aria-pressed={filter === v} onclick={() => (filter = v as typeof filter)}>{l}</button>{/each}</div></div>
		{#each app.arcs as a, ai (a.name)}
			{@const ms = a.ids.flatMap((id) => app.mission.get(id) ?? []).filter((m) => filter === "all" || m.tr === filter)}
			{#if ms.length}
				<div>
					<p class="row"><span class="lab">Arc {ai + 1}</span><b class="name">{a.name}</b><span class="muted">{a.ids.filter(app.finished).length}/{a.ids.length}</span></p>
					<p class="muted small">Show when done: {a.demo}</p>
					{#each ms as m (m.id)}
						{@const pieces = app.piecesOf(m.id)}
						<div class="item" id={m.id}>
							<button onclick={() => (open = open === m.id ? null : m.id)} aria-expanded={open === m.id}>
								<span class="n" class:cur={m.id === app.next}>{app.number.get(m.id)}</span>
								<span><b>{m.t}</b><span class="row small sub"><span class="chip t-{m.tr}">{TRACK[m.tr]}</span><span class="muted">{app.steps(m.id).filter(Boolean).length}/{plural(m.steps.length, "step")}{pieces.length ? `, ${pieces.filter((x) => app.solved(x.id)).length}/${pieces.length} practised` : ""}</span></span></span>
								<Status id={m.id} />
							</button>
							{#if open === m.id}
								<div class="stack detail">
									<p class="small">{m.why}</p>
									<Checklist {m} />
									<MissionMore {m} />
									<div class="row"><button class="btn" onclick={() => focus(m.id)}>Make this next</button><button class="btn" onclick={() => (reviewing = m)}>Submit for review</button>{#if app.status(m.id) !== "skip"}<button class="btn ghost" onclick={() => app.set(m.id, { s: "skip" })}>Skip, I know it</button>{:else}<button class="btn ghost" onclick={() => app.set(m.id, { s: "todo" })}>Don't skip it</button>{/if}</div>
								</div>
							{/if}
						</div>
					{/each}
				</div>
			{/if}
		{/each}
	</section>

	<section class="stack" aria-labelledby="cov-h">
		<div class="row between"><h2 id="cov-h">Free lessons</h2><span class="muted">Anthropic's own lessons, and the missions that cover the same ground.</span></div>
		{#each courses as [name, rows] (name)}
			<details>
				<summary>{name} <span class="muted small">{rows.filter((r) => r.ids.every(app.finished)).length}/{rows.length} covered</span></summary>
				<table>
					<thead><tr><th>Lesson</th><th>Covered by</th></tr></thead>
					<tbody>
						{#each rows as r (r.src.u)}
							<tr>
								<td><a href={r.src.u} target="_blank" rel="noopener noreferrer">{r.t}</a></td>
								<td>{#each r.ids as id (id)}{#if app.mission.has(id)}<button class="linkbtn" onclick={() => show(id)}>{app.mission.get(id)?.t}</button>{:else}<button class="linkbtn" onclick={() => (proving = app.proofs.find((p) => p.id === id) ?? null)}>{app.proofs.find((p) => p.id === id)?.t}</button>{/if}{#if app.finished(id)}<span class="t-ok" aria-label="done"> ✓</span>{/if}<br />{/each}</td>
							</tr>
						{/each}
					</tbody>
				</table>
			</details>
		{/each}
	</section>

	<section class="stack" aria-labelledby="mine-h">
		<h2 id="mine-h">Your progress</h2>
		<p>Kept in this browser only, and never sent anywhere. Clearing your browser's data wipes it, so save a copy now and then. A copy also moves it to another device.</p>
		<div class="row">
			<button class="btn" onclick={save}>Save a copy</button>
			<button class="btn" onclick={() => picker.click()}>Load a copy</button>
			<input bind:this={picker} type="file" accept="application/json,.json" onchange={load} hidden aria-label="A saved copy of your progress" />
			{#if !clearing}<button class="btn ghost" onclick={() => (clearing = true)}>Delete it all</button>{/if}
		</div>
		{#if clearing}<div class="row"><span>This deletes your progress and code from this browser. It can't be undone.</span><button class="btn" onclick={() => (app.clear(), (clearing = false), app.say("Deleted"))}>Yes, delete it</button><button class="btn ghost" onclick={() => (clearing = false)}>Cancel</button></div>{/if}
		{#if problem}<p class="oops">{problem}</p>{/if}
	</section>

	<footer class="muted small stack">
		<p><b>Unofficial.</b> Made by Sico Software Ltd. Not made, reviewed or endorsed by Anthropic. Claude is Anthropic's trademark. Links were checked on {CHECKED}.</p>
		<p>The missions start from <a href={starter} download="course-coach.zip">this project</a>. <a href={SOURCE} target="_blank" rel="noopener noreferrer">Source on GitHub</a>: code is MIT, writing is CC BY 4.0.</p>
		<p>Python here is <a href="https://github.com/pyodide/pyodide" target="_blank" rel="noopener noreferrer">Pyodide</a> 0.28.3 (MPL 2.0). Type is Red Hat (SIL Open Font License). <a href={asset("licenses.txt")}>All licences</a>.</p>
	</footer>
</div>

{#if reviewing}<ReviewDialog m={reviewing} onclose={() => (reviewing = null)} />{/if}
{#if proving}<ProofDialog k={proving} onclose={() => (proving = null)} />{/if}

<style>
	.all {
		display: grid;
		gap: 44px;
	}
	.stats {
		gap: 8px 28px;
	}
	.stats b {
		font: 700 26px var(--f-display);
	}
	.between {
		justify-content: space-between;
	}
	.grid {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(100%, 220px), 1fr));
		gap: 12px;
	}
	.tile {
		background: var(--surface);
		border: 1px solid var(--line);
		border-radius: 8px;
		padding: 12px 14px;
		display: grid;
		gap: 8px;
		text-align: start;
		align-content: start;
	}
	.tile:hover {
		border-color: var(--ink);
	}
	.name {
		font: 700 19px var(--f-display);
	}
	.item {
		border-bottom: 1px solid var(--line);
	}
	.item > button {
		width: 100%;
		min-height: 48px;
		display: grid;
		grid-template-columns: 2em minmax(0, 1fr) auto;
		gap: 10px;
		align-items: center;
		padding: 10px 4px;
		background: none;
		border: 0;
		text-align: start;
	}
	.item > button:hover {
		background: var(--sunk);
	}
	.sub {
		gap: 2px 12px;
	}
	.n {
		color: var(--muted);
		font-weight: 700;
	}
	.n.cur {
		color: var(--accent);
	}
	.detail {
		padding: 4px 4px 20px;
	}
	table {
		border-collapse: collapse;
		width: 100%;
		font-size: 15px;
	}
	th,
	td {
		padding: 9px 10px 9px 0;
		text-align: start;
		border-bottom: 1px solid var(--line);
		vertical-align: top;
	}
	th {
		color: var(--muted);
	}
	@media (max-width: 640px) {
		thead {
			display: none;
		}
		tr {
			display: grid;
			gap: 4px;
			padding-block: 12px;
			border-bottom: 1px solid var(--line);
		}
		td {
			border: 0;
			padding: 0;
		}
	}
</style>
