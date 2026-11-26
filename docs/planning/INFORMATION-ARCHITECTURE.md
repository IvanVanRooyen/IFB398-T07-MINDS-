# Workspace information architecture

Proposed design, 20 November 2026. This maps existing application capabilities to a coherent workspace; it does not claim that the navigation or proposed improvements are implemented.

## Organising principle

Users choose **what they are doing** in the navigation and **which project they are working on** in a persistent scope selector. Investigation, data management and report review are equal work areas, using the same underlying project records. A project is a context, not a separate application with a second feature tree.

Keep the global navigation short and labelled. Show the active area's secondary destinations; other areas expand on entry. Avoid an icon-only rail, an always-expanded list of every model, and a dashboard that is the only place a feature can be found.

## Navigation and existing capability coverage

| Primary destination | Secondary destinations | Existing capabilities and routes |
|---|---|---|
| Overview | No submenu | Organisation/project summary, recent accessible evidence, working report series and actionable data gaps. Current `/` and `/home/` should converge on one entry experience. |
| Projects | Project list → project overview | `/projects/`, project detail and boundary editor. An accessible application form is needed for project creation; Django administration is not the ordinary creation flow. |
| Investigation | Map, Prospects | `/map/`, `/prospects/`, prospect creation/detail/edit. Evidence links, linked drillholes and prospect report preparation remain contextual actions. |
| Data library | Documents, Drillholes, Samples, Field surveys, Tenements, Import data | `/documents/`, `/drillholes/`, `/samples/`, `/surveys/`, `/tenements/`, and permitted import/upload actions. Distinguish field surveys from downhole survey stations inside a drillhole. |
| Reports & review | Reports, Review queue | Report series, composition, generation progress and review queue. Version history and approval decisions belong to the relevant report. |

Account and sign-out sit at the bottom of navigation. Audit history and platform administration sit in a separate, permission-controlled administration group. Do not introduce nonfunctional settings pages or organisation-switching controls without underlying support.

### Remove duplicate concepts

- **Reports** is the home for saved report series and starting a report. The current insights, generation and cross-project history pages should not become three competing report homes. Retain old route compatibility while converging their entry points.
- **AI assistance** appears where the task occurs: evidence analysis in a document, optional drafting in report composition, generation status beside the report work. A separate AI section fragments the task.
- **Version history** is a report/document tab, not a second copy of the report/document library.
- **Uploads and imports** are contextual actions plus a findable import entry, rather than new primary work areas.
- **Geological appendix** is part of a saved report. Its frozen data is distinguished from the live drillhole register.

## Project context

The top scope selector offers All projects and accessible named projects. The organisation is separately identified; All projects never means all organisations. Explicitly label organisation-wide/unassigned documents instead of implying that every record belongs to a project.

Entering a project or one of its records makes the containing project explicit. Breadcrumbs identify the project, record type and record. Map, register, library and report links retain that context. Switching work areas preserves it. A visible Clear project/All projects control returns to organisation-wide work; no hidden sticky filter may silently conceal records.

Persist context in shareable URLs and validate it server-side against accessible projects. Invalid/inaccessible identifiers must not silently broaden results. Preserve existing direct links. Navigating to a record in another accessible project updates the visible context to that record's project. If a record conflicts with an explicit scope, resolve the conflict visibly rather than showing contradictory headings.

Samples and field surveys inherit scope through their actual project/prospect/drillhole relationships. Reuse existing organisation and clearance predicates before applying project filters. A project selector, badge or record count must never expose inaccessible names or classifications.

Warn before switching away from unsaved report/form changes. Keep bound form values and server validation errors on failure; do not reset context because a POST failed. Preserve list filters and pagination when returning from a record.

## Screen patterns

| Pattern | Consistent structure |
|---|---|
| Overview | Current scope, three equally discoverable work areas, source-linked records, concrete data gaps and draft/review state. No invented progress percentages or activity. |
| List/register | Title, scope, search/filter controls, result count, permitted primary action and a usable table. Show empty dataset and no search matches as different states. |
| Record detail | Breadcrumb, identity, meaningful status and permitted actions; then Summary, Evidence/relationships and History where those concepts exist. Keep task-specific tabs rather than adding empty universal tabs. |
| Map | Shared project context, layer/record controls, readable legend, selected-record detail and links back to the register. Missing coordinates remain visible as unmapped records. |
| Report workspace | Distinct report identity, saved version and status; editor/evidence/appendix/history; explicit save and submit actions. Review targets a fixed revision. |
| Import/composition form | Context first, required inputs, optional advanced choices, validation and clear outcome. Advanced controls are disclosed progressively without hiding essential requirements. |

The map and table are two views of the same underlying records. Selecting a drillhole should expose its identity and a direct record link. Linked documents and reports should similarly let users move between source evidence and conclusions without returning to the overview.

## Search and scale

Start with clear, scoped search on existing document/report search endpoints and deliberate project/register filters. Preserve query and scope in the URL. Search results distinguish record type and project. Do not draw a global search box until it can actually search the advertised record types; federated search is an explicit additional capability, not a cosmetic control.

Use server pagination and deterministic ordering. Overview previews are bounded and offer a route to the full list. Counts represent the same filtered universe as their links. Report totals count report series, not saved revisions. Coordinate-gap counts derive from actual missing/invalid map geometry, not an invented project-health score.

Bulk actions belong to the register and name their selection scope. Never imply Select all includes other pages unless that operation is implemented. Potentially destructive changes explain their effect and use a deliberate confirmation.

## Roles and permissions

Navigation visibility follows shared capability checks; server-side enforcement remains authoritative. All roles can understand the three work areas, while actions and restricted subpages reflect their permissions. A geologist does not gain import/review permissions through a redesigned menu. Data-manager/admin import restrictions, reviewer approval flags, author ownership and report clearance remain intact.

Counts and overview tasks must follow the same visibility policy as their destinations. Do not show a restricted report's title in an attention panel. Where an unavailable action is relevant to understanding a workflow, use explanatory text instead of a link that ends in a bare 403. Ordinary authors never need platform-admin access to do their work.

## Responsive and accessible behaviour

Desktop uses a labelled sidebar and clear content hierarchy. Tablet and mobile use a visible Menu control with the same destination labels and project scope. The menu supports keyboard focus, Escape, closing after navigation and an accurate expanded state; a native fallback keeps navigation available without JavaScript.

Tables scroll inside a labelled region when the data requires it; the entire document does not overflow. Keep record identity and essential actions accessible on narrow screens, with secondary fields in the detail view. Forms stack, action groups wrap, and the map retains a useful viewport rather than shrinking to an unusable thumbnail. No hover-only record information.

## Validation before delivery

- Walk investigation → prospect → source document → report preparation while retaining project context.
- Walk data-manager import validation → drillhole register → unmapped record → investigation.
- Walk author draft/save/submit → reviewer fixed snapshot/decision → author feedback and exports.
- Verify direct links, back navigation, scope changes, empty/no-result states, denied roles, unsaved changes, keyboard operation and 1440/768/390-pixel layouts.
- Exercise writes on isolated synthetic data, preserving the live preview's volumes and edits.

The implemented direction is lighter Meridian with full-height left navigation, charcoal/sage surfaces and mint/amber functional accents. The current design and responsive rules are recorded in [DESIGN.md](../../DESIGN.md). Core navigation, shared project scope, scoped register search, distinct report series, bounded previews and native author forms are implemented and covered by the workspace acceptance pass. Federated search, bulk operations and universal record tabs remain design guidance rather than shipped capabilities. Browser return navigation retains URL-based scope and filters; no bespoke saved-list-state system is claimed.
