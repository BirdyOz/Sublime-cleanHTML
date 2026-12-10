# CleanHTML manual regression plan

Use scratch copies of `testbed.html` and pristine inputs from
`tests/clean_html_cases.py`. Never overwrite the working fixture merely to test.
Run **BirdyOz - Clean HTML (normal, no prettify)** first to isolate structural
cleanup; then check the final formatting path. Settings policy and rule fields
are documented in `settings-reference.md`.

## Content preservation

1. Run normal on `<div></div><span></span><i class="icon"></i>`.
   All three survive with `&#8203;`; the bare div gets a child span with aria-hidden and
   zero font-size/line-height; the parent remains available for author content. Repeat cleanup: no duplicate guards/styles.
   Ambiguous existing NBSP blanks and named anchors survive.
2. Remove `data-mce-style`, `data-mce-src` and other `data-mce-*` attributes;
   retain ordinary `style`, `src`, `alt`, other data attributes and inner HTML.
   Add an attribute wildcard to the settings rule and confirm its exact scope.
3. Keep unrelated CSS declarations, class tokens and URL query terms. Remove
   configured declarations/tokens only. Image timestamp cleanup must retain
   other query parameters and fragments; timestamps in prose remain unchanged.
4. Preserve PRE indentation, code, scripts, styles and textarea text, including
   optional markers and NBSP. Confirm normal cleanup does not join document lines.
5. Preserve multiple paragraphs inside list items, styled paragraph wrappers,
   negative numbers and ordinary zeros. Remove configured leading list markers.
6. Preserve meaningful BRs and text immediately after a BR. Remove only the
   configured bogus/trailing BRs and whole paragraphs containing only BRs.
   Unwrap image-only paragraphs, retaining image attributes; keep paragraphs
   that mix images with text. Explicit removal selectors win over unwrap.
7. Preserve existing external rel tokens while adding configured link protection.
   Internal target/rel removal follows its settings rule. Named anchors survive.

## Table mode

Run table mode on:

```html
<table>
  <caption><em>Caption</em></caption>
  <thead><tr><th>Plain heading</th><th><strong>Formatted heading</strong></th></tr></thead>
  <tbody><tr><td><p>First</p></td><td><em>Second</em></td></tr></tbody>
  <tfoot><tr><td>Footer</td></tr></tfoot>
</table>
```

There must be no table, caption, table-section, row or cell wrappers remaining.
Plain heading becomes `<h3>Plain heading</h3>`. The formatted header retains
`<strong>Formatted heading</strong>`; paragraph/emphasis/caption content survives.
Column markup is removed. Cell and row boundaries use the configured separators.
Nested tables preserve their inner HTML too. Normal mode preserves table markup.
Repeat both structural cleanup and the HTMLPrettify path to check stability.

## Modes and optional rules

- Normal is the first configured/default mode; deep also replaces `[OPTIONAL]`
  in prose. Excluded code retains it.
- Canvas removes configured comments/targets; ordinary numbers and URLs remain.
- MP and MP Extended are absent from the palette. Their substitutions are
  archived in `legacy-mp-transformations.md` and are not active rules.
- For audio testing, temporarily enable the rule with id `audio-hoisting`.
  Audio elements retain their order and move to the start of body/fragment
  content, followed by the configured separator. Doctype stays before HTML.
  Restore the rule's saved `enabled: false` afterward.

## Settings and editor integration

- Disable a rule, run cleanup, restore it, then confirm the next command loads
  the change without restarting Sublime.
- Introduce an invalid selector, regex, replacement backreference or setting
  type in a temporary override: cleanup reports the rule/key and leaves the
  buffer unchanged. Restore valid settings.
- Check all retained palette entries, shared BirdyOz menu entries and existing
  key bindings. Check both no-prettify and configured HTMLPrettify output.
- Confirm caret and multiple/reversed selections remain usable after cleanup;
  one Undo restores the structural edit. A second unchanged cleanup should
  create no additional structural edit. HTMLPrettify may have its own edit.
- Paste cleaned HTML into Moodle TinyMCE, save and reopen. Confirm empty
  div/span/i placeholders, headings, images, links and formatted cell content
  survive, then clean the returned HTML to remove regenerated editor attributes.

## Guard regression checks — 2026-10-01

Use pristine examples from the shared fixtures on scratch copies. In normal,
no prettify, then normal with formatting:

1. Run the Font Awesome stack example with circle/question layers. Both i tags
   survive with one ZWSP each, no NBSP; the parent receives no extra guard.
2. Run an inline status icon followed by prose. Its guard has zero width and
   authored NBSP between words survives. Check the rendered baseline/alignment.
3. Run a carousel-control-prev-icon span and an empty flex-grow-1 span.
   Both survive with a zero-width guard. Confirm carousel interaction and
   accessible control text still work in the target Bootstrap/theme version.
4. Run an empty `div.spacer` with id/data attrs, height, color and existing
   font-size/line-height. Keep all parent styles and ARIA; put zeros and aria-hidden only on the child
   guard. Insert meaningful text after cleaning and verify it remains visible.
   Check the rendered spacer height; malformed CSS needs manual review.
5. Run blank td/th, blank paragraphs, unknown component blanks and prose NBSP.
   Preserve deliberate visible blanks. Never globally replace NBSP.
6. Repeat with numeric/named ZWSP entities and actual U+200B input. Output uses
   `&#8203;` (raw-text excluded contexts retain their original text semantics).
   Running twice must not duplicate guards/styles/attributes.
7. Check aria-label/labelledby/role/title and explicit aria-hidden=false cases.
   Do not hide labeled icons or native controls. Editable/pre/code contexts
   must not acquire new guard content. Nonempty icon text stays intact.
8. Paste/save/reopen through Moodle TinyMCE. Inspect both editor and learner
   DOM; confirm guards persist, icons have no second width-bearing character,
   stacked layers align, carousel controls work, and decorative accessibility
   remains appropriate. Record Moodle/editor/theme/font/Bootstrap versions.

## Verification record — 2026-10-01

PyBuild passes 18 test methods, including 91 shared fixtures, settings validation,
exact guard/style idempotence and all four syntax targets. No suites are skipped.
Native Sublime passes 97 checks: all 91 fixtures through the actual command with
repeat execution, malformed-settings atomicity, scratch-testbed repeat checks in
all four modes, and table cleanup followed by HTMLPrettify. The formatting check
preserves ZWSP, spacer properties, authored NBSP, table inner HTML and PRE text.

The earlier pending native grouping check is now covered. This does not certify
Moodle TinyMCE save/reopen, rendered icon widths/stack alignment, live carousel
interaction, assistive-technology output, every keyboard/menu entry or Undo.
No mutable testbed or saved audio setting was changed.

See [tinymce-preservation.md](tinymce-preservation.md) for the 2026-12-10 targeted checks and remaining boundaries.
