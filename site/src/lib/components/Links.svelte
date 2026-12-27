<script lang="ts">
	import { LINK_KIND } from "#lib/mission.js";
	import type { Link } from "#lib/types.js";
	let { links }: { links: Link[] } = $props();
</script>

<ul class="plain">
	{#each links as l, i (i)}<li><span class="small muted">{LINK_KIND[l.k]}</span><span><a href={l.u} target="_blank" rel="noopener noreferrer">{l.t}</a><small class="muted">{l.c}</small></span></li>{/each}
</ul>

<style>
	ul {
		display: grid;
		gap: 8px;
	}
	li {
		display: grid;
		grid-template-columns: 84px minmax(0, 1fr);
		gap: 10px;
	}
	small {
		display: block;
		font-size: 14px;
	}
</style>
