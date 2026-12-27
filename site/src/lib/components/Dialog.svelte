<script lang="ts">
	import type { Snippet } from "svelte";
	let { title, onclose, children }: { title: string; onclose: () => void; children: Snippet } = $props();
	const open = (el: HTMLDialogElement): void => el.showModal();
</script>

<dialog {@attach open} {onclose} aria-label={title}>
	<div class="stack">
		<div class="row head"><h3>{title}</h3><button class="btn ghost" onclick={onclose}>Close</button></div>
		{@render children()}
	</div>
</dialog>

<style>
	.head {
		justify-content: space-between;
	}
	h3 {
		font-size: 22px;
	}
</style>
