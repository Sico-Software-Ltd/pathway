<script lang="ts">
	import { app } from "#lib/app.svelte.js";
	import { message } from "#lib/message.js";
	import { readLines } from "#lib/python.svelte.js";
	import type { ReadResult } from "#lib/types.js";
	import Code from "./Code.svelte";
	import IdeaCard from "./IdeaCard.svelte";
	import Rich from "./Rich.svelte";
	/**
	 * What each line does, in words, read from the code as it is now. The words
	 * come from Python's own parser (practice/reader.py), not a model, so they
	 * can't be made up.
	 */
	let { code, here = 0 }: { code: string; here?: number } = $props();

	let result = $state.raw<ReadResult | null>(null);
	let problem = $state("");
	let open = $state<number | null>(null);
	const source = $derived(code.split("\n"));

	$effect(() => {
		const now = code;
		const t = setTimeout(
			async () => {
				try {
					const r = await readLines(now);
					if (now === code) result = r;
				} catch (e) {
					problem = message(e);
				}
			},
			result ? 350 : 0,
		);
		return () => clearTimeout(t);
	});
</script>

<section class="lines" aria-label="What each line does">
	{#if problem}
		<p class="oops">Python didn't start ({problem}).</p>
	{:else if !result}
		<p class="muted">Reading your code…</p>
	{:else}
		{#if result.error}<p class="oops"><b>Line {result.error.line}</b> isn't finished Python yet, so it can't be read: <Rich text={result.error.text} />.{result.rows.length ? "" : " Fix that and the explanations come back."}</p>{/if}
		<ol class="plain">
			{#each result.rows as r (`${r.line}-${r.text}`)}
				<li class:here={here >= r.line && here <= r.end}>
					<button class="say" onclick={() => (open = open === r.line ? null : r.line)} aria-expanded={open === r.line}>
						<span class="n">{r.line}</span><span><Rich text={r.text} />.</span>
					</button>
					{#if open === r.line}
						<div class="deep">
							<div class="its"><Code code={source.slice(r.line - 1, r.end).join("\n")} /></div>
							{#each r.ids as id (id)}
								{@const idea = app.ideas.get(id)}
								{#if idea}<details><summary><code>{idea.name}</code></summary><IdeaCard {idea} title={false} /></details>{/if}
							{/each}
						</div>
					{/if}
				</li>
			{/each}
		</ol>
	{/if}
</section>

<style>
	.lines {
		display: grid;
		gap: 10px;
	}
	li {
		border-bottom: 1px solid var(--line);
	}
	li.here {
		box-shadow: inset 4px 0 var(--link);
	}
	.say {
		width: 100%;
		display: grid;
		grid-template-columns: 28px minmax(0, 1fr);
		gap: 10px;
		padding: 10px 8px;
		min-height: 44px;
		background: none;
		border: 0;
		text-align: start;
	}
	.say:hover,
	.say[aria-expanded="true"] {
		background: var(--sunk);
	}
	.n {
		font-family: var(--f-mono);
		color: var(--muted);
		text-align: end;
	}
	.deep {
		display: grid;
		gap: 6px;
		padding: 10px 8px 14px 46px;
	}
	@media (max-width: 480px) {
		.deep {
			padding-inline-start: 12px;
		}
	}
	summary {
		padding-block: 8px;
	}
</style>
