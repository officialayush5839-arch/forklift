# ForkliftGuard — PH-07 Performance and Benchmark Plan (`AGENT-08`)

**Document ID:** `FG-PH07-PERF-001`  
**Phase:** `PH-07`  
**Date:** `2026-12-27`

---

## 1. Benchmark Methodology (Post-Approval Execution)
- **Warm-up Policy:** `5` warm-up inferences discarded before timed iterations; first-inference cold latency recorded separately.
- **Timed Iterations:** `100` warm inferences across `1`, `10`, `50`, and `100` enrolled operators (`TEST-ACC-022` gallery scaling).
- **Stages Measured:** Model initialization (`load()`), first inference, warm embedding extraction (`extract_embedding()`), template retrieval (`TemplateRepo.get_all_enrolled_templates()`), cosine matching (`IdentityMatcher`), full `recognize_step()`, memory RSS delta, and `close()` cleanup time.
- **Statistics Reported:** Mean, median, P95, maximum latency (ms), CPU/RAM/Python/OS/OpenCV versions, model version & SHA-256.
- **Acceptance Target Status:** Frozen governing docs list end-to-end target `NFR-002` as `TBD`; no numeric target is invented in `PH-07`. Laptop benchmarks do **not** substitute for Raspberry Pi 5 (`PH-14`).
