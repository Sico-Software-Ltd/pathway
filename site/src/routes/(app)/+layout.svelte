<script lang="ts">
	import { onMount, type Snippet } from "svelte";
	import { resolve } from "$app/paths";
	import { page } from "$app/state";
	import { app } from "#lib/app.svelte.js";
	let { children }: { children: Snippet } = $props();

	const TABS = [["/(app)/practise", "Practise"], ["/(app)/build", "Build"], ["/(app)/everything", "Everything"]] as const;
	const groups = $derived(app.missions.map((m) => app.piecesOf(m.id)).filter((g) => g.length));
	const solved = $derived(app.exercises.filter((x) => app.solved(x.id)).length);
	const steps = $derived(app.missions.reduce((n, m) => n + app.steps(m.id).filter(Boolean).length, 0));
	const allSteps = $derived(app.missions.reduce((n, m) => n + m.steps.length, 0));

	onMount(() => void app.load());
</script>

<svelte:window onstorage={(e) => app.heard(e)} />

<header class="band">
	<div class="in">
		<div class="row top"><h1><a href={resolve("/")}>Pathway</a></h1><span class="soft small">Unofficial</span></div>
		<div class="strip" aria-hidden="true">{#each groups as g (g[0]?.m)}<span style="flex-grow:{g.length}">{#each g as x (x.id)}<i class:on={app.solved(x.id)}></i>{/each}</span>{/each}</div>
		<p class="soft">{#if app.content}{solved} of {app.exercises.length} pieces solved here. {steps} of {allSteps} steps built in your project.{:else}&nbsp;{/if}</p>
		<nav aria-label="Views">{#each TABS as [href, name] (href)}<a href={resolve(href)} aria-current={page.url.pathname === resolve(href) ? "page" : undefined}>{name}</a>{/each}</nav>
	</div>
</header>

<main class="in">
	{#if app.forgetful}<p class="oops">This browser won't store anything, so your progress ends with this visit. A private window does that, and so does a full disk.</p>{/if}
	{#if app.content}{@render children()}
	{:else if app.problem}<p class="oops">Couldn't load the course: {app.problem}.</p><p><button class="btn" onclick={() => location.reload()}>Try again</button></p>
	{:else}<p class="muted">Loading…</p>{/if}
</main>

{#if app.toast}<div class="toast" role="status">{app.toast}</div>{/if}

<style>
	.band {
		background: var(--band);
		color: #fff;
		padding-top: max(16px, env(safe-area-inset-top, 0px));
	}
	.band :global(:focus-visible) {
		outline-color: #fff;
	}
	.top {
		justify-content: space-between;
	}
	.soft {
		color: var(--bandsoft);
	}
	.strip {
		display: flex;
		gap: clamp(3px, 0.5vw, 6px);
		margin-block: 14px 6px;
	}
	.strip span {
		display: flex;
		gap: 2px;
		flex: 1 1 0;
	}
	.strip i {
		height: 12px;
		flex: 1 1 0;
		min-width: 3px;
		background: #ffffff2e;
	}
	.strip i.on {
		background: var(--pop);
	}
	h1 a {
		color: inherit;
		text-decoration: none;
	}
	nav {
		display: flex;
		gap: 4px;
		margin-top: 14px;
	}
	nav a {
		color: var(--bandsoft);
		min-height: 48px;
		padding: 11px 18px;
		font: 700 17px var(--f-display);
		border-radius: 8px 8px 0 0;
		text-decoration: none;
	}
	nav a[aria-current] {
		background: var(--bg);
		color: var(--ink);
	}
	@media (max-width: 480px) {
		nav {
			gap: 0;
			margin-inline: -8px;
		}
		nav a {
			padding: 12px 9px;
			font-size: 15px;
		}
	}
	main {
		padding-block: 24px 64px;
	}
	.toast {
		position: fixed;
		left: 50%;
		transform: translateX(-50%);
		bottom: calc(18px + env(safe-area-inset-bottom, 0px));
		background: var(--ink);
		color: var(--bg);
		padding: 12px 18px;
		border-radius: 6px;
		font-weight: 700;
		z-index: 20;
		max-width: calc(100vw - 32px);
	}
</style>
