---
name: MINDS
description: A charcoal and sage geospatial knowledge workspace.
colors:
  ground: "#303a37"
  panel: "#39443f"
  raised: "#424e47"
  sidebar: "#26332c"
  line: "#647368"
  ink: "#f5f7f2"
  muted: "#c2cec5"
  accent: "#abe2ce"
  selected: "#c8e7d5"
  selected-ink: "#193c2b"
  warning: "#ffd398"
  warning-surface: "#554a34"
  button-surface: "#35423a"
  button-hover: "#4a6252"
  field-border: "#829489"
  error: "#ffd1c9"
  error-surface: "#583f3a"
  paper: "#f6f8f5"
typography:
  headline:
    fontFamily: "Geist, system-ui, sans-serif"
    fontSize: "34px"
    fontWeight: 500
    lineHeight: 1.2
    letterSpacing: "-0.03em"
  title:
    fontFamily: "Geist, system-ui, sans-serif"
    fontSize: "18px"
    fontWeight: 500
    letterSpacing: "-0.01em"
  body:
    fontFamily: "Geist, system-ui, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.55
  label:
    fontFamily: "Geist, system-ui, sans-serif"
    fontSize: "12px"
    fontWeight: 400
  navigation:
    fontFamily: "Geist, system-ui, sans-serif"
    fontSize: "13px"
    fontWeight: 400
rounded:
  badge: "3px"
  control: "4px"
  panel: "0px"
  card: "6px"
spacing:
  action-gap: "8px"
  control-gap: "12px"
  panel-inset: "18px"
  section-gap: "20px"
  page-inset: "24px"
components:
  button:
    backgroundColor: "{colors.button-surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "9px 13px"
    typography: "{typography.navigation}"
  button-hover:
    backgroundColor: "{colors.button-hover}"
  button-primary:
    backgroundColor: "{colors.selected}"
    textColor: "{colors.selected-ink}"
    rounded: "{rounded.control}"
    padding: "9px 13px"
  field:
    backgroundColor: "{colors.raised}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "9px 11px"
  panel:
    backgroundColor: "{colors.panel}"
    rounded: "{rounded.panel}"
  navigation-current:
    backgroundColor: "{colors.selected}"
    textColor: "{colors.selected-ink}"
    rounded: "{rounded.control}"
    padding: "11px 12px"
  badge:
    rounded: "{rounded.badge}"
    padding: "3px 6px"
---

# Design System: MINDS

## Overview

**Creative North Star: "Meridian"**

MINDS uses lighter charcoal and sage surfaces with full-height left navigation. The visual structure connects geographic context, geological records and evidence. Investigation, data management and report review share the same navigation weight and surface vocabulary.

The interface balances technical record density with clear headings, readable metadata and visible control boundaries. A brighter geographic basemap sits within the muted workspace. Pale mint marks the current primary destination and important actions. The MINDS line mark and wordmark anchor the sidebar.

**Key Characteristics:**

- Persistent project context and labelled work areas.
- Tonal charcoal surfaces, sage accents and amber warnings.
- Compact Geist typography, connected panels and small corner radii.
- Responsive stacking that retains access to records and evidence.

## Colors

The frontmatter records the reusable workspace palette. Map layers retain their own geographic encodings.

### Primary

- **Sage accent** (`accent`): links, keyboard focus outlines and prominent assay values.
- **Pale mint selection** (`selected`, `selected-ink`): current primary navigation and primary actions with dark text.

### Secondary

- **Amber warning** (`warning`, `warning-surface`): missing coordinates and map availability notices, always accompanied by explanatory text.
- **Warm error** (`error`, `error-surface`): validation messages and error notices.

### Neutral

- **Charcoal ground** (`ground`): main workspace background.
- **Forest charcoal** (`sidebar`): navigation and project scope.
- **Panel charcoal** (`panel`): tables, records and form containers.
- **Raised sage charcoal** (`raised`): the record inspector and fields.
- **Sage divider** (`line`): panel edges and section separators.
- **Soft white** (`ink`): headings, record identifiers and primary text.
- **Muted sage** (`muted`): descriptions, labels and metadata.
- **Pale paper** (`paper`): map popups, editor and collar-plan figure surfaces, paired with dark text.

**The Selection Rule.** Use pale mint filled navigation for the current primary work area. Secondary destinations use a raised surface and light text. Expandable group summaries carry the current work-area highlight.

## Typography

**Heading and body font:** Geist, with system-ui and sans-serif fallbacks. Regular, medium and semibold files are served locally.

Hierarchy comes from size, medium weight and spacing. Headings remain compact; body text remains regular. Numeric table cells and assay values use tabular figures.

### Hierarchy

- **Headline:** page titles use the headline role and reduce to (28px) on mobile.
- **Title:** panel headings use the title role; subheadings use medium weight at (15px).
- **Body:** the body role governs the workspace. Paragraph line-height is (1.6); page introductions have a maximum measure of (70ch).
- **Navigation and records:** primary destinations, buttons and table content use (13px). Secondary destinations and table headers use (12px).
- **Metadata:** labels commonly use the label role. Compact brand, scope and badge metadata may use (11px). Map record links and inspector detail text use (13px).
- **Inspector emphasis:** selected drillhole headings use (25px); sage assay values use (28px) with smaller unit labels.

## Layout

The desktop shell is a two-column grid: a sticky sidebar (232px) and a flexible content column with a minimum width of zero. The sidebar fills the viewport height and scrolls internally. Main content uses the page inset. Selected project context appears above the page heading; investigation uses the project name directly as its heading. There is no separate desktop top navigation.

Overview work-area links form three equal columns. Supporting panels use a (1.3fr / 1fr) split with the section gap. Panel headers use (15px 18px) padding; bodies use the panel inset. Action groups wrap with the action gap.

The investigation grid connects a record index (190px), flexible map and inspector (260px). The map is (430px) high. The index scrolls internally with a maximum height of (700px) and can receive keyboard focus. Evidence and report panels share the working surface’s lower border. A mint active-work-area strip connects investigation, data and reports above the map.

At widths of (1199px) and below, the sidebar narrows to (210px), content padding becomes (20px), supporting panels stack, and the inspector moves below the index and map. The record index narrows to (170px).

At widths of (700px) and below, the shell becomes a single column. The sidebar becomes a compact document-flow header with the brand, native Workspace menu and project selector. Desktop navigation, brand description and desktop account row are hidden. The mobile menu contains account identity and sign-out. Work-area links and supporting panels stack. Content padding becomes (20px 16px); page actions move below the heading and filters take the available width.

On mobile the investigation map appears first, followed by the record index and inspector. The map height becomes (330px); the index has a maximum height of (270px) with internal scrolling. Its length does not push the map far down the page.

Tables retain a minimum width of (680px) inside horizontal scrolling regions. Mobile tables display a horizontal-scroll hint. Long text wraps within content panels; numeric cells keep their units together.

## Elevation & Depth

Workspace depth comes from tonal layers and thin borders. Content shadows are explicitly removed. The darker sidebar anchors navigation, panels lift slightly from the ground, and fields use the raised surface and the inspector uses the panel surface. Map controls and editor surfaces retain their embedded library behavior.

**The Tonal Depth Rule.** Distinguish ordinary workspace containers through surface color and borders rather than card shadows.

## Shapes

The form language is compact and lightly rounded. The frontmatter defines control, badge, panel and card radii. Inputs and buttons have one-pixel boundaries. The investigation grid and equal work-area strip use straight outer geometry. Status badges are small outlined labels rather than decorative pills.

## Components

### Buttons

Compact labelled buttons have a minimum height of (39px). Standard buttons use the button surface, light text and a sage border. Primary buttons use pale mint and dark green text. Standard hover uses the button-hover surface; the standalone primary variant inherits that background. Mint utility buttons use a lighter mint hover. Disabled buttons reduce opacity to (0.6) and show a waiting cursor.

Buttons and links transition background and text color over (150ms). Keyboard focus uses an accent outline (2px) offset by (4px). Reduced-motion preference removes transitions.

### Inputs / Fields

Fields use the raised surface, muted sage border, control radius and minimum height (39px). Placeholders remain visible. Checkboxes and radio buttons use sage accents and minimum dimensions (16px). Form groups use (18px) gaps. Help text and warm validation messages remain near their fields.

### Cards / Containers

Panels group information with a border and header divider. Record rows use separators and compact metadata beneath the name. Empty states explain the missing content. Notices combine bordered surfaces with written messages. Native disclosures contain secondary task controls, keeping the immediate workspace readable.

### Chips

Status badges use the badge radius and padding, an outlined sage border and (11px) text. Warning badges add amber styling. These badges communicate written status; they are not filter controls.

### Navigation

The sidebar places Overview, Projects, Investigation, Data library and Reports & review at the primary level. Projects and the three work areas are native expandable groups with chevrons; all child destinations are available without first navigating to the parent. Group state is remembered in session storage and synchronised between desktop and mobile menus; native toggling remains available without JavaScript. Links combine text and line icons (17px), with equal padding. Current-section styling uses pale mint, dark text and medium weight. Hover uses muted forest; current-section hover uses lighter mint.

Secondary destinations appear within the current work area. The current destination is underlined. Permissions determine which destinations are rendered. Audit history and platform administration remain separate from ordinary work.

Project scope uses a labelled native select and explicit View button, followed by organisation context. Mobile navigation exposes the same destination hierarchy and an account/sign-out row. Escape closes the menu and restores focus to its summary; choosing a destination closes it. A keyboard-visible skip link moves to main content.

### Tables

Tables use left-aligned sentence-case headers, row dividers and tonal row hover. Numeric cells align right with tabular figures. Horizontal scrolling preserves readable columns on narrow screens.

### Investigation Workspace

The index, map and inspector share a connected border structure. The selected record has a muted green fill. Unmapped records remain in the index with an explicit Unmapped label and amber identifier. The inspector separates collar metadata, assay values and linked-record actions.

The map retains attribution, navigation controls and light popups. The raster basemap retains its original full colours, brightness and contrast. Mint overlays and real collar-name labels identify geological records without recolouring the geographic background. Labels use text nodes, follow the drillhole layer toggle and are bounded to twelve mapped records or the selected collar in larger datasets. A visible-record filter narrows the bounded index; the full register remains the search route for other records. The map initialises at the record bounds to avoid an unnecessary first round of distant tiles. Loading and imagery errors use written status notices while record access remains available. A native spatial-search/layer disclosure sits immediately above the map, containing polygon/radius search and layer toggles.

### Reports and Data Actions

The report writing surface uses pale paper and dark text within the charcoal workspace. The toolbar uses light sage. Collar-plan figures also use a light surface with dark labels. Version and review state use shared panels, actions and badges. Composer generation history is collapsed initially and opens for a requested job or history page.

Workbook import actions communicate their mode: Validate workbook or Import workbook when enhanced behavior is active. The native fallback action reads Validate or import workbook.

## Do's and Don'ts

### Do:

- **Do** keep investigation, data management and review equally discoverable.
- **Do** preserve project scope and visible context across workspace destinations.
- **Do** use tonal surfaces, one-pixel boundaries and compact corners for technical content.
- **Do** retain labels, units, missing-data explanations, attribution and keyboard focus.
- **Do** stack panels at the implemented breakpoints and preserve table and record-index scrolling.

### Don't:

- **Don't** introduce separate desktop top navigation into the sidebar shell.
- **Don't** replace the selected charcoal and sage direction with a blue or near-black workspace.
- **Don't** give ordinary cards elevated shadows or oversized pill corners.
- **Don't** hide unmapped records or use color alone to communicate missing coordinates.
- **Don't** replace readable technical hierarchy with decorative large display type.
