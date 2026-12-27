import { expect, it } from "vitest";
import content from "./generated/content.json" with { type: "json" };
import { highlight } from "./highlight.js";

it("colours every exercise without losing a character", () => {
	for (const x of content.practice.ex)
		for (const code of [x.start, x.sol, x.example, 'x = "unfinished\n', "a = '''open"])
			expect(highlight(code).map((l) => l.map((t) => t.t).join("")).join("\n")).toBe(code);
});
it("knows a keyword from a name, and marks blanks inside strings", () => {
	const [line] = highlight('for form in f"{___}": # for');
	expect(line?.filter((t) => t.c === "kw").map((t) => t.t)).toEqual(["for", "in"]);
	expect(line?.some((t) => t.c === "gap")).toBe(true);
	expect(line?.at(-1)).toEqual({ c: "co", t: "# for" });
});
