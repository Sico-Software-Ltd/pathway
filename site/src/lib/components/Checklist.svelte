<script lang="ts">
	import { app } from "#lib/app.svelte.js";
	import { splitStep } from "#lib/mission.js";
	import type { Mission } from "#lib/types.js";
	let { m }: { m: Mission } = $props();
	const done = $derived(app.steps(m.id));
	const at = $derived(app.stepAt(m.id));
</script>

<ol class="plain">
	{#each m.steps as s, i (i)}
		<li class:is-done={done[i]} class:is-cur={i === at}>
			<button onclick={() => app.tick(m.id, i)} aria-pressed={done[i]} aria-label="Step {i + 1} {done[i] ? 'done' : 'not done'}">{done[i] ? "✓" : i + 1}</button><span>{splitStep(s).head}</span>
		</li>
	{/each}
</ol>

<style>
	ol {
		display: grid;
		gap: 8px;
	}
	li {
		display: grid;
		grid-template-columns: auto minmax(0, 1fr);
		gap: 10px;
		align-items: center;
	}
	.is-done span {
		color: var(--muted);
		text-decoration: line-through;
	}
	.is-cur span {
		font-weight: 700;
	}
	button {
		width: 44px;
		height: 44px;
		border-radius: 50%;
		border: 2px solid var(--line);
		background: var(--surface);
		font-weight: 700;
		padding: 0;
	}
	button[aria-pressed="true"] {
		background: var(--ok);
		border-color: var(--ok);
		color: var(--surface);
	}
</style>
