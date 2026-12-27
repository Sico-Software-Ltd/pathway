<script lang="ts">
	import { message } from "#lib/message.js";
	import { play } from "#lib/python.svelte.js";
	import type { PlayResult } from "#lib/types.js";
	import Code from "./Code.svelte";
	/** Runs the code once, then lets you walk through it: the line, what every name holds, and what's been printed by then. */
	let { code, example }: { code: string; example: string } = $props();
	let r = $state.raw<PlayResult | null>(null);
	let problem = $state("");
	let i = $state(0);

	$effect(() => {
		const [c, e] = [code, example];
		r = null;
		i = 0;
		play(c, e, true).then(
			(got) => {
				if (c === code && e === example) r = got;
			},
			(err) => (problem = message(err)),
		);
	});
	const step = $derived(r?.steps[i]);
	const names = $derived(Object.entries(step?.vars ?? {}));
	const what = $derived.by(() => {
		if (!step) return "";
		const where = step.fn ? ` in ${step.fn}` : "";
		if (step.kind === "return") return `${step.fn ?? "It"} hands back ${step.value}`;
		if (step.kind === "error") return `It stops here${where}: ${step.value}`;
		return `About to run line ${step.line}${step.src === "example" ? " of the example" : ""}${where}`;
	});
	const last = $derived((r?.steps.length ?? 1) - 1);
	function keys(e: KeyboardEvent): void {
		if (e.key === "ArrowRight") i = Math.min(last, i + 1);
		else if (e.key === "ArrowLeft") i = Math.max(0, i - 1);
		else return;
		e.preventDefault();
	}
</script>

{#if problem}
	<p class="oops">Python didn't start ({problem}).</p>
{:else if !r}
	<p class="muted">Running it slowly…</p>
{:else if !step}
	<p class="oops">{r.error ? `${r.error.line ? `Line ${r.error.line}. ` : ""}${r.error.plain}` : "There's nothing to step through."}</p>
{:else}
	<!-- svelte-ignore a11y_no_noninteractive_element_interactions -->
	<section class="step" aria-label="Step through the code" onkeydown={keys}>
		<div class="row ctl">
			<button class="btn" onclick={() => (i = Math.max(0, i - 1))} disabled={i === 0}>Back</button>
			<button class="btn primary" onclick={() => (i = Math.min(last, i + 1))} disabled={i === last}>Next step</button>
			<input type="range" min="0" max={last} bind:value={i} aria-label="Step" />
			<span class="muted small">{i + 1} of {last + 1}{r.full ? "+" : ""}</span>
		</div>
		<p class="what" aria-live="polite" class:t-bad={step.kind === "error"}>{what}.</p>
		<div class="panes">
			<div class="src">
				<Code code={code} first={1} here={step.src === "code" ? step.line : 0} trouble={step.kind === "error"} />
				{#if example.trim()}
					<p class="lab ex">Then this uses it</p>
					<Code code={example} first={1} here={step.src === "example" ? step.line : 0} trouble={step.kind === "error"} />
				{/if}
			</div>
			<div class="now">
				<p class="lab">What the names hold{step.fn ? ` inside ${step.fn}` : ""}</p>
				{#if names.length}
					<dl>
						{#each names as [k, v] (k)}<dt class:new={step.changed.includes(k)}>{k}</dt><dd class:new={step.changed.includes(k)}>{v}</dd>{/each}
					</dl>
				{:else}<p class="muted small">Nothing yet.</p>{/if}
				{#if step.out}<p class="lab">Printed so far</p><pre>{r.out.slice(0, step.out)}</pre>{/if}
			</div>
		</div>
		{#if i === last}
			<p class="muted small">{r.full ? "That's the first 300 steps; the rest is more of the same." : r.error ? r.error.plain : "That's the end."}{r.out && !r.error ? ` It printed ${r.out.trimEnd().split("\n").length === 1 ? "one line" : `${r.out.trimEnd().split("\n").length} lines`} in all.` : ""}</p>
		{/if}
	</section>
{/if}

<style>
	.step {
		display: grid;
		gap: 12px;
	}
	.ctl input {
		flex: 1 1 120px;
		min-height: 44px;
		accent-color: var(--accent);
	}
	.what {
		font-weight: 700;
	}
	.panes {
		display: grid;
		grid-template-columns: minmax(0, 3fr) minmax(0, 2fr);
		gap: 16px;
		align-items: start;
	}
	@media (max-width: 640px) {
		.panes {
			grid-template-columns: minmax(0, 1fr);
		}
	}
	.src,
	.now {
		border: 1px solid var(--line);
		border-radius: 6px;
		padding: 10px 0;
	}
	.now {
		padding-inline: 12px;
		display: grid;
		gap: 8px;
	}
	.ex {
		padding: 12px 12px 4px;
	}
	dl {
		margin: 0;
		display: grid;
		grid-template-columns: auto minmax(0, 1fr);
		font: 14px/1.5 var(--f-mono);
	}
	dt,
	dd {
		margin: 0;
		padding: 3px 8px;
		overflow-wrap: anywhere;
	}
	dt {
		font-weight: 600;
	}
	.new {
		background: color-mix(in srgb, var(--pop) 24%, transparent);
	}
</style>
