# Empty-element guard decision and audit

Decision date: 2026-10-01. Supersedes the earlier blanket NBSP guard policy.
The active policy is `empty_elements` in `CleanHTML.sublime-settings`; Python
supplies generic DOM-based selection, repair and serialization.

## Decision

Use zero-width space for protection that must not add horizontal width. New
protected div/span/i elements and empty fragment/accessibility targets use
ZWSP. Recognized Font Awesome classes, stacked layers, CSS icon/placeholder
classes, Bootstrap carousel icon spans and inline flex-fill/flex-grow-1 spans
also repair legacy guard-only NBSP content to one ZWSP. Nonempty elements and
populated stack parents do not acquire extra guard content.

Known structural layout divs now receive a child span with ZWSP, zero
font-size/line-height and aria-hidden. Never apply these suppressions to the
parent: meaningful content may be added later. Saved selectors still identify
spacer/clearfix/container-fluid divs, explicit data-cleanhtml-spacer and bare
divs. Preserve parent classes, IDs, data attributes, styles and accessibility.
This 2026-12-10 refinement supersedes parent-level suppression below; the
October audit tables and verification counts are historical.

Retain NBSP in deliberately blank td/th and authored prose. Preserve ambiguous
existing visible blanks in unknown components and blank paragraphs. NBSP-only
content is not proof that CleanHTML introduced it: there is no provenance marker.
The global `ordinary-nbsp` text rule is therefore disabled, not redirected to
ZWSP. Only an unambiguous configured guard context repairs existing NBSP.

Keep/add aria-hidden only when a matched decorative i/span/div has no explicit
visibility, label, role, title, tabindex or editable marker. Never add it to
native controls. Do not modify accessible text. Editable/pre/code/raw-text
contexts are excluded from guard insertion and repair.

## Audited paths

| Path | Previous behavior | Current behavior |
|---|---|---|
| `prepare_config` | Validated a single padding character/string | Also validates ordered context guards, recognized characters and preservation policy |
| `is_empty` | Python whitespace trimming recognized NBSP; ZWSP looked like ordinary text | Checks for guard-only content without modifying real text; child elements prevent empty repair |
| `preserve_empty` | Protected div/span/i, meaningful attrs and attributed NBSP | Also protects configured contexts and existing NBSP/ZWSP guards, including otherwise disposable tags |
| `finalize_empty_elements` | Appended the same NBSP everywhere | First matching context chooses guard/styles; fallback adds ZWSP only to new protected empties; ambiguous existing guards remain |
| Pre-unwrap/final empty sweeps | Guarded before unwrap and at pipeline end | Same ordering; guards cannot immediately disappear through unwrapping/removal |
| `apply_rule` unwrap/text branches | Empty protection avoided unwrapping; NBSP text rule skipped placeholders | Protection is shared across repair/unwrap/text; global NBSP rule is disabled |
| `ordinary-nbsp` settings entry | Replaced prose NBSP with ordinary spaces | Disabled, preserving authored non-breaking semantics |
| Explicit remove actions | Removed selected artifacts, including BR-only paragraphs | Still intentional removal precedence; no new blanket removal rule |
| Class/style/attribute actions | Exact token/property/name cleanup | No new font/icon class deletion; unrelated styles and attributes survive spacer merging |
| `move_to_start` audio separator | Generated a bare spacer later padded with NBSP | Disabled by default; when enabled, its clearfix div gets ZWSP and zero line-box styles |
| `flatten_table` | Unwrapped cells, retaining inner HTML | Blank cell NBSP survives; normal mode pads empty cells with NBSP; table mode preserves retained inner content |
| `clean_html` serializer | HTML formatter emitted ZWSP as named entity | Serializer emits U+200B as numeric `&#8203;`, retaining NBSP semantics; no regex scans serialized HTML |
| `legacy-mp-transformations.md` | Historic templates include empty icons/spacers | Inert archive only; no runtime transformation introduced |

Input `&#8203;`, `&ZeroWidthSpace;` and literal U+200B decode to the same character
in BeautifulSoup. They remain protection through cleanup, serialize consistently
outside raw-text contexts, and do not accumulate on a second run. Authored U+200B
inside real text is not removed. Comments inside guard-only elements are retained.

## CSS merging and conservative boundaries

Use the existing quote/comment/bracket-aware CSS delimiter scanner. Update
only configured guard properties and append missing declarations; retain other
property values, including quoted URLs containing semicolons/colons. Preserve
existing important precedence. Subsequent runs do not append duplicate guard
properties or attributes. Preserve malformed CSS for manual review rather than
appending declarations into unterminated strings/comments/functions.

Unknown CSS components can opt in by adding a precise selector to guards.
For intentionally visible blanks, keep them outside zero-width context rules,
or add a more specific NBSP guard before a broader rule. Context rules are
ordered arrays; first match wins. No automatic CSS/pseudo-element introspection
is attempted.

The central Moodle authoring QA note still recommends NBSP for CSS-only icons.
That general guidance conflicts with this width-sensitive use case. Greg's
explicit request and this project-local decision take precedence; the external
vault was not changed. Local routing sources were used; Tolaria was not used.

## Verification and remaining boundary

PyBuild: 18 methods including 91 shared fixtures, configuration/error cases,
exact guard/style idempotence, and four syntax targets. Native Sublime: 97
checks using real commands on scratch buffers, including all fixtures, all
four working-testbed modes and HTMLPrettify integration. No saved audio override
or mutable testbed edit was made.

Remaining: save/reopen through the target Moodle TinyMCE configuration, rendered
icon widths/stack alignment and spacer height, live carousel behavior, and
assistive-technology output. Also check keyboard/menu entry points and Undo if
those editor surfaces are affected by the deployment environment. Record
Moodle/TinyMCE/theme/Bootstrap/Font Awesome versions alongside that evidence.
