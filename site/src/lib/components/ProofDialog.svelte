<script lang="ts">
	import { app } from "#lib/app.svelte.js";
	import type { Proof } from "#lib/types.js";
	import Dialog from "./Dialog.svelte";
	import Links from "./Links.svelte";
	let { k, onclose }: { k: Proof; onclose: () => void } = $props();
	let said = $state("");
	let key = $state(false);
	function mark(known: boolean): void {
		app.set(k.id, known ? { s: "known" } : { s: "doing", note: "Shaky: read the linked sections, then try again." });
		app.say(known ? "Proven" : "Marked shaky");
		onclose();
	}
</script>

<Dialog title={k.t} {onclose}>
	<p>{k.q}</p>
	<label class="lab" for="pa">Your answer, before you look. Rough is fine.</label>
	<textarea id="pa" bind:value={said}></textarea>
	{#if key}
		<div class="sunk"><p class="lab">Answer</p><p>{k.a}</p></div>
		<p>Did yours cover the main points?</p>
		<div class="row"><button class="btn" onclick={() => mark(true)}>I know this</button><button class="btn" onclick={() => mark(false)}>Shaky</button></div>
	{:else}<div class="row"><button class="btn primary" onclick={() => (key = true)}>{said.trim() ? "Compare with the answer" : "Show the answer"}</button></div>{/if}
	<div><p class="lab">If it's shaky, read</p><Links links={k.learn} /></div>
</Dialog>
