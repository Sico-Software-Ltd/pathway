<script lang="ts">
	import "../fonts.css";
	import "../app.css";
	import type { Snippet } from "svelte";
	let { children }: { children: Snippet } = $props();
</script>

{@render children()}
