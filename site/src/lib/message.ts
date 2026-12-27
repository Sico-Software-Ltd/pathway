/** A failure as a sentence to show. */
export const message = (e: unknown): string => (e instanceof Error ? e.message : String(e));
