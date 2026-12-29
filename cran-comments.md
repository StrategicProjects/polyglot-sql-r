## Submission

polyglotSQL 0.1.5 answers the request of the CRAN team (e-mails of 2026-12-25
and 2026-12-28) about the check results of 0.1.4 and updates the embedded
engine.

* **"stripping debug symbols from DSO" (WARN on the r-devel Linux flavors).**
  Since 0.1.2 the build ran `strip -x -S` on the linked shared object on
  Linux and passed `-Wl,-x` to the linker on macOS, to keep the installed
  size down. Both are removed: nothing strips symbols or debugging
  information any more, neither with linker flags nor after the link
  (`src/Makevars.in`, `tools/config.R`). The package still restricts the
  *exported* symbols to its R entry point, which leaves the symbol table and
  the debugging information in place.
* **"Please ensure forceSymbols = TRUE" (NOTE on r-devel Fedora).** The
  initialization routine now calls `R_forceSymbols(dll, TRUE)`.
* The embedded `polyglot-sql` Rust engine goes from 0.14.6 to 0.14.12 (parser,
  lineage and transpilation fixes; see NEWS.md). Engine 0.14.7 includes the
  fix for the build-time problem that 0.1.4 patched locally, so the vendored
  sources are again identical to the crates.io releases.
* The safeguard introduced in 0.1.3 for r-release-macos-x86_64 and
  r-oldrel-macos-x86_64 (engine crate compiled without optimization on CRAN
  builds for that platform, so the installation fits the builders' 30-minute
  limit) is unchanged; 0.1.4 installs there in 375 s and 660 s.

## Test environments

* local: macOS 26.7 (arm64), R 4.6.0, `R CMD check --as-cran`
* Linux (Ubuntu, arm64, R 4.x in Docker): installation, symbol table and
  debugging sections of the shared object inspected with `readelf`/`nm`
* win-builder: Windows, R-devel: Status OK (2026-12-27 r91164 ucrt;
  install 1272 s, check 477 s, installed size 51.5 Mb; the new check
  "stripping debug symbols from DSO" reports OK)
* R-hub: linux (R-devel), windows (R-devel), macos-arm64 (R-devel): Status OK
  on all three (2026-12-26 r91163, 2026-12-27 r91164 ucrt, 2026-12-28 r91165)
* GitHub Actions: ubuntu-latest (R release, R oldrel-1), macos-latest
  (R release), windows-latest (R release): Status OK

## R CMD check results

0 errors | 0 warnings | 1 note

* `checking HTML version of manual ... NOTE`: skipped because the local HTML
  Tidy is too old (local tooling, not a package issue).

`checking installed package size` reports (INFO) 69.7 Mb locally (0.1.4:
53.9 Mb), almost all of it `libs`: a single shared object with the statically
linked Rust engine, which embeds complete tokenizers, parsers and code
generators for 36 SQL dialects. The increase over 0.1.4 on Linux
and macOS (Linux: about 47 Mb to 68 Mb) is the symbol table and the
debugging information that are no longer stripped. On the macOS x86_64
builders (unoptimized engine, see above) it is larger still.

## Rust / compiled code notes

Following the CRAN policy on Rust packages:

* `SystemRequirements` declares `Cargo (Rust's package manager), rustc >=
  1.88.0, xz`. That minimum was determined empirically as the maximum
  `rust-version` declared by the vendored dependencies and verified by
  building the package with rustc 1.88.0.
* All Rust dependencies are vendored in `src/rust/vendor.tar.xz`, and cargo
  is invoked with `--offline`. **No code or binary is downloaded during
  `R CMD INSTALL`.**
* Compilation is limited to two parallel jobs (`cargo build -j 2`).
* `configure` and `configure.win` only *check* for cargo and rustc and print
  installation instructions; they never install a toolchain.
* Temporary build artefacts (`src/.cargo`, the unpacked `vendor` directory
  and the cargo target directory) are removed after the build, and `cleanup`
  removes the generated `src/Makevars`.
* The source tarball contains no compiled binaries.
* On Linux and macOS the shared object does not reference `abort()` (the
  Rust standard library's last-resort calls are redirected at link time to a
  function that raises an R error; see `tools/config.R`), as requested for
  0.1.2.
* Licenses and copyright of the bundled Rust code, including the upstream
  Polyglot project (MIT) and the SQLGlot-derived portions (MIT), are recorded
  in `inst/COPYRIGHTS`, `inst/AUTHORS` and `Authors@R`.

## Downstream dependencies

There are currently no downstream dependencies.
