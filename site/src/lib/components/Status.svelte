<script lang="ts">
	import { app } from "#lib/app.svelte.js";
	import { STATUS } from "#lib/mission.js";
	let { id, proof = false }: { id: string; proof?: boolean } = $props();
	const s = $derived(app.status(id));
</script>

<span class="small {s === 'doing' ? 't-warn' : s === 'done' || s === 'self' || s === 'known' ? 't-ok' : 'muted'}">{proof && s === "todo" ? "unproven" : STATUS[s]}</span>
