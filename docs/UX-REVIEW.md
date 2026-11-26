# Workspace UX review

Baseline: 20 November 2026. Scope: a professional geospatial workspace that gives investigation, data management and technical review equal prominence.

## Original baseline evidence and limits

The authenticated baseline covers 13 routes at 1440, 768 and 390 pixels: overview, projects, project detail, map, prospect detail, documents, document detail, upload, drillholes, import, report composition, saved report and review queue. These 39 combinations used the geologist demonstration account and read-only requests. No application JavaScript exceptions were observed during this navigation sequence; this is not an interaction or accessibility certification.

The import and review routes correctly returned 403 for that account. Their privileged workflows still require separate data-manager/reviewer coverage on isolated test data. Saves, imports, submissions, approvals, exports, validation failures and no-JavaScript operation remain part of the implementation acceptance pass; this baseline did not exercise writes against the running preview.

The public hostname redirected anonymous traffic to Cloudflare Access. This verifies the signed-out challenge, not the owner's identity-provider journey or the complete Access policy.

## Original baseline findings

| Priority | Finding | Consequence and required result |
|---|---|---|
| High | The sidebar is hidden below the medium breakpoint without replacement navigation. | Mobile users lose the application navigation. Provide labelled navigation at every supported width, with accessible open/close behavior. |
| High | Drillhole content expands the document to 1738 pixels at desktop/tablet widths and 1482 pixels on a 390-pixel viewport. | The entire page becomes horizontally scrollable. Constrain the layout and put necessary horizontal table scrolling inside a labelled region; keep record identity and actions usable. |
| High | Project detail expands to 504 pixels and upload to 495 pixels on a 390-pixel viewport. | Content and controls extend outside the viewport. Make headings, action groups, forms and record sections adapt without page overflow. |
| High | Add Project and Add Prospect lead to Django administration. | Ordinary application authors cannot complete these actions. Use scoped application forms where supported and permission-appropriate actions; separate platform administration from daily work. |
| High | Project links to upload, import and report creation do not retain the selected project; many list/map views are unscoped. | Users repeatedly reselect context and can choose the wrong project's inputs. Carry validated project context across links, lists, forms and report composition without broadening organisation or clearance access. |
| Medium | The global Reporting destination leads to an insights screen, while generation, saved reports, history and approval tools are distributed across routes. | Users lack a clear report workspace. Give drafts, generation progress, version history and review explicit destinations and understandable state. |
| Medium | The overview is mostly count tiles and one recent-document list; document titles there are not links. | It offers little direction for investigation, data maintenance or review. Replace decorative summary with contextual records, actionable gaps and equally discoverable work areas. |
| Medium | Review navigation uses a different operations-manager role value from the backend; import and platform-admin links are visible beyond their permitted roles. | Navigation can hide permitted work or advertise unavailable actions. Derive visibility from shared capability checks; retain server-side enforcement. |
| Medium | The overview and saved-report route lack a top-level heading. Dates on the overview use text measured at approximately 2.5:1 contrast. | Improve page orientation and readable secondary text. Use semantic headings, meaningful page titles, labelled inputs and visible keyboard focus. |
| Medium | Logo requests resolve to `/static/img/img/logo.png` and return 404. Styling and core interactions depend on public CDNs. | Fix static URL composition and verify assets load reliably; package essential styling, fonts and interaction dependencies reproducibly. |
| Medium | Project report queries list revisions rather than distinct report series. | A versioned report can appear as several independent reports. Distinguish report identity from version history in lists and counts. |
| Medium | Review copy describes a compliance queue without distinguishing intended workflow support from certification. | Describe technical review and framework intent accurately, retaining human responsibility and source traceability. |

## Acceptance journeys

1. **Investigation:** open a project, inspect mapped and unmapped records, view a prospect, inspect its source evidence, and enter report preparation with project context retained.
2. **Data management:** find records, inspect a coordinate gap, upload or version a document, validate an import and recover from invalid rows without losing form context. Exercise permitted and denied roles separately.
3. **Reports and review:** create a manual draft with no model service, optionally queue an AI-assisted draft, recover from unavailable-provider/job failures, save an exact version, submit it, review that snapshot and download exports containing the expected evidence appendix.
4. **Shared experience:** verify navigation, keyboard operation, readable feedback, long content, pagination/filter retention, empty states and permissions at 1440, 768 and 390 pixels. Essential forms retain native submission behavior without JavaScript.

## Delivery boundaries

Keep the existing Django, HTMX and MapLibre architecture and preserve report versioning, evidence scoping and organisation/clearance policy. Use a separate stack and synthetic data for write testing. Preserve the running private preview's volumes and user edits. Keep product design documentation and assets in the repository; raw review tooling and captures remain in the external review archive.

The baseline findings below guided the implemented workspace. Write verification used isolated synthetic data; the private preview’s existing records and documents are preserved.

## Organisation proposal

The initial visual concepts were judged too plain. The revised [information architecture](planning/INFORMATION-ARCHITECTURE.md) maps the existing feature set into a short task-based navigation, persistent project scope and connected record workflows. It specifies mobile access, role-aware actions, search boundaries and separation of report identity from revisions. The implementation follows this organisation, with the selected lighter Meridian visual direction and a full-height left sidebar. The document distinguishes implemented behaviour from further aspirations.

## Delivered workspace and acceptance results

The shared shell now supplies five labelled destinations, role-aware secondary navigation and a validated project selector. Context follows register searches, pagination, record details, map data, upload/import and report composition. Ordinary authors use native project/prospect forms. The map combines a real record index, selected-drillhole details and source/report links; missing coordinates remain visible. Reports open as a library of distinct series, with composition and review as explicit tasks.

The interface packages essential fonts and libraries locally, supplies mobile navigation, visible focus, native forms, bounded previews and table scrolling. The selected palette and reusable patterns are recorded in [DESIGN.md](../DESIGN.md). No invented activity, prospect scores or compliance certification were added.

All 638 automated tests pass. Browser evidence covers 66 route/viewport combinations at 1440/768/390 pixels, including privileged import/review pages. Native project/prospect creation, manual generation through a separate worker, narrative/appendix save, submission, approval and PDF/DOCX download passed on isolated data. Workbook validation/import, source upload and unavailable-provider recovery also passed. Responsive report/project overflow found during this pass was fixed and recaptured. See [verification boundaries](VERIFICATION.md), including the absence of real-model/domain validation and a comprehensive accessibility audit.
