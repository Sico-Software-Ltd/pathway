<script lang="ts">
	import { message } from "#lib/message.js";
	import { play } from "#lib/python.svelte.js";
	import type { Idea } from "#lib/types.js";
	import Code from "./Code.svelte";
	import Rich from "./Rich.svelte";
	/** One Python idea: what it does, why you'd want it, what goes wrong, and a few lines to run. */
	let { idea, title = true }: { idea: Idea; title?: boolean } = $props();
	let out = $state<string | null>(null);
	let busy = $state(false);

	async function run(): Promise<void> {
		busy = true;
		try {
			const r = await play(idea.demo, "", false);
			out = r.out + (r.error ? `${r.error.raw || r.error.plain}\n` : "");
		} catch (e) {
			out = `Python didn't start (${message(e)}).`;
		}
		busy = false;
	}
</script>

<div class="idea">
	{#if title}<h4><code>{idea.name}</code></h4>{/if}
	<p><Rich text={idea.what} /></p>
	<dl>
		<dt>Why</dt>
		<dd><Rich text={idea.why} /></dd>
		<dt>Watch out</dt>
		<dd><Rich text={idea.trap} /></dd>
	</dl>
	<div class="demo"><Code code={idea.demo} /></div>
	{#if out === null}
		<p class="row"><button class="btn" onclick={run} disabled={busy}>{busy ? "Running…" : "Run it"}</button><span class="muted small">Guess what it prints first.</span></p>
	{:else}
		<pre class="out" aria-live="polite">{out || "(printed nothing)"}</pre>
	{/if}
</div>

<style>
	.idea {
		display: grid;
		gap: 10px;
		padding: 4px 0 8px;
	}
	dl {
		display: grid;
		grid-template-columns: auto minmax(0, 1fr);
		gap: 6px 12px;
		margin: 0;
	}
	dt {
		font-weight: 700;
	}
	dd {
		margin: 0;
	}
	.demo,
	.out {
		border: 1px solid var(--line);
		background: var(--surface);
		border-radius: 6px;
		padding: 10px 12px;
	}
	.out {
		border-inline-start: 4px solid var(--ok);
	}
</style>
