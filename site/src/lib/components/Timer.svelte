<script lang="ts">
	import { onMount } from "svelte";
	import { app, key, lsGet, lsSet } from "#lib/app.svelte.js";
	/** A 25-minute sprint. It survives a reload, and ending it asks what you finished. */
	let { id, onend }: { id: string; onend: (minutes: number) => void } = $props();
	const KEY = key("timer");
	const TOTAL = 1500;
	let ends = $state<number | null>(null);
	let now = $state(Date.now());
	const left = $derived(ends === null ? TOTAL : Math.max(0, Math.round((ends - now) / 1000)));
	const ROUND = 2 * Math.PI * 19;
	let wake: { release(): Promise<void> } | null = null;

	function end(): void {
		if (ends === null) return;
		const min = Math.max(1, Math.round((TOTAL - left) / 60));
		ends = null;
		lsSet(KEY, null);
		void wake?.release().catch(() => {});
		app.logSprint(id, min);
		onend(min);
	}
	function start(): void {
		now = Date.now();
		ends = now + TOTAL * 1000;
		lsSet(KEY, { id, ends });
		if (app.status(id) === "todo") app.set(id, { s: "doing" });
		navigator.wakeLock?.request("screen").then((w) => (wake = w)).catch(() => {});
	}
	onMount(() => {
		const kept = lsGet<{ id: string; ends: number }>(KEY);
		// A timer left running overnight isn't a sprint.
		if (kept?.id === id && kept.ends > Date.now()) ends = kept.ends;
		else if (kept && kept.ends <= Date.now()) lsSet(KEY, null);
		const t = setInterval(() => {
			now = Date.now();
			if (ends !== null && now >= ends) end();
		}, 1000);
		return () => clearInterval(t);
	});
</script>

<div class="row">
	<svg viewBox="0 0 44 44" aria-hidden="true"><circle cx="22" cy="22" r="19" /><circle class="val" cx="22" cy="22" r="19" stroke-dasharray={ROUND} stroke-dashoffset={ROUND * (1 - left / TOTAL)} /></svg>
	<span class="clock">{String(Math.floor(left / 60)).padStart(2, "0")}:{String(left % 60).padStart(2, "0")}</span>
	{#if ends === null}<button class="btn" onclick={start}>Start a 25-minute sprint</button>{:else}<button class="btn" onclick={end}>Stop early</button>{/if}
</div>

<style>
	svg {
		width: 44px;
		height: 44px;
	}
	circle {
		fill: none;
		stroke-width: 5;
		stroke: var(--sunk);
	}
	.val {
		stroke: var(--accent);
		transform: rotate(-90deg);
		transform-origin: 50% 50%;
	}
	.clock {
		font: 700 32px/1 var(--f-display);
		font-variant-numeric: tabular-nums;
	}
</style>
