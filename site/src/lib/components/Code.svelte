<script lang="ts">
	import { highlight } from "#lib/highlight.js";
	/** Read-only Python. `first` numbers the lines from there; `here` marks one of them. */
	let { code, first = 0, here = 0, trouble = false }: { code: string; first?: number; here?: number; trouble?: boolean } = $props();
	const lines = $derived(highlight(code.replace(/\n+$/, "")));
</script>

<div class="code" class:nums={first > 0}>
	{#each lines as line, i (i)}<div class:here={here === i + 1} class:trouble={trouble && here === i + 1} data-n={first ? first + i : undefined}>{#each line as t, j (j)}{#if t.c === "gap"}<mark>{t.t}</mark>{:else if t.c}<i class={t.c}>{t.t}</i>{:else}{t.t}{/if}{:else}{" "}{/each}</div>{/each}
</div>

<style>
	.code {
		font: 15px/1.6 var(--f-mono);
		white-space: pre-wrap;
		overflow-wrap: anywhere;
		tab-size: 4;
	}
	.nums div {
		position: relative;
		padding: 0 8px 0 44px;
	}
	.nums div::before {
		content: attr(data-n);
		position: absolute;
		left: 0;
		width: 32px;
		text-align: end;
		color: var(--muted);
	}
	.here {
		background: color-mix(in srgb, var(--link) 22%, transparent);
		box-shadow: inset 4px 0 var(--link);
	}
	.trouble {
		background: color-mix(in srgb, var(--bad) 20%, transparent);
		box-shadow: inset 4px 0 var(--bad);
	}
	i {
		font-style: normal;
	}
	.co {
		color: var(--muted);
	}
	.st {
		color: var(--arch);
	}
	.kw {
		color: var(--fde);
	}
	.nu {
		color: var(--sec);
	}
	.de {
		color: var(--link);
	}
	mark {
		background: var(--accent);
		color: var(--accent-ink);
		border-radius: 2px;
	}
</style>
