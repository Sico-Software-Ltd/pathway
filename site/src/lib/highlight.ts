/** Python colouring as data, so Svelte escapes every character of it. */
export type Token = { readonly c: "" | "co" | "st" | "de" | "kw" | "nu" | "gap"; readonly t: string };

const KW = "def|return|if|elif|else|for|while|in|not|and|or|is|None|True|False|import|from|as|with|try|except|finally|raise|class|lambda|async|await|yield|break|continue|pass|del|global|nonlocal|assert";
const TOK = new RegExp(`(#[^\\n]*)|([rfbRFB]{0,2}(?:"""[\\s\\S]*?(?:"""|$)|'''[\\s\\S]*?(?:'''|$)|"(?:\\\\.|[^"\\\\\\n])*"?|'(?:\\\\.|[^'\\\\\\n])*'?))|(@\\w+)|\\b(${KW})\\b|\\b(\\d[\\d_.]*)\\b`, "g");

/** The code as lines of tokens. `___` is a blank to fill in, wherever it is. */
export function highlight(code: string): Token[][] {
	const lines: Token[][] = [[]];
	const push = (c: Token["c"], text: string): void => {
		text.split("\n").forEach((part, i) => {
			if (i) lines.push([]);
			for (const piece of part.split(/(___(?!_))/)) if (piece) lines.at(-1)?.push({ c: piece === "___" ? "gap" : c, t: piece });
		});
	};
	let at = 0;
	for (const m of code.matchAll(TOK)) {
		push("", code.slice(at, m.index));
		push(m[1] ? "co" : m[2] ? "st" : m[3] ? "de" : m[4] ? "kw" : "nu", m[0]);
		at = m.index + m[0].length;
	}
	push("", code.slice(at));
	return lines;
}
