// Only for the ordered, single-history synthetic tuples in SYNTHETIC-HANDOFF-CHECK.md.
// Completeness of the source history cannot be established from these tuples.
const validId = id => typeof id === "string" && id.length > 0 && id === id.trim();

export function assess(records) {
  if (!Array.isArray(records)) return "UNKNOWN";
  const seen = new Set(), live = new Map(), founders = new Set();
  let inPrefix = true, foundersGone = false, witnessed = false;

  function add(id, kind, source, onPath = false) {
    if (!validId(id) || seen.has(id)) return false;
    seen.add(id);
    live.set(id, {kind, source, onPath});
    return true;
  }

  for (const row of records) {
    if (!Array.isArray(row)) return "UNKNOWN";
    const [op, actorId, input, product, kind] = row;
    if (!validId(actorId)) return "UNKNOWN";
    if (op !== "seed") inPrefix = false;
    if (op === "seed" || op === "feed") {
      if (op === "seed" && !inPrefix) return "UNKNOWN";
      if (row.length !== 3 || !["E", "C", "G"].includes(input)) return "UNKNOWN";
      if (!add(actorId, input, op)) return "UNKNOWN";
      if (op === "seed" && input === "E") founders.add(actorId);
    } else if (op === "remove") {
      if (row.length !== 2 || !live.delete(actorId)) return "UNKNOWN";
      if (founders.delete(actorId) && founders.size === 0) foundersGone = true;
    } else if (op === "reject") {
      // A rejected proposal makes no claim about a successful read or write.
      if (row.length !== 3 || !validId(input)) return "UNKNOWN";
    } else if (op === "express" || op === "copy") {
      const actor = live.get(actorId), genome = live.get(input);
      if (row.length !== 5 || genome?.kind !== "G") return "UNKNOWN";
      if (op === "express") {
        if (actor?.kind !== "E" || !["C", "E"].includes(kind)) return "UNKNOWN";
        const internal = foundersGone && actor.source === "express";
        // Mark only a new C produced after the last founder E left.
        if (!add(product, kind, op, internal && kind === "C")) return "UNKNOWN";
        if (internal && genome.onPath) witnessed = true;
      } else {
        // Only that C can pass the mark to the particular G' it copied.
        if (actor?.kind !== "C" || kind !== "G") return "UNKNOWN";
        if (!add(product, kind, op, actor.onPath)) return "UNKNOWN";
      }
    } else {
      return "UNKNOWN";
    }
  }
  // Validate the entire record, including anything after the first witness.
  if (!foundersGone && founders.size === 0) return "UNKNOWN";
  return witnessed ? "WITNESS" : "NOT_OBSERVED";
}
