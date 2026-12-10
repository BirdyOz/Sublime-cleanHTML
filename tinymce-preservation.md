# TinyMCE preservation — 10 December 2026

## Policy

Restore data-mce-tabindex before removing editor metadata. The saved value wins
if both attributes exist, matching TinyMCE's serializer; a live tabindex can be
editor-controlled. Zero and negative values are retained verbatim. An author
attribute without saved metadata remains untouched. No other data-mce attribute
is automatically renamed. Installed TinyMCE source (Moodle53/public/lib/editor/
tiny/js/tinymce/tinymce.js, register serializer filter) and
[upstream initialization](https://github.com/tinymce/tinymce/blob/7.3.0/modules/tinymce/src/core/main/ts/init/InitContentBody.ts)
establish that tabindex is stashed while editing. Style/href/src duplicates in
bridge DOM are housekeeping; the actual author attributes remain authoritative
for these existing cleanup rules. The exact ghost-text-message element is
removed. Bogus markers are not preservation instructions; no new blanket
subtree-removal policy was introduced.

Empty layout divs now contain a decorative zero-size child guard. Parent styles
and ARIA remain authored values. Text added alongside the child remains visible
and accessible. We do not migrate previously cleaned parent CSS/aria-hidden:
without provenance these may be intentional author values. Existing guarded
quiz icon/stack children and six NBSP guards remain intact.

## Evidence and tests

`tests/fixtures/tinymce-20261210/provenance.json` records original attachment
paths, stage order and SHA-256 hashes. Originals are copied byte-for-byte.
The two separate focused pages and original comparator are preserved too; use
explicit --baseline paths with that archived comparator, not its combined-page
default or self-test. The broader original renderer exports live in MD-to-HTML's
project fixtures with their source hash.

Shell suite covers saved values (0, negatives, positive), conflicts, absent
metadata, housekeeping removal, PRE/code whitespace, layout editing after
cleaning, exact quiz attributes and repeated-cleaning stability.
Native Sublime build 4214 / Python 3.14.6 ran 85 applicable saved-policy fixtures
through the actual clean_html command twice, plus the captured bridged quiz.
Six cases requiring fixture-specific policy overrides were left to the shell
suite; the native check did not import the Sublime stub loader.

## Live Moodle four-stage quiz round trip

On https://moodle53:8890, course TinyMCE tests, Book cmid 315, new chapter 400
(`TinyMCE repaired quiz round trip`), Content field, Admin User, Chrome:
Moodle footer reports 5.3 (Build 20261005). Help → Version confirms active
TinyMCE 8.9.0, matching the installed bundle header (the powered-by link still
contains v7 and is not version evidence). Body classes identify Boost Union;
its exact release remains unverified. Help → Plugins lists 31 installed plugins:
Accessibility checker, Accordion, Anchor, Autosave, Character Map, Code, Code
Sample, Directionality, Emoticons, Equation editor, Full Screen, Help, HTML,
Insert Date/Time, Insert H5P, Insert media, Link, List Styles, Lists, No auto-link,
Nonbreaking, Page Break, Quick Toolbars, RecordRTC, Save, Search and Replace,
Table, Visual Blocks, Visual Characters, WidgetHub and Word Count.
No site settings changed. The previously open chapter 399 source dialog was
left untouched. A UI paste briefly changed the selected Sublime bridge buffer;
Undo restored its prior 5830-character selection before the new bridge session.

The unchanged focused quiz was pasted through source view, saved, reopened,
connected through actual GhostText, cleaned with normal/no prettify, saved,
and reopened again. `verified-roundtrip/` retains all four new captures and hashes.
All stages retained five icons, one stack, six NBSPs and three answer/panel pairs.
Stage 2 carries three data-mce-tabindex=0; stages 1, 3 and 4 have tabindex=0.
All three answers opened the expected correct/incorrect feedback. Enter activated
an answer; Tab from the last answer reached the active tabpanel with tabindex=0.
A screenshot showed the question badge and green check glyph. At viewport
390x844 there was no document overflow (scrollWidth 390); answer widths were
324px, active panel width 328px with scrollWidth 326. Viewport override reset.
This is admin-view verification, not a separate learner-role or screen-reader audit.

Remaining checks: quote Moodle save/reopen, separate core-probe round trip,
assistive technology, exact theme release and full formatted command
path. Long-page GhostText failures remain undiagnosed and separate. Extra empty
paragraphs outside the quiz are retained in captures; no spacing repair applied.
No commit, push, publication or Moodle site-setting change was made.

Final shared PyBuild gates passed: CleanHTML 21 methods plus four syntax targets;
MD-to-HTML 71 checks plus three syntax targets. No skipped suites. Both repository
diff whitespace checks pass. Exact ID/control/icon/stack attributes match stages
1, 3 and 4, including styles, hrefs, ARIA, roles and dual Bootstrap attributes.
