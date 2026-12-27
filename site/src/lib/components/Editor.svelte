<script lang="ts">
	import { tick } from "svelte";
	import { startPython } from "#lib/python.svelte.js";
	import Code from "./Code.svelte";
	/** A textarea with coloured code behind it. `bad` marks a line; `here` is where the caret is, so other panels can follow it. */
	let { value = $bindable(), bad = 0, here = $bindable(0), onrun, onedit }: { value: string; bad?: number; here?: number; onrun: () => void; onedit: () => void } = $props();

	let box: HTMLTextAreaElement;
	let escaped = false;
	const KEYS = ["→|", "(", ")", "[", "]", "{", "}", '"', "_", ":", "=", "."];

	const caret = (): void => {
		here = value.slice(0, box.selectionStart).split("\n").length;
	};
	/** Type for you, in a way the browser's own undo understands. */
	function type(text: string, back = 0): void {
		box.focus();
		if (back) box.setSelectionRange(box.selectionStart - back, box.selectionEnd);
		const done = text ? document.execCommand("insertText", false, text) : document.execCommand("delete");
		if (!done) {
			box.setRangeText(text, box.selectionStart, box.selectionEnd, "end");
			box.dispatchEvent(new Event("input", { bubbles: true }));
		}
	}
	function keydown(e: KeyboardEvent): void {
		const at = box.selectionStart;
		const line = value.slice(value.lastIndexOf("\n", at - 1) + 1, at);
		if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) {
			e.preventDefault();
			onrun();
		} else if (e.key === "Escape") {
			escaped = true;
			return;
		} else if (e.key === "Tab" && !escaped && !e.shiftKey) {
			e.preventDefault();
			type("    ".slice(line.length % 4));
		} else if (e.key === "Enter" && !e.isComposing && !e.shiftKey) {
			e.preventDefault();
			type(`\n${/^ */.exec(line)?.[0] ?? ""}${/:\s*(#.*)?$/.test(line) ? "    " : ""}`);
		} else if (e.key === "Backspace" && at === box.selectionEnd && /^ +$/.test(line) && line.length % 4 === 0) {
			e.preventDefault();
			type("", 4);
		}
		escaped = false;
	}
	async function input(): Promise<void> {
		// Phone keyboards curl quotes, which Python can't read.
		const straight = box.value.replace(/[\u201c\u201d]/g, '"').replace(/[\u2018\u2019]/g, "'");
		const at = box.selectionStart;
		const changed = straight !== box.value;
		value = straight;
		if (changed) {
			await tick();
			box.setSelectionRange(at, at);
		}
		caret();
		onedit();
	}
</script>

<div class="ed">
	<div class="paint" aria-hidden="true"><Code code={value.endsWith("\n") ? `${value} ` : value} first={1} here={bad} trouble /></div>
	<textarea
		bind:this={box}
		{value}
		oninput={input}
		onkeydown={keydown}
		onkeyup={caret}
		onclick={caret}
		onfocus={() => startPython()}
		aria-label="Your Python. Tab indents; press Escape then Tab to move on."
		spellcheck="false"
		autocapitalize="off"
		autocomplete="off"
		{...{ autocorrect: "off" }}></textarea>
</div>
<div class="keys" role="group" aria-label="Python keys">
	{#each KEYS as k (k)}<button type="button" onpointerdown={(e) => e.preventDefault()} onclick={() => type(k === "→|" ? "    " : k)} aria-label={k === "→|" ? "Indent" : k}>{k}</button>{/each}
</div>

<style>
	.ed {
		position: relative;
		border: 2px solid var(--frame);
		border-radius: 8px;
		background: linear-gradient(90deg, var(--sunk) 38px, var(--surface) 38px);
		overflow: hidden;
	}
	.ed:focus-within {
		border-color: var(--link);
	}
	.paint {
		min-height: 210px;
		padding-block: 12px;
	}
	.paint :global(.code),
	textarea {
		font: 16px/1.6 var(--f-mono);
		letter-spacing: 0;
		white-space: pre-wrap;
		overflow-wrap: anywhere;
		tab-size: 4;
	}
	textarea {
		position: absolute;
		inset: 0;
		width: 100%;
		height: 100%;
		min-height: 0;
		padding: 12px 8px 12px 44px;
		background: none;
		border: 0;
		border-radius: 0;
		color: transparent;
		caret-color: var(--ink);
		resize: none;
		overflow: hidden;
		outline: 0;
	}
	textarea::selection {
		background: color-mix(in srgb, var(--link) 35%, transparent);
	}
	.keys {
		display: none;
		gap: 4px;
	}
	.keys button {
		flex: 1 0 24px;
		height: 44px;
		border: 1px solid var(--line);
		background: var(--sunk);
		border-radius: 6px;
		font: 600 17px var(--f-mono);
		padding: 0;
	}
	@media (pointer: coarse) {
		.keys {
			display: flex;
		}
	}
</style>
