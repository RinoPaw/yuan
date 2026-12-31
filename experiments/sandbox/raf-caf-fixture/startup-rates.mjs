/* S2 deterministic two-bit rate fixture. Run: node startup-rates.mjs
 * Not the spatial engine. No RNG, dev/formal seeds, or timed trajectory.
 * Frozen: states encode occupancy X,Y; b_X/b_Y are paired basal channel
 * flags; c_XY is paired catalysis amplitude. Toy base forward=1,
 * reverse=4 in equal inverse-time units; EQ weights are (1/4) per occupied bit.
 * Pass: paired support, exact EQ flow and stock accounting; expected
 * accessibility sets for catalytic-only, X-basal, and X-basal coupled off.
 */
function verify() {
  const flags = [0, 1];
  const states = [0, 1, 2, 3];
  const modes = [
    ["catalysis only", [0, 0], 2, "0"],
    ["X basal + mutual", [1, 0], 2, "0 1 2 3"],
    ["X basal only", [1, 0], 0, "0 1"],
  ];
  function ensure(x, message) { if (!x) throw Error(message); }
  const out = [];
  for (const [name, basal, coupling, expected] of modes) {
    function rate(state, k) {
      const occ = (state >> k) & 1;
      const spectator = (state >> (1-k)) & 1;
      return (basal[k] + coupling*spectator) * (occ ? 4 : 1);
    }
    function eqWeight25(state) {
      return 4 ** (2 - (state & 1) - ((state >> 1) & 1));
    }
    function inventory(state) {
      const x=state&1, y=(state>>1)&1;
      return [1-x,x,1-y,y];
    }
    for (const state of states) for (const k of flags) {
      const target = state ^ (1 << k);
      const forward = rate(state, k), reverse = rate(target, k);
      ensure((forward === 0) === (reverse === 0), "unpaired support");
      ensure(eqWeight25(state)*forward === eqWeight25(target)*reverse,
             "unequal equilibrium pair flow");
      const before = inventory(state), after = inventory(target);
      ensure(before[0]+before[1]===after[0]+after[1]
             && before[2]+before[3]===after[2]+after[3], "inventory not conserved");
    }
    const seen = new Set([0]);
    const queue = [0];
    while (queue.length) {
      const state = queue.shift();
      for (const k of flags) {
        const target = state ^ (1 << k);
        if (rate(state, k) > 0 && !seen.has(target)) {
          seen.add(target); queue.push(target);
        }
      }
    }
    const found = Array.from(seen).sort().join(" ");
    ensure(found === expected, name + ": unexpected reachability " + found);
    out.push(name + ": " + found);
  }
  out.push("PASS: paired support, exact EQ flows, inventory and startup reachability");
  return out;
}
if (typeof console !== "undefined") for (const line of verify()) console.log(line);
