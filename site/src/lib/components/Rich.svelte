<script lang="ts">
	/** Text where `backticks` mark code. Everything is escaped; nothing else is markup. */
	let { text }: { text: string } = $props();
	const parts = $derived(text.split(/`([^`]+)`/));
</script>

{#each parts as part, i (i)}{#if i % 2}<code>{part}</code>{:else}{part}{/if}{/each}
