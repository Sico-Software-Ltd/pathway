<script lang="ts">
	import { onMount } from "svelte";
	import { asset, resolve } from "$app/paths";
	import { key, lsGet } from "#lib/app.svelte.js";
	import { SOURCE } from "#lib/site.js";
	let back = $state(false);
	onMount(() => (back = !!(lsGet(key("practice")) ?? lsGet(key("main")))));
</script>

<svelte:head>
	<title>Pathway: learn to build with Claude (unofficial)</title>
	<meta name="description" content="A free, unofficial, hands-on course in building with Claude. 49 short Python exercises that run in your browser, and 46 missions that build one real app." />
</svelte:head>

<header class="hero">
	<div class="in">
		<p class="name"><img src={asset("favicon.svg")} alt="" width="36" height="36" />Pathway</p>
		<h1>Learn to build with Claude by building something</h1>
		<p class="lede">For people who get the ideas but forget the Python. Solve small pieces in the browser, then use them in a real app of your own.</p>
		<p class="row"><a class="btn primary" href={resolve("/(app)/practise")}>{back ? "Carry on" : "Start the first exercise"}</a><a class="btn" href={resolve("/(app)/everything")}>See what's in it</a></p>
		<p class="soft">Free, with no account. The first exercise takes about 2 minutes.</p>
	</div>
</header>

<main class="in">
	<section>
		<h2>Practise</h2>
		<p>49 exercises, 2 to 12 minutes each. Real Python runs in the page. Any line can explain itself, and you can watch your code run a step at a time. Claude's replies are scripted, so there's nothing to pay.</p>
	</section>
	<section>
		<h2>Build</h2>
		<p>46 missions, from your first API call to agents, MCP, evals and security. They all build one app on your own computer, in 25-minute sprints with Claude Code. This half needs Claude Code and your own API key, and both cost money.</p>
	</section>
	<section>
		<h2>Your progress stays here</h2>
		<p>It's kept in this browser and never sent anywhere. That also means clearing your browser's data wipes it, so save a copy now and then, under Everything.</p>
	</section>
	<footer class="muted small">
		<p><b>Unofficial.</b> Made by Sico Software Ltd. Not made, reviewed or endorsed by Anthropic. Claude is Anthropic's trademark.</p>
		<p><a href={SOURCE} rel="noopener noreferrer">Source on GitHub</a>. Code is MIT, writing is CC BY 4.0.</p>
	</footer>
</main>

<style>
	.hero {
		background: var(--band);
		color: #fff;
		padding-block: max(28px, env(safe-area-inset-top, 0px)) clamp(36px, 7vw, 72px);
	}
	.hero .in {
		display: grid;
		gap: 18px;
	}
	.hero :global(:focus-visible) {
		outline-color: #fff;
	}
	.name {
		display: flex;
		align-items: center;
		gap: 12px;
		font: 700 20px var(--f-display);
		margin-bottom: clamp(16px, 5vw, 48px);
	}
	h1 {
		font-size: clamp(34px, 6.4vw, 60px);
		max-width: 16ch;
	}
	.lede {
		font-size: clamp(17px, 2vw, 20px);
		max-width: 52ch;
	}
	.soft {
		color: var(--bandsoft);
	}
	.hero .btn:not(.primary) {
		background: none;
		color: #fff;
		border-color: #ffffff80;
	}
	.hero .primary {
		background: var(--pop);
		border-color: var(--pop);
		color: #24020f;
	}
	main {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(100%, 280px), 1fr));
		gap: 36px 48px;
		padding-block: 44px 64px;
	}
	section {
		display: grid;
		gap: 8px;
		align-content: start;
	}
	footer {
		grid-column: 1 / -1;
		border-top: 1px solid var(--line);
		padding-top: 20px;
		display: grid;
		gap: 6px;
	}
</style>
