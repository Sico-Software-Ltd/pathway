<script lang="ts">
	import type { Review } from "#lib/progress.js";
	let { r }: { r: Review } = $props();
	const ICON = { yes: ["✓", "t-ok"], partial: ["◐", "t-warn"], no: ["✗", "t-bad"], unknown: ["?", "muted"] } as const;
</script>

<div class="sunk">
	<p class="lab">Last review, {r.at.slice(0, 10)}</p>
	<p><b>{r.verdict === "pass" ? "Pass" : "Needs another pass"}</b></p>
	<ul class="plain">{#each r.checks as c, i (i)}<li><span class={ICON[c.met][1]} aria-label={c.met}>{ICON[c.met][0]}</span> {c.check}{#if c.evidence}<span class="muted small">: {c.evidence}</span>{/if}</li>{/each}</ul>
	{#if r.explain}<p class="small"><b>Explaining it back: {r.explain.verdict}.</b> {r.explain.note}</p>{/if}
	{#if r.next}<p class="small"><b>Next:</b> {r.next}</p>{/if}
</div>
