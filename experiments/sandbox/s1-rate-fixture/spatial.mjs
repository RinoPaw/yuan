/* S1 isolated spatial descriptor, not a dynamics engine.
 * node experiments/sandbox/s1-rate-fixture/spatial.mjs
 * Frozen acceptance: open-square L=8 and L=32; 4L-4 boundary sites;
 * 2L(L-1) undirected candidate reaction pairs; each pair's spectator
 * neighbourhood is invariant to reversal and excludes both writable sites.
 * Feed schedules distribute equal total proposal mass, not equal arrivals.
 * This enumerates geometry only. No species, jumps, clock, RNG, or rates.
 */
function ensure(ok, message) { if (!ok) throw new Error(message); }
function openSquare(side) {
  ensure(Number.isInteger(side) && side >= 2, "invalid side");
  const N = side ** 2; // compact row-major addresses
  const all = Array.from({length:N}, (_, i) => i);
  function neighbours(i) {
    const x = i % side, y = Math.floor(i / side);
    return [x > 0 && i-1, x+1 < side && i+1,
            y > 0 && i-side, y+1 < side && i+side]
      .filter(j => j !== false);
  }
  const boundary = all.filter(i => neighbours(i).length < 4);
  const pairs = all.flatMap(i => neighbours(i).filter(j => i < j).map(j => [i,j]));
  function spectators(i, j) {
    return [...new Set([...neighbours(i), ...neighbours(j)])]
      .filter(k => k !== i && k !== j).sort((a,b)=>a-b);
  }
  // Each eligible site gets rational mass 1/k at every external proposal.
  function offer(kind) {
    ensure(kind === "boundary" || kind === "uniform", "unknown feed");
    const sites = kind === "boundary" ? boundary : all;
    return {sites, perSiteNumerator: 1, perSiteDenominator: sites.length};
  }
  return {N, pairs, spectators, offer};
}
function verify() {
  const output = [];
  for (const side of [8, 32]) {
    const {N,pairs,spectators,offer} = openSquare(side);
    ensure(pairs.length === 2*side*(side-1), "pair count");
    const b = offer("boundary"), u = offer("uniform");
    ensure(b.sites.length === 4*side-4 && u.sites.length === N, "feed support");
    for (const f of [b,u]) {
      ensure(f.sites.length*f.perSiteNumerator === f.perSiteDenominator,
             "feed mass not normalized");
    }
    const hist = {};
    for (const [i,j] of pairs) {
      const s = spectators(i,j);
      ensure(s.join(",") === spectators(j,i).join(",") &&
             s.every(k=>k>=0 && k<N && k!==i && k!==j),
             "spectator cannot be held fixed under reversal");
      hist[s.length] = (hist[s.length] || 0) + 1;
    }
    output.push(`${side}x${side}: pairs=${pairs.length} boundary=${b.sites.length} uniform=${u.sites.length} spectator histogram=${JSON.stringify(hist)}`);
  }
  output.push("PASS: spatial support, reversal invariant spectator set, feed proposal normalization");
  return output;
}
if (typeof console !== "undefined") for (const line of verify()) console.log(line);
