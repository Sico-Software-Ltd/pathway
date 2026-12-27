<script lang="ts">
	import { goto } from "$app/navigation";
	import { resolve } from "$app/paths";
	import { app, plural } from "#lib/app.svelte.js";
	import type { Exercise } from "#lib/types.js";
	import Bench from "#lib/components/Bench.svelte";
	import Cards from "#lib/components/Cards.svelte";
	import ExerciseList from "#lib/components/ExerciseList.svelte";
	import Find from "#lib/components/Find.svelte";

	const BLANK: Exercise = {
		id: "scratch", m: "", s: 0, mins: 0, t: "Blank page", say: "Try anything. The practice Claude is here too: script a reply, then call it.",
		need: [["import fake_anthropic as claude", "the practice stand-in"], ['claude.script("Hello!")', "what it should say next"]], ideas: [["import"], ["script"]],
		start: 'import anthropic\nimport fake_anthropic as claude\n\nclaude.script("Hello from practice Claude")\n\nclient = anthropic.Anthropic()\nreply = client.messages.create(\n    model="claude-haiku-5-5",\n    max_tokens=100,\n    messages=[{"role": "user", "content": "Hi"}],\n)\nprint(reply.content[0].text)\nprint(reply.usage.input_tokens, "tokens in")\n',
		hints: [], sol: "", chk: "", then: "", example: "", ask: "", answer: "",
	};
	/** Not part of the course: the blank page. */
	let extra = $state.raw<Exercise | null>(null);
	let recalling = $state(false);
	let top: HTMLElement;
	const x = $derived(extra ?? app.current);
	const known = $derived(app.cards.filter((c) => app.practice.cards[c.id]).length);

	// The one you're on stays put once you've solved it, until you choose to move.
	$effect(() => {
		if (!app.at && app.current) app.pin(app.current.id);
	});
	function pick(id: string): void {
		extra = id === "scratch" ? BLANK : null;
		if (id !== "scratch") app.pin(id);
		recalling = false;
		top.scrollIntoView({ block: "start" });
	}
	function build(mission: string): void {
		app.pin(null);
		app.swap = Math.max(0, app.candidates.indexOf(mission));
		void goto(resolve("/(app)/build"));
	}
</script>

<svelte:head><title>Practise | Pathway</title></svelte:head>

<div bind:this={top}>
	{#if recalling}
		<Cards ondone={() => (recalling = false)} />
	{:else}
		{#if known}
			<div class="row bar">
				{#if app.due.length}<span><b>{plural(app.due.length, "line")} to recall.</b> About {plural(Math.max(1, Math.round(app.due.length / 4)), "minute")}. Good for low energy.</span><button class="btn" onclick={() => (recalling = true)}>Recall them</button>
				{:else}<span class="muted">Nothing to recall today. {plural(known, "line")} in rotation.</span>{/if}
			</div>
		{/if}
		{#if x}{#key x.id}<Bench {x} onbuild={build} />{/key}{/if}
	{/if}
</div>
<div class="under">
	<ExerciseList current={x?.id ?? ""} mission={x?.m ?? ""} onpick={pick} />
	<Find onpick={pick} />
</div>

<style>
	.bar {
		justify-content: space-between;
		padding-bottom: 18px;
	}
	.under {
		display: grid;
		grid-template-columns: minmax(0, 7fr) minmax(0, 5fr);
		gap: 32px 44px;
		margin-top: 36px;
		padding-top: 28px;
		border-top: 1px solid var(--line);
	}
	@media (max-width: 860px) {
		.under {
			grid-template-columns: minmax(0, 1fr);
		}
	}
</style>
