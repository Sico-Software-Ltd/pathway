<script lang="ts">
	import { resolve } from "$app/paths";
	import { page } from "$app/state";
	import { clearStored } from "#lib/app.svelte.js";
	const missing = $derived(page.status === 404);
	let sure = $state(false);
</script>

<svelte:head><title>{missing ? "Not here" : "Something broke"} | Pathway</title></svelte:head>
<main class="in stack" style="padding-block: 48px">
	<h1>{missing ? "There's no page here" : "Something went wrong"}</h1>
	<p><a href={resolve("/")}>Back to the start</a></p>
	{#if !missing}
		<p>If it keeps happening, the progress saved in this browser may be the cause. Deleting it can't be undone.</p>
		<div class="row">
			{#if sure}<button class="btn" onclick={() => (clearStored(), location.reload())}>Yes, delete my progress</button><button class="btn ghost" onclick={() => (sure = false)}>Cancel</button>
			{:else}<button class="btn" onclick={() => (sure = true)}>Delete my progress</button>{/if}
		</div>
	{/if}
</main>
