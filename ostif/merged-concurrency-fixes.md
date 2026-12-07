# Merged concurrency fixes by the SLIME GitHub identity (viftode4)

Checked against GitHub on 2026-12-07 (state MERGED, merged by the named maintainer). The pull requests were written by SLIME, IfToDo IT's automated analysis system, and each one says so in its description, as each project's contribution policy asks.

| Merged (UTC) | Project | Pull request | Merged by | What it fixes |
|---|---|---|---|---|
| 2026-12-01 | obgm/libcoap | https://github.com/obgm/libcoap/pull/2272 | mrdeep1 | Use-after-free race: `coap_io_do_epoll_lkd()` kept sessions in `events[]` that another I/O thread could free while a handler dropped the global lock |
| 2026-12-01 | stan-dev/stan | https://github.com/stan-dev/stan/pull/3465 | WardBrian | `concurrent_writer::continue_writing_` made atomic (data race, fixes #3464) |
| 2026-12-02 | thestk/rtaudio | https://github.com/thestk/rtaudio/pull/497 | garyscavone | JACK backend: `stopStream()` synchronised with the process callback (part of #493) |
| 2026-12-02 | fraunhoferhhi/vvenc | https://github.com/fraunhoferhhi/vvenc/pull/1036 | adamjw24 | EDO: read only the 4 neighbour samples that are already written at CTU offset 4 (removes a racy read of the line above/left; bitstreams byte-identical in 8 configurations) |
| 2026-12-03 | goravel/fiber | https://github.com/goravel/fiber/pull/335 | hwbrzzl | Data race on `err` in `StreamResponse.Render` |
| 2026-12-06 | FreeRDP/FreeRDP | https://github.com/FreeRDP/FreeRDP/pull/14488 | akallabeth | The default WinPR thread pool was initialised without a lock: two threads making their first call built two pools (hang in 6 of 60 runs, TSan assertion abort). Fixed with a once-init and a TSan regression test |

A smaller related merge: fraunhoferhhi/vvenc#1035 (`padHorizontal` read an edge pixel before its margin was filled; the raced value was discarded, so a cleanliness fix more than a security one).

What this list is not:
- Six merges in small and mid-size libraries, all between 1 and 6 December 2026. None is in a flagship project (kernel, CPython, a language runtime, LLVM, Chromium).
- No CVE and no payment has come from any of them.
- The GitHub account is operated by SLIME. Each pull request description states how the change was checked (build, the project's tests, a TSan run, or a byte-identical output comparison).
