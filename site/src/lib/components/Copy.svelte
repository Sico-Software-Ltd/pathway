<script lang="ts">
	import { app } from "#lib/app.svelte.js";
	let { text, label, said = "Copied. Paste it into Claude Code." }: { text: string; label: string; said?: string } = $props();
	let stuck = $state(false);
	async function copy(): Promise<void> {
		try {
			await navigator.clipboard.writeText(text);
			app.say(said);
		} catch {
			stuck = true;
		}
	}
</script>

<button class="btn" onclick={copy}>{label}</button>
{#if stuck}<textarea readonly aria-label="Copy this by hand" onfocus={(e) => e.currentTarget.select()}>{text}</textarea>{/if}
