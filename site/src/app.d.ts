import type { Person } from "#lib/server/people.js";

declare global {
	namespace App {
		interface Locals {
			/** Whose session this is, or null. Set by hooks.server.ts; every route but the public few has one. */
			person: Person | null;
		}
	}
}

export {};
