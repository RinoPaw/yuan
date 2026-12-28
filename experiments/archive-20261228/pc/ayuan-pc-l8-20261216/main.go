package main

import (
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"flag"
	"fmt"
	"math"
	"math/bits"
	"os"
	"path/filepath"
	"runtime"
	"sort"
	"sync"
	"time"
)

const (
	L  = 8
	N  = 64
	NB = 112
)

type Edge struct{ i, j, d int }

var edges [NB]Edge
var neighbors [N][4]int
var edgeID [N][4]int

func init() {
	for i := 0; i < N; i++ {
		for d := 0; d < 4; d++ {
			neighbors[i][d] = -1
			edgeID[i][d] = -1
		}
	}
	e := 0
	for i := 0; i < N; i++ {
		for _, d := range []int{0, 3} {
			j := -1
			if d == 0 && i%L < L-1 {
				j = i + 1
			}
			if d == 3 && i/L < L-1 {
				j = i + L
			}
			if j < 0 {
				continue
			}
			r := (d + 2) % 4
			neighbors[i][d] = j
			neighbors[j][r] = i
			edgeID[i][d] = e
			edgeID[j][r] = e
			edges[e] = Edge{i, j, d}
			e++
		}
	}
	if e != NB {
		panic(e)
	}
}

func mat(s uint8) bool { return s >= 1 && s <= 8 }
func act(s uint8) bool { return s >= 5 && s <= 8 }
func capOf(model int, s uint8) int {
	if !mat(s) {
		return 0
	}
	if model == 1 {
		return 2
	}
	if model == 2 {
		return 3
	}
	if act(s) {
		return 3
	}
	return 2
}
func inner(i int) bool { return i%L > 0 && i%L < L-1 && i/L > 0 && i/L < L-1 }
func contact(a, b uint8, d int) bool {
	return mat(a) && mat(b) && int(a-1)%4 != d && int(b-1)%4 != (d+2)%4
}
func siteE(s uint8) int {
	if act(s) {
		return 12
	}
	if s == 10 {
		return -4
	}
	return 0
}
func pairE(a, b uint8, d int) int {
	if mat(a) && mat(b) {
		e := -3
		if contact(a, b, d) {
			e -= 13
			if act(a) && act(b) {
				e -= 12
			}
		}
		return e
	}
	if (mat(a) && b >= 9) || (mat(b) && a >= 9) {
		return -2
	}
	return 0
}

type State struct {
	s [N]uint8
	b [NB]uint8
}

type Scan struct {
	ok      bool
	whole   [4]int64 // material, F, W, A
	inside  [4]int64
	used    [N]uint8
	deg     [N]int
	E, K, B int
	tri     int
	port    int
	pair    int
	legal   int
}

func addCount(dst *[4]int64, s uint8, k int64) {
	if mat(s) {
		dst[0] += k
	}
	if s == 9 {
		dst[1] += k
	}
	if s == 10 {
		dst[2] += k
	}
	if act(s) {
		dst[3] += k
	}
}

func scan(x State, model int) Scan {
	var r Scan
	r.ok = true
	for i := 0; i < N; i++ {
		s := x.s[i]
		if s > 10 {
			r.ok = false
			return r
		}
		addCount(&r.whole, s, 1)
		if inner(i) {
			addCount(&r.inside, s, 1)
		}
		r.E += siteE(s)
	}
	for e := 0; e < NB; e++ {
		ed := edges[e]
		a, b := x.s[ed.i], x.s[ed.j]
		c := contact(a, b, ed.d)
		if c {
			r.K++
		}
		r.E += pairE(a, b, ed.d)
		if x.b[e] == 0 {
			continue
		}
		k := int(x.b[e]) - 1
		p, q := k/3, k%3
		if k < 0 || k >= 9 || !c || p >= capOf(model, a) || q >= capOf(model, b) ||
			r.used[ed.i]&(1<<uint(p)) != 0 || r.used[ed.j]&(1<<uint(q)) != 0 {
			r.ok = false
			return r
		}
		r.used[ed.i] |= 1 << uint(p)
		r.used[ed.j] |= 1 << uint(q)
		r.deg[ed.i]++
		r.deg[ed.j]++
		r.B++
	}
	degSum := 0
	for i := 0; i < N; i++ {
		degSum += r.deg[i]
		if r.deg[i] > capOf(model, x.s[i]) {
			r.ok = false
			return r
		}
		if r.deg[i] == 3 {
			r.tri++
		}
	}
	if degSum != 2*r.B {
		r.ok = false
		return r
	}
	for e := 0; e < NB; e++ {
		if x.b[e] != 0 {
			continue
		}
		ed := edges[e]
		if !mat(x.s[ed.i]) || !mat(x.s[ed.j]) {
			continue
		}
		p := capOf(model, x.s[ed.i]) - r.deg[ed.i]
		q := capOf(model, x.s[ed.j]) - r.deg[ed.j]
		r.port += p * q
		if p > 0 && q > 0 {
			r.pair++
		}
		if contact(x.s[ed.i], x.s[ed.j], ed.d) {
			r.legal += p * q
		}
	}
	return r
}

type Key struct{ slot, i, o, u int }

func propose(x State, before Scan, model int, k Key) (State, Scan, bool) {
	if k.i < 0 || k.i >= N || k.slot < 0 || k.slot > 6 {
		return x, before, false
	}
	y := x
	i, s, o := k.i, x.s[k.i], k.o
	j, t := -1, -1
	if k.slot == 0 || k.slot == 3 || k.slot == 6 {
		if o < 0 || o >= 4 {
			return x, before, false
		}
		j = neighbors[i][o]
		if j < 0 {
			return x, before, false
		}
	}
	switch k.slot {
	case 0:
		if s == 0 || x.s[j] != 0 {
			return x, before, false
		}
		y.s[j] = s
		y.s[i] = 0
	case 1:
		if !mat(s) || o < 0 || o >= 4 || int(s-1)%4 == o {
			return x, before, false
		}
		if act(s) {
			y.s[i] = uint8(5 + o)
		} else {
			y.s[i] = uint8(1 + o)
		}
	case 2:
		if !mat(s) {
			return x, before, false
		}
		if act(s) {
			y.s[i] = s - 4
		} else {
			y.s[i] = s + 4
		}
	case 3:
		if mat(s) && !act(s) && x.s[j] == 9 {
			y.s[i] = s + 4
			y.s[j] = 10
		} else if act(s) && x.s[j] == 10 {
			y.s[i] = s - 4
			y.s[j] = 9
		} else {
			return x, before, false
		}
	case 4:
		if inner(i) || o < 0 || o >= 7 {
			return x, before, false
		}
		if s == 0 && o < 6 {
			if o < 4 {
				y.s[i] = uint8(o + 1)
			} else if o == 4 {
				y.s[i] = 9
			} else {
				y.s[i] = 10
			}
		} else if o == 6 && ((mat(s) && !act(s)) || s >= 9) {
			y.s[i] = 0
		} else {
			return x, before, false
		}
	case 5:
		if o < 0 || o >= 16 {
			return x, before, false
		}
		df, dv := o/4, o%4
		if df == dv {
			return x, before, false
		}
		j = neighbors[i][df]
		t = neighbors[i][dv]
		if j < 0 || t < 0 {
			return x, before, false
		}
		if mat(s) && !act(s) && x.s[j] == 9 && x.s[t] == 0 {
			y.s[i] = 10
			y.s[j] = 0
			y.s[t] = s + 4
		} else if s == 10 && x.s[j] == 0 && act(x.s[t]) {
			y.s[i] = x.s[t] - 4
			y.s[j] = 9
			y.s[t] = 0
		} else {
			return x, before, false
		}
	case 6:
		if !contact(s, x.s[j], o) || k.u < 0 || k.u >= 9 {
			return x, before, false
		}
		p, q := k.u/3, k.u%3
		if p >= capOf(model, s) || q >= capOf(model, x.s[j]) {
			return x, before, false
		}
		e := edgeID[i][o]
		code := 0
		if edges[e].i == i {
			code = 1 + 3*p + q
		} else {
			code = 1 + 3*q + p
		}
		if x.b[e] != 0 {
			if int(x.b[e]) != code {
				return x, before, false
			}
			y.b[e] = 0
		} else {
			if before.used[i]&(1<<uint(p)) != 0 || before.used[j]&(1<<uint(q)) != 0 {
				return x, before, false
			}
			y.b[e] = uint8(code)
		}
	}
	after := scan(y, model)
	if !after.ok {
		return x, before, false
	}
	return y, after, true
}

// xoshiro256** with splitmix64 seeding; deterministic across Go versions.
type RNG struct{ s [4]uint64 }

func splitmix(x *uint64) uint64 {
	*x += 0x9e3779b97f4a7c15
	z := *x
	z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9
	z = (z ^ (z >> 27)) * 0x94d049bb133111eb
	return z ^ (z >> 31)
}
func newRNG(seed uint64) *RNG {
	r := &RNG{}
	x := seed
	for i := range r.s {
		r.s[i] = splitmix(&x)
	}
	return r
}
func rotl(x uint64, k int) uint64 { return bits.RotateLeft64(x, k) }
func (r *RNG) next() uint64 {
	result := rotl(r.s[1]*5, 7) * 9
	t := r.s[1] << 17
	r.s[2] ^= r.s[0]
	r.s[3] ^= r.s[1]
	r.s[1] ^= r.s[2]
	r.s[0] ^= r.s[3]
	r.s[2] ^= t
	r.s[3] = rotl(r.s[3], 45)
	return result
}
func (r *RNG) intn(n int) int {
	// Lemire bounded sampling with rejection.
	nn := uint64(n)
	hi, lo := bits.Mul64(r.next(), nn)
	if lo < nn {
		th := -nn % nn
		for lo < th {
			hi, lo = bits.Mul64(r.next(), nn)
		}
	}
	return int(hi)
}
func (r *RNG) float64() float64 {
	return float64(r.next()>>11) * (1.0 / (1 << 53))
}
func sampleKey(r *RNG) Key {
	k := Key{i: r.intn(N), slot: r.intn(8)}
	switch k.slot {
	case 0, 1, 3:
		k.o = r.intn(4)
	case 4:
		k.o = r.intn(7)
	case 5:
		o := r.intn(12)
		df, dv := o/3, o%3
		if dv >= df {
			dv++
		}
		k.o = 4*df + dv
	case 6:
		k.o = r.intn(4)
		k.u = r.intn(9)
	}
	return k
}

type Config struct {
	Arm     int    `json:"arm"`
	Model   string `json:"model"`
	ModelID int    `json:"model_id"`
	Bath    string `json:"bath"`
	Drive   bool   `json:"drive"`
	Replica int    `json:"replica"`
	Seed    uint64 `json:"seed"`
	Steps   int64  `json:"steps"`
}

type Checkpoint struct {
	Tick     int64    `json:"tick"`
	Counts   [4]int64 `json:"counts_M_F_W_A"`
	B        int      `json:"B"`
	Tri      int      `json:"trivalent"`
	E        int      `json:"E"`
	K        int      `json:"K"`
	Accepted int64    `json:"accepted"`
	Births   int64    `json:"births"`
	Deaths   int64    `json:"deaths"`
	PortInt  int64    `json:"port_integral"`
	LegalInt int64    `json:"legal_integral"`
}

type Result struct {
	Config       Config       `json:"config"`
	OK           bool         `json:"ok"`
	Error        string       `json:"error,omitempty"`
	ElapsedSec   float64      `json:"elapsed_sec"`
	Accepted     int64        `json:"accepted"`
	Valid        int64        `json:"valid_proposals"`
	Births       int64        `json:"births"`
	Deaths       int64        `json:"deaths"`
	SlotAccepted [8]int64     `json:"slot_accepted"`
	C            int64        `json:"C_chemical"`
	S            int64        `json:"S_spontaneous"`
	W            int64        `json:"W_boundary_work_x20"`
	Q            int64        `json:"Q_heat_x20"`
	KSum         int64        `json:"K_sum"`
	TriPeak      int          `json:"trivalent_peak"`
	FinalCounts  [4]int64     `json:"final_counts_M_F_W_A"`
	FinalInside  [4]int64     `json:"final_inside_M_F_W_A"`
	FinalB       int          `json:"final_B"`
	FinalTri     int          `json:"final_trivalent"`
	FinalE       int          `json:"final_E"`
	FinalK       int          `json:"final_K"`
	MeanCounts   [4]float64   `json:"mean_counts_M_F_W_A"`
	MeanB        float64      `json:"mean_B"`
	MeanTri      float64      `json:"mean_trivalent"`
	MeanE        float64      `json:"mean_E"`
	MeanK        float64      `json:"mean_K"`
	PortInt      int64        `json:"port_integral"`
	PairInt      int64        `json:"pair_integral"`
	LegalInt     int64        `json:"legal_integral"`
	DPort        [8]int64     `json:"dport_by_slot"`
	DLegal       [8]int64     `json:"dlegal_by_slot"`
	PhiMatch     float64      `json:"phi_match_births_per_port"`
	PhiLegal     float64      `json:"phi_legal_births_per_legal"`
	FinalHash    string       `json:"final_state_sha256"`
	Checkpoints  []Checkpoint `json:"checkpoints"`
}

func runChain(cfg Config) Result {
	start := time.Now()
	res := Result{Config: cfg, OK: true}
	fail := func(msg string) Result {
		res.OK = false
		res.Error = msg
		res.ElapsedSec = time.Since(start).Seconds()
		return res
	}
	model := cfg.ModelID
	var x State
	cur := scan(x, model)
	if !cur.ok {
		return fail("initial scan invalid")
	}
	init := cur
	rng := newRNG(cfg.Seed)
	var last int64 = 0
	var portInt, pairInt, legalInt int64
	var dport, dlegal [8]int64
	var weightedCounts [4]int64
	var weightedB, weightedTri, weightedE, weightedK int64
	var X [4]int64
	var C, S, W, Q, Ksum int64
	checkEvery := cfg.Steps / 10
	if checkEvery <= 0 {
		checkEvery = cfg.Steps
	}
	accumulate := func(until int64) {
		dur := until - last
		if dur <= 0 {
			return
		}
		portInt += int64(cur.port) * dur
		pairInt += int64(cur.pair) * dur
		legalInt += int64(cur.legal) * dur
		for a := 0; a < 4; a++ {
			weightedCounts[a] += cur.whole[a] * dur
		}
		weightedB += int64(cur.B) * dur
		weightedTri += int64(cur.tri) * dur
		weightedE += int64(cur.E) * dur
		weightedK += int64(cur.K) * dur
		last = until
	}
	for tick := int64(1); tick <= cfg.Steps; tick++ {
		k := sampleKey(rng)
		if k.slot < 7 {
			y, after, valid := propose(x, cur, model, k)
			if valid {
				res.Valid++
				de := after.E - cur.E
				dk := after.K - cur.K
				var dx [4]int64
				work := int64(0)
				if k.slot == 4 {
					for a := 0; a < 4; a++ {
						dx[a] = after.whole[a] - cur.whole[a]
					}
					if cfg.Drive {
						work = -20*dx[0] + 24*dx[1] - 12*dx[2]
					} else {
						work = -20*dx[0] + 6*dx[1] + 6*dx[2]
					}
				}
				z := float64(int64(de)-work)/20.0 + float64(dk)*math.Log(2)
				acceptProb := math.Exp(-math.Max(0, z))
				if rng.float64() < acceptProb {
					accumulate(tick - 1)
					// The state during proposal tick is cur; observer duration
					// accounting follows replay convention: accepted event at
					// tick t contributes after-state from t onward. The one-tick
					// offset is identical across arms and recorded in RUN.md.
					db := after.B - cur.B
					if (k.slot == 6) != (db == 1 || db == -1) {
						return fail(fmt.Sprintf("birth/death slot mismatch tick=%d slot=%d db=%d", tick, k.slot, db))
					}
					if db == 1 {
						res.Births++
					} else if db == -1 {
						res.Deaths++
					}
					if k.slot == 2 || k.slot == 3 || k.slot == 5 {
						dport[k.slot] += int64(after.port - cur.port)
						dlegal[k.slot] += int64(after.legal - cur.legal)
					}
					var dc, ds int64
					if k.slot == 3 || k.slot == 5 {
						if mat(x.s[k.i]) && !act(x.s[k.i]) {
							dc = 1
						} else {
							dc = -1
						}
					}
					if k.slot == 2 {
						if act(x.s[k.i]) {
							ds = -1
						} else {
							ds = 1
						}
					}
					if k.slot == 4 {
						for a := 0; a < 4; a++ {
							X[a] += dx[a]
						}
					}
					C += dc
					S += ds
					W += work
					Q += int64(de) - work
					Ksum += int64(dk)
					res.Accepted++
					res.SlotAccepted[k.slot]++
					if after.tri > res.TriPeak {
						res.TriPeak = after.tri
					}
					x = y
					cur = after
					last = tick - 1
				}
			}
		}
		if tick%checkEvery == 0 || tick == cfg.Steps {
			dur := tick - last
			res.Checkpoints = append(res.Checkpoints, Checkpoint{
				Tick: tick, Counts: cur.whole, B: cur.B, Tri: cur.tri, E: cur.E, K: cur.K,
				Accepted: res.Accepted, Births: res.Births, Deaths: res.Deaths,
				PortInt: portInt + int64(cur.port)*dur, LegalInt: legalInt + int64(cur.legal)*dur,
			})
		}
	}
	accumulate(cfg.Steps)
	// Ledger verification.
	for a := 0; a < 4; a++ {
		want := init.whole[a] + [4]int64{X[0], X[1] - C, X[2] + C, C + S}[a]
		if cur.whole[a] != want {
			return fail(fmt.Sprintf("count ledger mismatch a=%d got=%d want=%d", a, cur.whole[a], want))
		}
	}
	if int64(cur.E-init.E) != W+Q {
		return fail("energy ledger mismatch")
	}
	if int64(cur.K-init.K) != Ksum {
		return fail("K ledger mismatch")
	}
	if int64(cur.B-init.B) != res.Births-res.Deaths {
		return fail("bond ledger mismatch")
	}
	if model == 1 && res.TriPeak != 0 {
		return fail("A2 produced trivalent node")
	}
	h := sha256.New()
	h.Write(x.s[:])
	h.Write(x.b[:])
	res.FinalHash = hex.EncodeToString(h.Sum(nil))
	res.C, res.S, res.W, res.Q, res.KSum = C, S, W, Q, Ksum
	res.FinalCounts = cur.whole
	res.FinalInside = cur.inside
	res.FinalB, res.FinalTri, res.FinalE, res.FinalK = cur.B, cur.tri, cur.E, cur.K
	stepsF := float64(cfg.Steps)
	for a := 0; a < 4; a++ {
		res.MeanCounts[a] = float64(weightedCounts[a]) / stepsF
	}
	res.MeanB = float64(weightedB) / stepsF
	res.MeanTri = float64(weightedTri) / stepsF
	res.MeanE = float64(weightedE) / stepsF
	res.MeanK = float64(weightedK) / stepsF
	res.PortInt, res.PairInt, res.LegalInt = portInt, pairInt, legalInt
	res.DPort, res.DLegal = dport, dlegal
	if portInt > 0 {
		res.PhiMatch = float64(res.Births) / float64(portInt)
	}
	if legalInt > 0 {
		res.PhiLegal = float64(res.Births) / float64(legalInt)
	}
	res.ElapsedSec = time.Since(start).Seconds()
	return res
}

type Summary struct {
	StartedUTC    string                 `json:"started_utc"`
	FinishedUTC   string                 `json:"finished_utc"`
	Hostname      string                 `json:"hostname"`
	GoVersion     string                 `json:"go_version"`
	Workers       int                    `json:"workers"`
	Replicas      int                    `json:"replicas_per_arm"`
	StepsPerChain int64                  `json:"steps_per_chain"`
	SeedBase      uint64                 `json:"seed_base"`
	TotalChains   int                    `json:"total_chains"`
	OKChains      int                    `json:"ok_chains"`
	TotalSteps    int64                  `json:"total_proposals"`
	ElapsedSec    float64                `json:"elapsed_sec"`
	Arms          map[string]interface{} `json:"arms"`
}

func meanSD(vals []float64) map[string]float64 {
	if len(vals) == 0 {
		return map[string]float64{"n": 0}
	}
	sum := 0.0
	mn, mx := vals[0], vals[0]
	for _, v := range vals {
		sum += v
		if v < mn {
			mn = v
		}
		if v > mx {
			mx = v
		}
	}
	mean := sum / float64(len(vals))
	var ss float64
	for _, v := range vals {
		ss += (v - mean) * (v - mean)
	}
	sd := 0.0
	if len(vals) > 1 {
		sd = math.Sqrt(ss / float64(len(vals)-1))
	}
	return map[string]float64{"n": float64(len(vals)), "mean": mean, "sd": sd, "min": mn, "max": mx}
}

func main() {
	workers := flag.Int("workers", 22, "worker goroutines")
	replicas := flag.Int("replicas", 24, "replicas per arm")
	steps := flag.Int64("steps", 5000000, "proposals per chain")
	seedBase := flag.Uint64("seed-base", 881000001, "seed base")
	outDir := flag.String("out", ".", "output directory")
	flag.Parse()
	if *workers < 1 || *replicas < 1 || *steps < 1 {
		panic("invalid flags")
	}
	if err := os.MkdirAll(*outDir, 0755); err != nil {
		panic(err)
	}
	modelNames := []string{"A", "A2", "A3"}
	type armDef struct {
		model int
		drive bool
	}
	arms := []armDef{{0, false}, {0, true}, {1, false}, {1, true}, {2, false}, {2, true}}
	var configs []Config
	for arm, ad := range arms {
		bath := "EQ"
		if ad.drive {
			bath = "DRIVE"
		}
		for rep := 0; rep < *replicas; rep++ {
			configs = append(configs, Config{
				Arm: arm, Model: modelNames[ad.model], ModelID: ad.model, Bath: bath, Drive: ad.drive,
				Replica: rep, Seed: *seedBase + uint64(arm*1000+rep), Steps: *steps,
			})
		}
	}
	// Interleave arms so early progress covers all arms and thermal load is even.
	sort.Slice(configs, func(a, b int) bool {
		if configs[a].Replica != configs[b].Replica {
			return configs[a].Replica < configs[b].Replica
		}
		return configs[a].Arm < configs[b].Arm
	})
	started := time.Now().UTC()
	hostname, _ := os.Hostname()
	fmt.Printf("START %s host=%s go=%s workers=%d chains=%d steps_per_chain=%d total_proposals=%d seed_base=%d\n",
		started.Format(time.RFC3339), hostname, runtime.Version(), *workers, len(configs), *steps, int64(len(configs))**steps, *seedBase)
	jobs := make(chan Config)
	results := make(chan Result)
	var wg sync.WaitGroup
	for w := 0; w < *workers; w++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			for cfg := range jobs {
				results <- runChain(cfg)
			}
		}()
	}
	go func() {
		for _, cfg := range configs {
			jobs <- cfg
		}
		close(jobs)
		wg.Wait()
		close(results)
	}()
	jsonlPath := filepath.Join(*outDir, "results.jsonl")
	f, err := os.Create(jsonlPath)
	if err != nil {
		panic(err)
	}
	enc := json.NewEncoder(f)
	var all []Result
	done := 0
	for r := range results {
		done++
		all = append(all, r)
		if err := enc.Encode(r); err != nil {
			panic(err)
		}
		if err := f.Sync(); err != nil {
			panic(err)
		}
		fmt.Printf("DONE %d/%d arm=%s/%s rep=%d ok=%v accepted=%d births=%d deaths=%d finalB=%d tri_peak=%d elapsed_chain=%.2fs total_elapsed=%.2fs\n",
			done, len(configs), r.Config.Model, r.Config.Bath, r.Config.Replica, r.OK, r.Accepted, r.Births, r.Deaths, r.FinalB, r.TriPeak, r.ElapsedSec, time.Since(started).Seconds())
		if !r.OK {
			fmt.Printf("ERROR arm=%s/%s rep=%d seed=%d error=%s\n", r.Config.Model, r.Config.Bath, r.Config.Replica, r.Config.Seed, r.Error)
		}
	}
	f.Close()
	sort.Slice(all, func(a, b int) bool {
		if all[a].Config.Arm != all[b].Config.Arm {
			return all[a].Config.Arm < all[b].Config.Arm
		}
		return all[a].Config.Replica < all[b].Config.Replica
	})
	armSummary := map[string]interface{}{}
	okChains := 0
	for arm, ad := range arms {
		bath := "EQ"
		if ad.drive {
			bath = "DRIVE"
		}
		key := modelNames[ad.model] + "/" + bath
		var accepted, births, deaths, finalB, triPeak, meanB, meanTri, phiMatch, phiLegal []float64
		var meanCounts [4][]float64
		nOK := 0
		for _, r := range all {
			if r.Config.Arm != arm || !r.OK {
				continue
			}
			nOK++
			accepted = append(accepted, float64(r.Accepted))
			births = append(births, float64(r.Births))
			deaths = append(deaths, float64(r.Deaths))
			finalB = append(finalB, float64(r.FinalB))
			triPeak = append(triPeak, float64(r.TriPeak))
			meanB = append(meanB, r.MeanB)
			meanTri = append(meanTri, r.MeanTri)
			phiMatch = append(phiMatch, r.PhiMatch)
			phiLegal = append(phiLegal, r.PhiLegal)
			for a := 0; a < 4; a++ {
				meanCounts[a] = append(meanCounts[a], r.MeanCounts[a])
			}
		}
		okChains += nOK
		armSummary[key] = map[string]interface{}{
			"ok_chains": nOK, "accepted": meanSD(accepted), "births": meanSD(births), "deaths": meanSD(deaths),
			"final_B": meanSD(finalB), "trivalent_peak": meanSD(triPeak), "mean_B": meanSD(meanB),
			"mean_trivalent": meanSD(meanTri), "phi_match": meanSD(phiMatch), "phi_legal": meanSD(phiLegal),
			"mean_counts_M": meanSD(meanCounts[0]), "mean_counts_F": meanSD(meanCounts[1]),
			"mean_counts_W": meanSD(meanCounts[2]), "mean_counts_A": meanSD(meanCounts[3]),
		}
	}
	summary := Summary{
		StartedUTC: started.Format(time.RFC3339), FinishedUTC: time.Now().UTC().Format(time.RFC3339),
		Hostname: hostname, GoVersion: runtime.Version(), Workers: *workers, Replicas: *replicas,
		StepsPerChain: *steps, SeedBase: *seedBase, TotalChains: len(configs), OKChains: okChains,
		TotalSteps: int64(len(configs)) * *steps, ElapsedSec: time.Since(started).Seconds(), Arms: armSummary,
	}
	summaryBytes, err := json.MarshalIndent(summary, "", "  ")
	if err != nil {
		panic(err)
	}
	if err := os.WriteFile(filepath.Join(*outDir, "summary.json"), append(summaryBytes, '\n'), 0644); err != nil {
		panic(err)
	}
	fmt.Printf("FINISH ok=%d/%d elapsed=%.2fs results=%s summary=%s\n", okChains, len(configs), summary.ElapsedSec, jsonlPath, filepath.Join(*outDir, "summary.json"))
	if okChains != len(configs) {
		os.Exit(2)
	}
}
