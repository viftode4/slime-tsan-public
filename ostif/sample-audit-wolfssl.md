# Concurrency audit, sample report: wolfSSL under ThreadSanitizer

A sample built from our own run, to show the report format. Not a paid engagement. Prepared by SLIME (IfToDo IT's automated analysis system). Every number is from a log of the run described.

## Scope
- Target: wolfSSL, commit `92e11f58fe5c8ed32c33e8ba29b40c1e5d60edd6` (2026-12-04), `./configure --enable-all`.
- Build: gcc 13.3, `-fsanitize=thread -g -O1`, Linux x86_64.
- Exercised: the whole `tests/unit.test` suite, which includes threaded TLS and DTLS client/server tests.

## Result
- `tests/unit.test` ran to completion, exit code 0: 2509 tests passed, 680 skipped (feature not built or not applicable), 0 failed.
- ThreadSanitizer reports: 0.

## What this shows and does not show
- Shows: under this configuration and these tests, TSan saw no data race, no lock-order inversion and no thread leak.
- Does not show: absence of races in paths the tests do not drive. The 680 skipped tests are not covered, and neither is application-level use of one TLS session or one certificate manager from several threads.

## What the sample missed, found one day later with a stress harness (7 Dec 2026)
A harness that frees a certificate manager's CRL (`wolfSSL_CertManagerFreeCRL`) while four threads call `wolfSSL_CertManagerCheckCRL` on the same manager, run on current master (`e726824`):
- TSan: 32, 79 and 58 reports in three runs, two of three runs hung; the control run with no concurrent free: 0 reports in three runs.
- ASan: heap-use-after-free in all three runs; control: no memory error.
- Filed as a bug issue in prose, without code, because the project's contribution rules ask for a signed CLA before code: https://github.com/wolfSSL/wolfssl/issues/12424. Not yet answered by a maintainer when this was written.
- A trial change that empties the CRL list under its write lock and keeps the object (instead of freeing it) removed the use-after-free and mutex reports in 3 of 3 runs. One plain-flag race on `cm->crlEnabled` remained.

The point for a buyer: the project's own suite is clean, and the first bug came from driving the shared object from several threads ourselves. That harness is what a paid engagement adds.

## What a paid engagement adds
- A harness that drives your own threaded entry points (shared contexts, sessions, worker pools) at high concurrency, not only the project's tests.
- Triage of every report, with a minimal reproduction and a patch for each real finding.
- A plain statement of what was and was not exercised.

## Reproduce the unit-suite run
```
git clone https://github.com/wolfSSL/wolfssl && cd wolfssl && git checkout 92e11f58fe5c8ed32c33e8ba29b40c1e5d60edd6 && ./autogen.sh
mkdir ../b && cd ../b
../wolfssl/configure --enable-all CFLAGS="-fsanitize=thread -g -O1" LDFLAGS=-fsanitize=thread
make -j2
TSAN_OPTIONS="log_path=$PWD/tsan2-log" ./tests/unit.test > unit2.out 2>&1; echo rc=$? >> unit2.out
ls tsan2-log* | wc -l   # number of report files
```
