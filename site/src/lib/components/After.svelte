<script lang="ts">
	import { app } from "#lib/app.svelte.js";
	import { message } from "#lib/message.js";
	import { play } from "#lib/python.svelte.js";
	import type { Exercise, PlayResult } from "#lib/types.js";
	import Code from "./Code.svelte";
	import Rich from "./Rich.svelte";
	import Stepper from "./Stepper.svelte";
	/** Once it works: guess what it does, then say why. Both optional. */
	let { x, code }: { x: Exercise; code: string } = $props();

	const p = $derived(app.ex(x.id));
	let tab = $state<"predict" | "say">("predict");
	let guess = $state("");
	let shown = $state.raw<PlayResult | null>(null);
	let stepping = $state(false);
	let said = $state("");
	let answer = $state(false);
	let busy = $state(false);
	let problem = $state("");

	const tidy = (s: string): string => s.replace(/\s+/g, " ").trim();
	const right = $derived(!!shown && !shown.error && tidy(guess) === tidy(shown.out));

	async function reveal(): Promise<void> {
		busy = true;
		problem = "";
		try {
			shown = await play(code, x.example, false);
			app.setEx(x.id, { predicted: true });
		} catch (e) {
			problem = message(e);
		}
		busy = false;
	}
	function compare(): void {
		answer = !answer;
		if (answer && said.trim() && !p?.said) app.setEx(x.id, { said: true });
	}
</script>

<section class="after" aria-label="Make it stick">
	<div class="row" role="group" aria-label="Make it stick">
		<b>Make it stick</b>
		<button class="btn" aria-pressed={tab === "predict"} onclick={() => (tab = "predict")}>Guess the output{p?.predicted ? " ✓" : ""}</button>
		<button class="btn" aria-pressed={tab === "say"} onclick={() => (tab = "say")}>Say why{p?.said ? " ✓" : ""}</button>
	</div>

	{#if tab === "predict"}
		<p>This uses the code you just wrote. What will it print?</p>
		<div class="sunk"><Code code={x.example} /></div>
		{#if !shown}
			<label class="small muted" for="guess">Your guess. Being wrong is the useful part.</label>
			<textarea id="guess" bind:value={guess} spellcheck="false" autocapitalize="off"></textarea>
			<div class="row"><button class="btn primary" onclick={reveal} disabled={busy}>{busy ? "Running…" : "See what it prints"}</button></div>
		{:else}
			{#if shown.out}<pre class="out">{shown.out}</pre>{/if}
			{#if shown.error}<p class="oops">{shown.error.plain}</p>{/if}
			<p aria-live="polite">{#if !guess.trim()}{:else if right}<b class="t-ok">Exactly right.</b>{:else}<b>You guessed:</b> <code>{guess.trim()}</code>. Step through it to find where the two part ways.{/if}</p>
			{#if stepping}<Stepper {code} example={x.example} />{:else}<div class="row"><button class="btn" class:primary={!right} onclick={() => (stepping = true)}>Watch it run, line by line</button></div>{/if}
		{/if}
	{:else}
		<p><b><Rich text={x.ask} /></b></p>
		<label class="small muted" for="said">In your own words first. Rough is fine.</label>
		<textarea id="said" bind:value={said}></textarea>
		<div class="row"><button class="btn" class:primary={!!said.trim() && !answer} onclick={compare} aria-expanded={answer}>{answer ? "Hide the answer" : "Compare with the answer"}</button></div>
		{#if answer}<p class="sunk"><Rich text={x.answer} /></p>{/if}
	{/if}
	{#if problem}<p class="oops">{problem}</p>{/if}
</section>

<style>
	.after {
		display: grid;
		gap: 12px;
		padding-top: 16px;
		border-top: 1px solid var(--line);
	}
	.out {
		border: 1px solid var(--line);
		border-inline-start: 4px solid var(--ok);
		border-radius: 6px;
		padding: 10px 12px;
	}
</style>
