<script lang="ts">
	import { app } from "#lib/app.svelte.js";
	import IdeaCard from "./IdeaCard.svelte";
	/** "How do I write that again?": every idea and every snippet the course teaches, by what it does or how it looks. */
	let { onpick }: { onpick: (id: string) => void } = $props();
	let find = $state("");
	const words = $derived(find.toLowerCase().split(/\s+/).filter(Boolean));
	const has = (text: string): boolean => words.every((w) => text.toLowerCase().includes(w));

	const ideas = $derived(words.length ? [...app.ideas.values()].filter((c) => has(`${c.name} ${c.what} ${c.why} ${c.trap}`)) : []);
	const snippets = $derived.by(() => {
		const all = new Map<string, { code: string; does: string; x: string }>();
		for (const x of app.exercises) for (const [code, does] of x.need) if (!all.has(code)) all.set(code, { code, does, x: x.id });
		return words.length ? [...all.values()].filter((s) => has(`${s.code} ${s.does}`)) : [...all.values()].filter((s) => app.solved(s.x)).slice(-6).reverse();
	});
</script>

<section class="stack" aria-labelledby="find-h">
	<h2 id="find-h">How do I write that again?</h2>
	<input type="search" bind:value={find} placeholder="Try: missing key, loop, round" aria-label="Search the syntax" autocapitalize="off" autocomplete="off" />
	{#if ideas.length}
		<div>{#each ideas.slice(0, 8) as idea (idea.id)}<details><summary><code>{idea.name}</code></summary><IdeaCard {idea} title={false} /></details>{/each}</div>
	{/if}
	{#if snippets.length}
		<ul class="plain">
			{#each snippets.slice(0, 8) as s (s.code)}<li><code>{s.code}</code><span class="muted">{s.does} <button class="linkbtn" onclick={() => onpick(s.x)}>Practise it</button></span></li>{/each}
		</ul>
	{/if}
	{#if !ideas.length && !snippets.length}
		<p class="muted">{words.length ? "Nothing here uses those words. Try the Python word itself, like “sorted” or “dictionary”." : `Search all ${app.ideas.size} ideas, or solve a piece and its syntax turns up here.`}</p>
	{/if}
</section>

<style>
	ul {
		display: grid;
		gap: 10px;
	}
	li {
		display: grid;
		gap: 2px;
		font-size: 15px;
	}
	li code {
		font-weight: 600;
		background: var(--sunk);
		padding: 4px 8px;
		border-radius: 4px;
		justify-self: start;
		white-space: pre-wrap;
	}
	details {
		border-bottom: 1px solid var(--line);
	}
</style>
