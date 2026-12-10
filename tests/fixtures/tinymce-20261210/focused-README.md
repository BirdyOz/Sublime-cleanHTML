# Focused GhostText/TinyMCE suite — 10 December 2026

Two separate small pages, not one combined stress page:

- `01-core-probes.txt`: 13 cases, 2,225 bytes (about 2.2 KB).
- `02-original-quiz.txt`: one unchanged MD-to-HTML Interactive-Question export, 5,222 bytes (about 5.2 KB).

Open a TXT in Sublime, select all and copy its source into the HTML/source view of a new hidden Moodle Page. Do not paste both into the same Page. The HTML twins are identical sources. No images, external libraries, repeated matrix, Canvas elements or bogus-marker experiments are included.

## Why these cases remain

Core probes distinguish IDs from guards; ordinary spaces from NBSP/ZWSP; spans from i elements; and empty block padding. They include nolink element/class contrasts and the precise quotation-wrapper issue, plus a valid block-wrapper control. The nolink class is a comparison candidate; its actual automatic-linking effect is not established by source preservation.

The quiz retains the original guarded icon stack, correct and incorrect feedback, unique control/target IDs and BS4/BS5 attributes. Its body is copied byte-for-byte from the comprehensive baseline; the source hash and original case ID are in `manifest.json`. It is the Bootstrap formative component, not a Moodle mod_quiz activity.

Only TP9013's ROUND-ONE text should be intentionally edited during the core bridge test. Labels sit outside specimens and add no IDs/classes to them.

## Start with the core page

1. Paste `01-core-probes.txt` through the WebUI, save, reopen source, and retain the returned source as `core-webui-baseline.html`. This captures TinyMCE's initial cleanup before GhostText is involved.
2. Connect using the normal GhostText/Sublime workflow. Before editing, retain the exact source received in Sublime as `core-ghosttext-received.html`.
3. Change only ROUND-ONE to ROUND-TWO. Let GhostText send that change back. Save in Moodle, reopen source and retain `core-ghosttext-saved.html`.
4. Supply those three files. Record Moodle/TinyMCE version, theme, role and the field/dialog GhostText was connected to. Keep editor settings unchanged.

The intended single-word edit will appear as an expected difference. Do not restore already-cleaned tags or add test IDs while conducting the bridge comparison.

## Then test the quiz separately

Use another new hidden Page containing only `02-original-quiz.txt`. Save/reopen through the WebUI and retain `quiz-webui-baseline.html`. Retain the GhostText-received source before editing. Change only the visible question wording from “Which action preserves evidence?” to “Which action preserves source evidence?”. Send back, save/reopen and retain `quiz-ghosttext-saved.html`.

Check the icon stack, check/times feedback icons, answer controls and panels in learner view separately. Do not change IDs, classes, target attributes or feedback keys during this test. If the smaller core page still fails to connect, report that result before trying to infer a size threshold or changing settings.

## Comparison commands

Use the copied comparator with an explicit baseline for each stage:

```sh
/Users/gbird/.venvs/workbench/bin/python compare.py core-webui-baseline.html --baseline 01-core-probes.html
/Users/gbird/.venvs/workbench/bin/python compare.py core-ghosttext-received.html --baseline core-webui-baseline.html
/Users/gbird/.venvs/workbench/bin/python compare.py core-ghosttext-saved.html --baseline core-webui-baseline.html
```

Use corresponding quiz filenames for the second page. The tool retains every source change, including expected word edits, and reports missing case markers rather than silently accepting truncated pages. `00-all-fixtures.html` combines both sources only for comparator defaults/self-tests; it is not the recommended GhostText page.

This suite narrows the live integration investigation. It does not claim to diagnose the reported long-page failure, establish a size limit, prove learner interaction, or generalise across sites. No course, editor configuration, converter or template implementation has been modified.
