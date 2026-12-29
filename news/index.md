# Changelog

## polyglotSQL 0.1.5

- Updated the embedded `polyglot-sql` engine from 0.14.6 to 0.14.12
  (upstream changelog:
  <https://github.com/tobilg/polyglot/blob/main/CHANGELOG.md>).
  Highlights inherited by the R API:
  - [`sql_analyze()`](https://strategicprojects.github.io/polyglot-sql-r/reference/sql_analyze.md)
    and lineage on DuckDB: `*` and `table.*` expand over parenthesized
    joins without an alias and over set operations in `FROM` with
    parenthesized branches; filter and join references inside
    parenthesized branches of `UNION`, `INTERSECT` and `EXCEPT` are
    resolved; `USING` and `NATURAL` joins merge only the keys of their
    own group and report the keys of both sides; `VALUES` columns
    without aliases are named `col0`, `col1`, …; subqueries in `FROM`
    can reference earlier tables without `LATERAL`; with a schema,
    schema- and catalog-qualified function calls are no longer reported
    as input columns.
  - Column lineage traces `UNION ALL` queries with more than 64 operands
    back to their base tables, and query analysis uses less memory on
    long chains of set operations and on deeply nested subqueries.
  - Transpilation: MySQL keeps the requested `DATE_TRUNC` precision;
    T-SQL and Fabric use `DATETRUNC(ISO_WEEK, x)` for Monday-based weeks
    and expand select-list aliases in `GROUP BY`; moving CTEs to the top
    level for Hive, Spark, Databricks, T-SQL and Fabric no longer
    overflows the stack on deeply nested queries.
  - DuckDB accepts `TABLESAMPLE 10 PERCENT` and `TABLESAMPLE 10%`
    without parentheses; generating SQL with line comments such as
    `--/*/` no longer fails.
  - Standalone expressions that start with nested parentheses or with a
    scalar subquery, such as `((x)) * 2` and `(SELECT 1) IS NOT NULL`,
    now parse; `NOT a LIKE b` and `NOT a ILIKE b` expose their columns
    to lineage and analysis.
  - Dialect-specific date truncation calls round-trip with their unit
    and time zone (BigQuery `WEEK(MONDAY)`, the third argument of
    PostgreSQL `DATE_TRUNC`); ClickHouse query parameters accept
    keywords as names (`{from:DateTime}`); in Spark, Databricks and
    Hive, `ORDER BY` and `LIMIT` after `FROM VALUES` apply to the
    enclosing query; DuckDB to DataFusion keeps fractional results of
    integer division.
- The local patch to the vendored engine introduced in 0.1.4 is gone:
  engine 0.14.7 includes the fix for the build-time regression
  (<https://github.com/tobilg/polyglot/issues/605>), so the vendored
  sources are again identical to the crates.io releases.
- The shared library is no longer stripped. Since 0.1.2 the build
  removed local symbols and debugging information from it on Linux
  (`strip -x -S` after linking) and local symbols on macOS (`-Wl,-x`) to
  reduce the installed size. The CRAN policy asks packages not to remove
  symbols from shared objects, and doing so makes sanitizers and
  debuggers harder to use, so both steps are gone. The library still
  exports only its R entry point. The installed package is larger on
  Linux and macOS as a result.
- Native routines are registered with `R_forceSymbols()`, so they can
  only be called through their registered symbols.
- `inst/COPYRIGHTS` reproduces the Unicode License v3 notice of the
  vendored crates distributed under it (`unicode-ident` and the new
  `yoke` and `zerofrom`, which the engine now uses to share query nodes
  between scopes).

## polyglotSQL 0.1.4

CRAN release: 2026-12-14

- Updated the embedded `polyglot-sql` engine from 0.14.1 to 0.14.6
  (upstream changelog:
  <https://github.com/tobilg/polyglot/blob/main/CHANGELOG.md>).
  Highlights inherited by the R API:
  - Transpilation from Snowflake to DuckDB is more faithful: `DATEDIFF`
    keeps time components for sub-day units, `DATEADD` keeps `DATE`
    results, `CONCAT`/`CONCAT_WS` propagate `NULL`, `REGEXP_LIKE`
    matches the whole string, `SUBSTR` treats position zero as one,
    `OBJECT_CONSTRUCT` drops `NULL` entries, `STRTOK_TO_ARRAY` splits on
    each delimiter character, and `TIMESTAMP_LTZ`/`TIMESTAMP_NTZ` map to
    supported types.
  - DuckDB output uses `XOR(a, b)` for bitwise exclusive OR and keeps
    the parentheses of one-item `IN` lists; generic `DATE_TRUNC` on day
    and sub-day units stays `DATE_TRUNC` in Spark and Databricks; MySQL
    `DATE_FORMAT` becomes `TO_CHAR` in PostgreSQL, Redshift and
    Materialize; temporal casts, `DATEDIFF` and `STRFTIME` translate
    correctly to SQLite, and division between SQLite, DuckDB, PostgreSQL
    and T-SQL preserves integer and fractional results.
  - Lineage and
    [`sql_analyze()`](https://strategicprojects.github.io/polyglot-sql-r/reference/sql_analyze.md):
    columns that order an aggregate’s inputs, table-function arguments
    (Snowflake `LATERAL FLATTEN`), the keys of `DISTINCT`/`DISTINCT ON`,
    the grouping columns inferred by `GROUP BY ALL` and the implicit
    grouping of `PIVOT` are reported; Snowflake identifier case folding,
    `UNPIVOT`, wildcard `ILIKE` patterns, Redshift PartiQL array
    iteration, tuple `IN` subqueries and merged `USING` keys of outer
    joins are traced to the right sources.
    [`sql_openlineage()`](https://strategicprojects.github.io/polyglot-sql-r/reference/sql_openlineage.md)
    records join keys, filters, grouping keys, window inputs and sort
    keys as `INDIRECT` dependencies.
  - Schema validation resolves catalog-qualified tables, checks `PIVOT`/
    `UNPIVOT` operands, `JOIN ... USING` keys (Spark, Databricks) and
    ClickHouse `PREWHERE`, respects quoted identifier case, and with
    type checking detects column-count mismatches in `IN` subqueries.
  - New syntax accepted: T-SQL prefix aliases
    (`SELECT [total] = a + b`), `INSERT` without `INTO` and joined
    deletes; SQL Server, Snowflake, PostgreSQL, Redshift and Databricks
    `CREATE TABLE` options; Oracle `DEFAULT ... ON CONVERSION ERROR`;
    ClickHouse `INSERT ... FORMAT Values` without inline rows; DuckDB
    grouped `SEMI`/`ANTI` joins and `LISTAGG(a, ',' ORDER BY b)`.
  - Deeply nested CTEs no longer overflow the stack during
    transpilation, and query analysis uses less memory on long CTE
    chains.
- Behavior changes inherited from the engine: SQLite parsing now rejects
  a parenthesized query immediately after `UNION`, `INTERSECT` or
  `EXCEPT`, as SQLite itself does; in
  [`sql_analyze()`](https://strategicprojects.github.io/polyglot-sql-r/reference/sql_analyze.md),
  column uses inside a scalar subquery of the select list identify the
  containing projection in their scope path.
- The vendored `polyglot-sql` sources carry one local patch
  (`for_each_child_mut` in `ast_children.rs` takes its visitor as a
  trait object). Engine versions 0.14.5 and 0.14.6 otherwise generate a
  few hundred copies of the syntax-tree walker, which made an optimized
  build about six times slower (around 50 instead of 8 minutes on a
  recent laptop) and the library larger. Results and run time are
  unchanged. Reported upstream as
  <https://github.com/tobilg/polyglot/issues/605>; the patch is listed
  in `inst/COPYRIGHTS` and will be dropped once a release includes the
  fix.
- Windows: the package now links `libsynchronization`, required by the
  standard library of recent Rust toolchains on the `windows-gnu`
  target.

## polyglotSQL 0.1.3

CRAN release: 2026-11-10

- Updated the embedded `polyglot-sql` engine from 0.12.0 to 0.14.1
  (upstream changelog:
  <https://github.com/tobilg/polyglot/blob/main/CHANGELOG.md>).
  Highlights inherited by the R API: two new dialects, `"hana"` (SAP
  HANA, aliases `"saphana"`/`"sap_hana"`) and `"vertica"`, bringing
  [`sql_dialects()`](https://strategicprojects.github.io/polyglot-sql-r/reference/sql_dialects.md)
  to 36 entries; set-operation output types
  (`UNION`/`INTERSECT`/`EXCEPT`, including `BY NAME` and
  `CORRESPONDING`) are now resolved by
  [`sql_analyze()`](https://strategicprojects.github.io/polyglot-sql-r/reference/sql_analyze.md)
  and the type annotation; Oracle output renders `LIMIT` as
  `OFFSET ... FETCH FIRST ... ROWS ONLY` and compound queries keep a
  trailing `FETCH FIRST`; branch-local row limits inside set operations
  are wrapped in parentheses instead of limiting the whole union; DuckDB
  `//` integer division and `ORDER BY ALL` translate correctly; BigQuery
  named parameters, decimal precision, interval arithmetic and
  `DATE(timestamp, time_zone)` convert to DuckDB faithfully; Snowflake
  `PIVOT`/`UNPIVOT` over CTEs no longer loops in lineage analysis;
  schema validation covers `VALUES` sources, `LATERAL` and
  `INSERT ... SELECT`. From 0.13.3-0.14.1: star expansion honors
  `EXCEPT`/`EXCLUDE`, `REPLACE` and `RENAME` in qualification,
  [`sql_analyze()`](https://strategicprojects.github.io/polyglot-sql-r/reference/sql_analyze.md),
  [`sql_lineage()`](https://strategicprojects.github.io/polyglot-sql-r/reference/sql_lineage.md)
  and
  [`sql_openlineage()`](https://strategicprojects.github.io/polyglot-sql-r/reference/sql_openlineage.md),
  and lineage resolves `PIVOT`/`UNPIVOT` columns and ClickHouse
  `ARRAY JOIN` aliases; `QUALIFY` and `UNION BY NAME` emulation preserve
  output names and ordering; `EXPLAIN` keeps its options and the
  underlying statement; new syntax (ClickHouse pipe queries, Trino
  query-local SQL routines, DuckDB nearest joins, Hive/Spark multiple
  inserts, Doris `MATCH` predicates); DuckDB to BigQuery maps numbered
  parameters (`$1` becomes `@p1`) and `DATE_TRUNC`.
- Behavior change inherited from the engine: transpilations that cannot
  preserve the meaning of the source query (some JSON, numeric,
  temporal, array, locking and time-travel constructs, or `DATE_TRUNC`
  on an operand of unknown type) now raise a `polyglot_transpile_error`
  naming the construct, where earlier versions could return SQL that ran
  but meant something else. An explicit cast in the source usually
  resolves it.
- On macOS x86_64 (Intel), the embedded engine crate is now compiled
  without optimization whenever `NOT_CRAN` is unset, which is how the
  CRAN binaries are built (`configure`/`tools/config.R`). The CRAN
  builders for that platform stop an installation after 30 minutes and
  interrupted the 0.1.1 and 0.1.2 builds. The build is about five times
  faster; the engine runs 2-4 times slower there, which is still a few
  milliseconds per call, and the shared object is larger.
  `NOT_CRAN=true R CMD INSTALL .` gives the fully optimized build. Other
  platforms are unchanged.

## polyglotSQL 0.1.2

CRAN release: 2026-10-08

- Lighter Rust release profile (`opt-level = "s"`, no LTO, 16 codegen
  units) to cut the cost of building from source: about half the compile
  time and roughly a quarter less peak memory for the largest crate.
  This targets the CRAN macOS x86_64 builders, which stopped the
  installation at their 30-minute limit, and the linux-arm64 check,
  where the compiler ran out of memory. On macOS and Linux the shared
  library now exports only its R entry point and leaves out local
  symbols, which keeps the installed size at the level of 0.1.1. The R
  API and results are unchanged.
- On Linux and macOS the shared object no longer references the C
  library’s `abort()`. The Rust standard library calls it as a last
  resort (a failed memory allocation, a panic raised while another panic
  is being handled); those calls are now redirected at link time to a
  function that raises an R error instead, so compiled code can never
  terminate the R session. This removes the `Found 'abort'` NOTE of the
  CRAN linux-arm64 check. Ordinary Rust panics were already caught and
  turned into R errors.

## polyglotSQL 0.1.1

CRAN release: 2026-09-27

- Updated the embedded `polyglot-sql` engine from 0.6.2 to 0.12.0
  (upstream changelog:
  <https://github.com/tobilg/polyglot/blob/main/CHANGELOG.md>).
  Highlights inherited by the R API: parser-depth protection enabled by
  default (deeply nested SQL now raises a `polyglot_guard_error` instead
  of risking a stack overflow); grouping, aggregate and window placement
  errors in semantic validation (`E230`-`E232`);
  [`sql_analyze()`](https://strategicprojects.github.io/polyglot-sql-r/reference/sql_analyze.md)
  now reports scoped non-projection `columnUses` and propagates
  nullability and cast types through CTEs and derived tables;
  `NULLS FIRST`/`NULLS LAST` are preserved when formatting; 128-bit and
  unsigned integer types; name-aligned `UNION BY NAME` handling; many
  dialect fixes (DuckDB, Snowflake, ClickHouse, BigQuery, T-SQL).
- `sql_validate(semantic = TRUE)` now also reports semantic correctness
  errors `E230`-`E232` (ungrouped columns, misplaced aggregates and
  window functions), which invalidate the statement; quality hints
  remain warnings. Default syntax-only validation is unchanged.
- Errors of the new upstream kinds `invalid_input` and
  `column_resolution` are surfaced as plain `polyglot_error` conditions.
- macOS: the Rust build now uses the deployment target of R’s C compiler
  (including a `-mmacos-version-min` flag set in `CC`) instead of the
  version of the running system. This removes the `ld` warning “object
  file was built for newer ‘macOS’ version than being linked” seen in
  the CRAN M1mac checks.

## polyglotSQL 0.1.0

CRAN release: 2026-08-04

Initial release, wrapping the `polyglot-sql` Rust crate 0.6.2.

- Core:
  [`polyglot_version()`](https://strategicprojects.github.io/polyglot-sql-r/reference/polyglot_version.md),
  [`sql_dialects()`](https://strategicprojects.github.io/polyglot-sql-r/reference/sql_dialects.md)
  (34 dialects with aliases).
- Transpilation and formatting:
  [`sql_transpile()`](https://strategicprojects.github.io/polyglot-sql-r/reference/sql_transpile.md),
  [`sql_format()`](https://strategicprojects.github.io/polyglot-sql-r/reference/sql_format.md),
  [`sql_generate()`](https://strategicprojects.github.io/polyglot-sql-r/reference/sql_generate.md)
  with complexity guards and configurable handling of unsupported
  constructs.
- Parsing and validation:
  [`sql_parse()`](https://strategicprojects.github.io/polyglot-sql-r/reference/sql_parse.md),
  [`sql_tokenize()`](https://strategicprojects.github.io/polyglot-sql-r/reference/sql_tokenize.md),
  [`sql_validate()`](https://strategicprojects.github.io/polyglot-sql-r/reference/sql_validate.md)
  (strict syntax, semantic warnings, schema-aware checks).
- Analysis and lineage:
  [`sql_source_tables()`](https://strategicprojects.github.io/polyglot-sql-r/reference/sql_source_tables.md),
  [`sql_lineage()`](https://strategicprojects.github.io/polyglot-sql-r/reference/sql_lineage.md),
  [`sql_analyze()`](https://strategicprojects.github.io/polyglot-sql-r/reference/sql_analyze.md),
  [`sql_optimize()`](https://strategicprojects.github.io/polyglot-sql-r/reference/sql_optimize.md),
  [`sql_diff()`](https://strategicprojects.github.io/polyglot-sql-r/reference/sql_diff.md),
  [`sql_annotate_types()`](https://strategicprojects.github.io/polyglot-sql-r/reference/sql_annotate_types.md),
  [`sql_openlineage()`](https://strategicprojects.github.io/polyglot-sql-r/reference/sql_openlineage.md).
- Classed error conditions (`polyglot_error`, `polyglot_parse_error`,
  `polyglot_transpile_error`, `polyglot_validation_error`,
  `polyglot_guard_error`, …); Rust failures never crash the R session.
- Fully offline source builds via vendored crates (`cargo vendor`).
