# Verification

Last recorded application verification: **14 December 2026**. The supported Docker profile passes **638 tests** with real PostgreSQL/PostGIS, Redis and repository-owned test settings. This includes seed/reset and private-preview proxy/CSRF regressions, plus HTTP-level workspace scope, native form, map context and role-navigation coverage. Four obsolete mock-only view tests were replaced by nineteen workspace regressions.

## Reproducibility and CI

The application builds from the repository root with `pyproject.toml`, `uv.lock` and a pinned Python image, with no personal directories, source mount or previously built application image. Runtime pip requirements are hash-pinned exports checked for drift. PostGIS/Redis images are pinned; package updates include the patched Pillow 13 release. GDAL is supplied by the current pinned distribution base.

The same `scripts/check.sh` runs locally and in `.github/workflows/ci.yml`: lock consistency, export drift, whole-repository Ruff, warning-free Django checks, migrations, model/migration drift, the PostGIS suite and offline AI evaluation. The runtime dependency advisory check is separate in `scripts/audit.sh`. It reported no known Python runtime dependency vulnerabilities at verification time; this is not an operating-system/container penetration assessment or a permanent security guarantee.

A clean source-copy/fresh-volume verification covers the supported profile. The HTTP smoke check seeds twice, opens authenticated routes, downloads the exact private source bytes, verifies an anonymous download is refused and waits for a separate worker to complete a manual report job. No model or object store is needed. Hosted GitHub execution runs on pushes and pull requests; review the workflow result for the specific revision.

The December dependency refresh raises the Django minimum and lock to 5.2.20, addressing the seven advisories reported against 5.2.19. The regenerated runtime export passes the advisory audit. See the [Django security release notes](https://docs.djangoproject.com/en/5.2/releases/5.2.20/).

## Application coverage

| Area | Representative checks |
|---|---|
| Access/security | Cross-organisation reads/writes, related-record clearance, platform administration, private downloads and safe geospatial serialization |
| Imports/documents | Real workbook validation, repeat imports, empty-child replacement, dry runs, database/audit failures, concurrent imports/uploads and preserved file versions |
| Revisions/review | Stable series, title changes, stale saves, exact editor-to-review text, review locks and inherited provenance |
| Composition | Explicit selections, linked prospect scope, all drafting options, prompt limits, source changes and manifest persistence |
| Jobs | Concurrent enqueue/claims, durable replay receipts, retry, lease interruption, stale tokens, cancellation/completion races and publication rollback |
| Geological assembly | Scope, bounds, BDL/missing values, empty/coincident locations, version/refresh/removal, review snapshots and parsed PDF/DOCX tables/figures |
| Synthetic seed | Repeat-safe IDs/files/passwords, real source content and snapshot, bounded reset, retained outside records/profiles, rollback/file cleanup, collisions and environment/password guards |
| Spatial/domain integrity | Spheroidal radius membership, polygon edges and boundary contact, date-line/high-latitude queries, scoped evidence, rejected geometry/radii, related-record guards, native edit preservation/clearing and CRS fixtures |
| Workspace | Validated project scope, organisation isolation, scoped cache/map data, native author forms, coordinates, current document counts, latest report series and role-aware navigation |
| Evaluation | Authored passage selection and citation mechanics regressions |

## Interface evidence

The redesigned workspace was exercised in Chromium at 1440, 768 and 390 pixels across twenty ordinary routes, plus data-manager import and reviewer queue routes. The resulting 66 route/viewport combinations return successful pages with loaded local fonts and no document overflow after targeted fixes. Tables retain their own horizontal scrolling. Additional browser checks confirm unsaved composer title, instructions and option changes survive cancelled navigation; the report library searches current report content within project scope, and sample/survey forms preselect the working project. The subsequent Meridian refinement adds native expandable navigation, record filtering and map labels. Browser-intercepted tile requests carry an origin-only Referer; repeated render checks use cached tile fixtures and make no provider requests. A settings regression covers the response policy. These are recorded browser checks, not a complete accessibility or cross-browser certification.

On isolated synthetic data, native submissions with JavaScript disabled completed project/prospect creation, manual report composition through a separate worker, narrative/appendix saving, review submission, reviewer approval and PDF/DOCX download. Additional browser journeys validated and imported the example workbook, found the imported collar in the register, uploaded a source document and recovered the original request after an unavailable-provider drafting failure. Keyboard Enter/Escape navigation and viewer-only action visibility were checked separately.

The model endpoint was deliberately unavailable. These flows establish manual operation and error recovery, not real-model quality. Write checks used a separate database and document volume; no seed/reset or test submissions were performed against the private preview. PDF/DOCX content also has automated file-format coverage; desktop Word/LibreOffice rendering remains unverified.

The spatial milestone adds nineteen real database/HTTP/form regressions and retires three mock-only tests of the old approximation. Browser checks confirm the map submits a centre point and metre radius, rejects invalid input before submitting, and opens linked results with project context. Native edits preserve coordinates/boundaries and show malformed-boundary errors. [Spatial behaviour and limits](data/SPATIAL-INTEGRITY.md).

## Evaluation boundaries

The versioned dataset in `core/ai/evaluation_data/quality-v1.json` has ten answerable passage cases, two no-answer cases and fourteen citation regression cases. Ranked passages hit 8/10 annotated spans; leading excerpts hit 2/10. Synonym and planned-versus-observed misses remain. The partitions were authored alongside the implementation, not independently blinded.

Provider-boundary tests use deterministic responses. Test settings prevent use of configured real model endpoints. No real-model factual accuracy, semantic citation support or domain compliance has been established.

## Re-run

```bash
docker compose -f compose.dev.yml --profile test run --rm checks
docker compose -f compose.dev.yml --profile test run --rm checks sh scripts/audit.sh
docker compose -f compose.dev.yml exec -T web python -m scripts.smoke
```

See [development setup](DEVELOPMENT.md) for environment, seed/reset and cleanup. Smoke checks create synthetic drafts; run them against the disposable local profile.

## Remaining release areas

The separate legacy MinIO/telemetry stack, production deployment, load limits, storage reconciliation, complete spatial/domain invariants, real-model quality and broad accessibility remain open. Raw environment-specific verification outputs are kept outside the distributable source tree; executable regressions, test settings, commands and synthetic evaluation data are checked in.
