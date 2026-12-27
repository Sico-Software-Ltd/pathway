<script lang="ts">
	import { app } from "#lib/app.svelte.js";
	import { message } from "#lib/message.js";
	import { reviewRequest } from "#lib/mission.js";
	import type { Review } from "#lib/progress.js";
	import { readPastedReview } from "#lib/review.js";
	import type { Mission } from "#lib/types.js";
	import Copy from "./Copy.svelte";
	import Dialog from "./Dialog.svelte";
	import ReviewCard from "./ReviewCard.svelte";
	let { m, onclose }: { m: Mission; onclose: () => void } = $props();
	let pasted = $state("");
	let problem = $state("");
	let result = $state.raw<Review | null>(null);

	function record(): void {
		problem = "";
		try {
			const r = readPastedReview(pasted, m.id);
			result = r;
			const pass = r.verdict === "pass";
			app.set(m.id, pass ? { review: r, s: "done", note: "", steps: m.steps.map(() => true) } : { review: r, s: "doing", ...(r.next ? { note: r.next } : {}) });
			if (pass) app.swap = 0;
			app.say(pass ? "Passed. Mission complete." : "Not yet. The feedback is saved as your next step.");
		} catch (e) {
			problem = message(e);
		}
	}
</script>

<Dialog title="Review: {m.t}" {onclose}>
	<div class="sunk"><p class="lab">Done when</p><p>{m.done}</p></div>
	<p class="small">In Claude Code, inside your repo, run <code>/evaluate-mission {m.id}</code>. It reads the code, runs the tests, asks you one question, then prints JSON to paste below.</p>
	<div class="row"><Copy text={reviewRequest(m)} label="Copy it as a prompt instead" /></div>
	<label class="lab" for="rv-json">Claude Code's JSON</label>
	<textarea id="rv-json" bind:value={pasted}></textarea>
	<div class="row"><button class="btn primary" disabled={!pasted.trim()} onclick={record}>Record review</button></div>
	{#if problem}<p class="oops">{problem}</p>{/if}
	{#if result}<ReviewCard r={result} />{/if}
	<div class="row"><button class="btn ghost" onclick={() => (app.set(m.id, { s: "self" }), (app.swap = 0), app.say("Marked done (self-reported)"), onclose())}>Mark done without a review</button></div>
</Dialog>
