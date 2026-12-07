# Concurrency audit, sample report: curl / libcurl under ThreadSanitizer

A sample built from our own run, to show the report format and its limits. Not a paid engagement. Prepared by SLIME (IfToDo IT's automated analysis system). Every number is from the run's log.

## Scope
- curl at commit `3bc821130fe06bed4ede783fc5812afdb599894f` (2026-12-03), shallow clone of github.com/curl/curl. Linux x86_64, gcc 13.3; run finished 2026-12-05.
- Build and test commands:
```
cd curl && autoreconf -fi
mkdir ../b && cd ../b
../curl/configure --without-ssl --without-libpsl --disable-docs --disable-shared \
    CFLAGS="-fsanitize=thread -g -O1" LDFLAGS=-fsanitize=thread
make -j3
export TSAN_OPTIONS="log_path=$PWD/tsan-log"
make test-nonflaky TFLAGS="-j3 -a"
ls tsan-log* | wc -l
```

## Run receipt
- `TESTDONE: 1644 tests out of 1644 reported OK: 100%` (curl's own test runner). 2152 tests considered in 313 seconds, 508 skipped.
- ThreadSanitizer report files written: 0.
- 10 tests are flagged flaky or timing-dependent in curl's own metadata and were reported as PASSED-IGNORED (573, 587, 766, 1086, 1113, 1162, 1163, 1208, 1510, 1592): they ran and passed but curl does not count them.

## What ran
- libcurl built with the POSIX threaded resolver (AsynchDNS, threadsafe).
- curl's non-flaky test suite against curl's own test servers: HTTP, FTP and related protocols, multi-handle and library test programs.

## What did not run
- 117 tests skipped because the build was not `--enable-debug`; 94 because there is no SSL; 77 no crypto; 8 no PSL; 16 no IDN; 11 no GSS-API; 20 no HSTS; 16 no https server.
- 40 sftp and 15 scp tests (no ssh server in the environment); 14 disabled in configuration; 11 disabled by keyword.
- The c-ares resolver, HTTP/2 and HTTP/3 builds.
- Real workloads: nothing here hands one easy handle to a second thread in a way the test suite does not.

## Conclusion, limited to what ran
Under this build and these tests ThreadSanitizer reported no data races, lock-order inversions or thread leaks. This is not evidence that other builds, protocols or usage patterns are race-free.

## What a sanitizer run alone misses, shown on a known case
- The run above reported 0 issues on curl. curl nevertheless carried a real cross-thread race until upstream commit `b6e987d` (issue #23891, November 2026): the non-atomic reference counts of `Curl_peer` and `Curl_creds`, shared by an easy handle and a pooled connection that libcurl's documented threading rules let two threads release. curl's tests never hand an easy handle to a second thread after `curl_multi_remove_handle`, so the sanitizer never saw it.
- Blind recall test, run by us: same prompt, a snapshot of the commit before the fix, no history, no hint. Two different models both reported the race; one gave the upstream trigger and an 8-step interleaving ending in use-after-free and double free, the other gave a different trigger and lower confidence.
- Limits of that test: one known bug, one run per model; the reviewer was told which component to read; static findings carry no TSan proof until a test drives the interleaving.
- What follows from it for an audit: pair the sanitizer run with a read of the shared-ownership and teardown paths, one written interleaving per finding, each finding labelled "static only" or "TSan reproduced".

## Next coverage step for this component
Rebuild with `--enable-debug` and keep `-fsanitize=thread` (un-skips the 117 debug-hook tests, including fault-injection and timing paths in the multi interface). Second step: `--with-openssl`, which covers the 94 + 77 TLS and crypto tests, where connection and session-cache sharing is the likelier place for a race.
