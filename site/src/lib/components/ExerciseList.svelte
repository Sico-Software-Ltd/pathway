<script lang="ts">
	import { app } from "#lib/app.svelte.js";
	import type { Exercise } from "#lib/types.js";
	let { current, mission, onpick }: { current: string; mission: string; onpick: (id: string) => void } = $props();
	const mine = $derived(mission ? app.piecesOf(mission) : []);
</script>

{#snippet rows(list: Exercise[])}
	<ul class="plain">
		{#each list as x (x.id)}
			<li>
				<button onclick={() => onpick(x.id)} aria-current={x.id === current ? "true" : undefined}>
					<span class="mark" class:on={app.solved(x.id)} aria-label={app.solved(x.id) ? "solved" : "not solved yet"}>{app.solved(x.id) ? "✓" : ""}</span><span>{x.t}</span><span class="muted small">{x.mins} min</span>
				</button>
			</li>
		{/each}
	</ul>
{/snippet}

<section class="stack" aria-label="Exercises">
	{#if mine.length}<h2>This mission's pieces</h2>{@render rows(mine)}{/if}
	<details>
		<summary>All {app.exercises.length} pieces</summary>
		{#each app.missions.filter((m) => app.piecesOf(m.id).length) as m (m.id)}<h3>{app.number.get(m.id)}. {m.t}</h3>{@render rows(app.piecesOf(m.id))}{/each}
	</details>
	<div><button class="btn" onclick={() => onpick("scratch")}>Open a blank page</button></div>
</section>

<style>
	h3 {
		margin-top: 18px;
	}
	li button {
		width: 100%;
		min-height: 44px;
		display: grid;
		grid-template-columns: 24px minmax(0, 1fr) auto;
		gap: 10px;
		align-items: center;
		background: none;
		border: 0;
		border-bottom: 1px solid var(--line);
		padding: 8px 4px;
		text-align: start;
	}
	li button:hover,
	li button[aria-current] {
		background: var(--sunk);
	}
	li button[aria-current] {
		font-weight: 700;
	}
	.mark {
		width: 22px;
		height: 22px;
		border: 2px solid var(--line);
		border-radius: 50%;
		display: grid;
		place-items: center;
		font-size: 13px;
		line-height: 1;
	}
	.mark.on {
		background: var(--ok);
		border-color: var(--ok);
		color: var(--surface);
	}
</style>
