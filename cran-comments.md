## Submission

polyglotSQL 0.1.4 updates the embedded `polyglot-sql` Rust engine from 0.14.1
to 0.14.6 (more faithful Snowflake to DuckDB transpilation, lineage and schema
validation fixes, new T-SQL/SQL Server/Oracle syntax; see NEWS.md) and makes
the package cheaper to build and check:

* **Build time and size.** Engine releases 0.14.5 and 0.14.6 instantiate a
  derive-generated syntax-tree walker a few hundred times, which made an
  optimized build about six times slower. The vendored sources carry a
  two-line patch (the walker's entry point takes its visitor as a trait
  object) that removes those copies, including the ones that already existed
  in the engine shipped with 0.1.3. Compared with 0.1.3, installation is
  faster and the shared object is about 10% smaller on the platforms I could
  test (local macOS arm64, win-builder and GitHub Actions; figures below). The patch is declared in
  `inst/COPYRIGHTS` and NEWS.md and was reported upstream
  (<https://github.com/tobilg/polyglot/issues/605>).
* **Windows check time.** 0.1.3 was accepted with the NOTE "Overall checktime
  13 min > 10 min" on r-devel-windows-x86_64. With the
  smaller shared object the same check now takes 335 s on win-builder
  R-devel (0.1.3: 723 s), and the installation 842 s (0.1.3: 2077 s).
* The safeguard introduced in 0.1.3 for r-release-macos-x86_64 and
  r-oldrel-macos-x86_64 (engine crate compiled without optimization on CRAN
  builds for that platform, so the installation fits the builders' 30-minute
  limit) is unchanged; 0.1.3 installs there in 529 s and 1560 s.
* Windows: the package now links `libsynchronization`, which the standard
  library of recent Rust toolchains requires on the `windows-gnu` target.

## Test environments

* local: macOS 26.7 (arm64), R 4.6.0, `R CMD check --as-cran`
* win-builder: Windows, R-devel: Status OK (2026-12-12 r91071 ucrt;
  install 842 s, check 335 s, installed size 54.8 Mb)
* R-hub: linux (R-devel), windows (R-devel), macos-arm64 (R-devel): Status OK
  on all three (2026-12-13 r91077/r91079)
* GitHub Actions: ubuntu-latest (R release, R oldrel-1), macos-latest
  (R release), windows-latest (R release): Status OK

## R CMD check results

0 errors | 0 warnings | 1 note

* `checking HTML version of manual ... NOTE`: skipped because the local HTML
  Tidy is too old (local tooling, not a package issue).

`checking installed package size` reports (INFO) 53.9 Mb locally (0.1.3:
60.9 Mb), almost all of it `libs`: a single shared object with the statically
linked Rust engine, which embeds complete tokenizers, parsers and code
generators for 36 SQL dialects. The size is executable code, not debugging
information or data. On the macOS x86_64 builders (unoptimized engine, see
above) it is roughly twice that.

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
