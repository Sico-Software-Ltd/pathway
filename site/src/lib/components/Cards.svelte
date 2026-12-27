<script lang="ts">
	import { addDays, app, today } from "#lib/app.svelte.js";
	import type { Card } from "#lib/types.js";
	import Rich from "./Rich.svelte";
	/** Recall: one blank each, further apart every time you get it right. */
	let { ondone }: { ondone: () => void } = $props();
	const GAPS = [1, 3, 7, 16, 35];

	let list = $state.raw<Card[]>([...app.due]);
	// svelte-ignore state_referenced_locally
	const total = list.length;
	let i = $state(0);
	let first = $state(0);
	let answer = $state("");
	let shown = $state<"" | "right" | "wrong">("");
	const missed = new Set<string>();
	const card = $derived(list[i]);
	const parts = $derived(card?.code.split("___") ?? []);
	const tidy = (s: string): string => s.replace(/\s+/g, "").replace(/[\u2018\u2019]/g, "'").replace(/[\u201c\u201d]/g, '"');

	function go(e: SubmitEvent): void {
		e.preventDefault();
		if (!card) return;
		if (shown) {
			shown = "";
			answer = "";
			i++;
			return;
		}
		const right = card.a.some((a) => tidy(a) === tidy(answer));
		if (!missed.has(card.id)) {
			if (right) {
				const box = Math.min((app.practice.cards[card.id]?.box ?? 0) + 1, GAPS.length - 1);
				app.setCard(card.id, { box, due: addDays(today(), GAPS[box] ?? 1) });
				first++;
			} else {
				app.setCard(card.id, { box: 0, due: addDays(today(), 1) });
				missed.add(card.id);
				list = [...list, card];
			}
		}
		shown = right ? "right" : "wrong";
	}
	const focus = (el: HTMLInputElement): void => el.focus({ preventScroll: true });
</script>

{#if !card}
	<section class="card">
		<h2 class="big">Done for today</h2>
		<p>{first} of {total} first time. The ones you missed come back tomorrow.</p>
		<div class="row"><button class="btn primary" onclick={ondone}>Back to practice</button></div>
	</section>
{:else}
	<form class="card" onsubmit={go}>
		<p class="muted">{i < total ? `Recall ${i + 1} of ${total}` : "Once more"}</p>
		<h2 class="big">{card.q}</h2>
		{#key i}<p class="blank">{parts[0]}<input type="text" bind:value={answer} {@attach focus} readonly={!!shown} size={Math.max(3, (card.a[0]?.length ?? 3) + 1)} aria-label="The missing piece" autocapitalize="off" autocomplete="off" autocorrect="off" spellcheck="false" />{parts[1]}</p>{/key}
		{#if shown}<p class={shown === "right" ? "yes" : "oops"} aria-live="polite">{#if shown === "right"}<b>Yes.</b>{:else}<b>It's <code>{card.a[0]}</code>.</b>{/if} <Rich text={card.why} /></p>{/if}
		<div class="row"><button class="btn primary">{shown ? "Next" : "Check"}</button><button class="btn" type="button" onclick={ondone}>Stop here</button></div>
	</form>
{/if}

<style>
	.card {
		display: grid;
		gap: 18px;
		max-width: 720px;
		margin: clamp(8px, 4vw, 48px) auto;
	}
	.blank {
		font: clamp(17px, 2.6vw, 22px) / 2.1 var(--f-mono);
		white-space: pre-wrap;
		overflow-wrap: anywhere;
		background: var(--sunk);
		padding: 14px 18px;
		border-radius: 8px;
	}
	.blank input {
		display: inline-block;
		width: auto;
		max-width: 100%;
		font: inherit;
		line-height: 1.4;
		padding: 2px 8px;
		border: 2px solid var(--accent);
	}
</style>
