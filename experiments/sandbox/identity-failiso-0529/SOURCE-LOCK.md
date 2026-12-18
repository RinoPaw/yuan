# SOURCE-LOCK · 0529
Source: RinoPaw/yuan @ `5cdfc5029ebec670241b61cc90a92ebc14b30a97`, parent `e8d931eec6c1684e447eaebaaca8a2583f4df8d1`.
Paths below are relative to `experiments/sandbox/identity-ledger-0447/`. These are 0447 source/results. Do not identify them with the separate 0529 witness.

* README.md:9 “旁账缺失只令身份结论未知。”
* README.md:42 “生产系统还须定义旁账写入失败／中断为 INCOMPLETE，不阻塞物理且不补猜身份；大浴映射体积、原生字节和调用序等价性未实测。”
* README.md:7–9 and identity_ledger_0447.py:99–111: use prestate rank, material persists on activation, new local active spell; :112–116 closes that spell on reversal; :118–132 returns same carrier, UNKNOWN ancestry from bath, no internal birth; :96–98,121–125,154–161 crossing row is booked once before break, not counted as pre-cross.
* identity_ledger_0447.py:144–146 takes `("k","a","idx","c","sel")`; :154 fixes cut; :155–158 forms an old 16-field row and seals `raw=json.dumps(w,separators=(",",":")).encode()+b"\n"`, then `wire.append(raw)`; :159 `if side: side.observe(json.loads(raw))`; :160–162 writes state/breaks at cutoff/returns.
* identity_ledger_0447.py:72–91 and :107–110 check material and live-spell uniqueness, ownership, continuity and non-reuse. :165–176 is the manufactured lifecycle and ambiguity tape, not an archived trajectory. :180–194 check old bytes and hash, ordered draws, the two attachments to the same count tape. test_identity_ledger_0447.py:14–22 actually varies c.
* Source lock witness (read the pinned script and execute only its self-contained synthetic main): `mock_rows=12`, `sha_off=sha_on=e0db42e94cca50369ca5186f7fffebb80167203bcaa75c872702ec6b99d31a0a`, `calls_off=60 calls_on=60 ordered_trace_equal=True`, `issued=5 terminal=4 return_spell=UNKNOWN cut=12`.
* Source test declarations (test_identity_ledger_0447.py; 0501 independently passed these nine):
  - L14 test_forward_uses_prestate_reader_rank
  - L24 test_reverse_closes_exact_spell_and_reactivation_issues_new_spell
  - L31 test_return_swaps_both_existing_carriers_no_birth_no_new_spell
  - L39 test_reader_unknown_after_bath_no_invented_witness
  - L45 test_crossing_booked_once_before_stop
  - L54 test_byte_hash_and_call_order_including_cut_identical
  - L62 test_noop_illegal_rejected_keep_identity_and_one_row
  - L69 test_synthetic_ambiguity_same_wire_different_exit_and_reader
  - L78 test_final_live_chains_and_guard_against_orphan_duplicate_or_reuse
* README.md:51: old archive unchanged; reference only, no decoding or replay. 16,384 tickets, 16 full windows, no crossing/return, 0/8 qualifying pairs; mutual 632/582,28/24,445/392; weak 632/582,26/15,436/398; decoded archive SHA-256 `4b8addffb8f9ff905e84ec2dd77848ff0d12b2f9f8e6b9c61f0986c2bd1c3e1b`.
