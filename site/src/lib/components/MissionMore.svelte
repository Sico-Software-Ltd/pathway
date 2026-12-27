<script lang="ts">
	import { app } from "#lib/app.svelte.js";
	import type { Mission } from "#lib/types.js";
	import Links from "./Links.svelte";
	import ReviewCard from "./ReviewCard.svelte";
	let { m }: { m: Mission } = $props();
	let sure = $state(false);
	const review = $derived(app.item(m.id)?.review);
	const started = $derived(app.status(m.id) !== "todo" || app.steps(m.id).some(Boolean));
</script>

<details>
	<summary>Mission details: done-when, rubric, all reading ({m.learn.length})</summary>
	<div class="stack">
		<div class="sunk"><p class="lab">Done when</p><p>{m.done}</p></div>
		<div><p class="lab">Rubric for the review</p><ol class="small">{#each m.rubric as r, i (i)}<li>{r}</li>{/each}</ol></div>
		<div><p class="lab">All reading</p><Links links={m.learn} /></div>
		{#if m.pre.length}<p class="muted small">Builds on: {m.pre.map((p) => app.mission.get(p)?.t ?? p).join(", ")}</p>{/if}
		{#if review}<ReviewCard r={review} />{/if}
		{#if sure}
			<div class="row"><span class="small">Clear this mission's ticks, note and review?</span><button class="btn" onclick={() => (app.set(m.id, { s: "todo", review: null, steps: [], note: "" }), (sure = false), app.say("Mission reset"))}>Yes, reset</button><button class="btn ghost" onclick={() => (sure = false)}>Cancel</button></div>
			<p class="muted small">To reset the code too, run <code>/reset-mission {m.id}</code> in Claude Code.</p>
		{:else if started}<div><button class="btn ghost" onclick={() => (sure = true)}>Reset this mission</button></div>{/if}
	</div>
</details>

<style>
	ol {
		padding-left: 22px;
		display: grid;
		gap: 6px;
	}
</style>
