# Languages of the vendor service tool, as an index for v4.0.0

Read on 2026-12-19 from the code and form resources of the installer build 5.5.19 of the vendor
diagnosis program (the build catalogued in
[vendor-tool-window-catalogue.md](../evidence/vendor-tool-window-catalogue.md)). Purpose: choose
which languages to add to our metadata labels in v4.0.0, and know where the tool can serve as an
index and a terminology check. We write our own labels; none of the tool's translated text is
copied here or anywhere in the repository, and this note gives codes, structure and counts only.
Each statement is marked **read** (code or resource read) or **inferred**, as in
[i18n.md](i18n.md).

## 1. Languages and how one is chosen

- **read** Translation uses a Delphi multilingual component library (TsiLang, version 5.3.1.1):
  one translation table per form, all forms following one dispatcher on the main window. Every
  table declares 15 language slots, in this order:

  | Slot | Code | Language | In the menu |
  |---|---|---|---|
  | 1 | de | German (the source language of the forms) | yes |
  | 2 | en | English | yes |
  | 3 | fr | French | yes |
  | 4 | it | Italian | yes |
  | 5 | es | Spanish | yes |
  | 6 | nl | Dutch | yes |
  | 7 | da | Danish | yes |
  | 8 | sv | Swedish | yes |
  | 9 | no | Norwegian | yes |
  | 10 | sl | Slovenian | yes |
  | 11 | hr | Croatian | yes |
  | 12 | hu | Hungarian | yes |
  | 13 | pl | Polish | yes |
  | 14 | ru | Russian | hidden and disabled |
  | 15 | el | Greek | hidden and disabled; no item has text in this slot |

  So 13 languages can be selected. One dialog (serial-port setup) has a 7-slot table.
- **read** The user picks the language from a Language menu on the main window. Each item
  carries its slot number, and one handler switches the dispatcher.
- **read** The program's settings file has a `[Language]` section with two numeric keys.
  **inferred** One is the slot last chosen (1-based, matching the menu), the other whether
  to ask for a language. This was not checked on a running copy.
- **read** All translations are built into the program's form resources. The installer ships
  no separate language file. The library can load external language files, but this build
  does not use that.
- **read** Not translated:
  - the program's string-table resources (messages built in code). These were not counted.
  - 15 forms have no translation table at all, so they are German only:
    - the two oil-boiler windows: the WTO automat (`TFrmWTO`) and the WTC-OB (`TFrmWTO_OB`);
    - the dynamic EEPROM window;
    - the two BCC windows;
    - the controller-eBUS window;
    - the about, splash, picture, file-open, chart-preview, test-bench and variables dialogs;
    - two serial-port dialogs.

## 2. How the strings are organised, and whether they map to our registers

- **read** Each table has typed sections. Each section is a list of entries keyed by
  *component name and property* within that form, with one column per language slot. Keys
  are not parameter numbers, registers or device addresses.

  | Section | Holds |
  |---|---|
  | Captions | label, tab, button and menu captions |
  | Multi-line texts | longer label texts |
  | Strings | combo-box value lists, among others |
  | Dialog captions | dialog captions (main window only) |
  | Hints | tooltips |
  | Other strings | code-side strings; also the font and character-set settings |

- **Mapping to registers: indirect.** A translated caption belongs to a label component. The
  register belongs to the edit field next to it, and comes from the code catalogue
  (`items-joined.json` of the analysis, the source of the window catalogue), not from the
  translation table. The link is made by matching the German caption text inside the same
  form.
  - **read** 1 249 tool items carry a register. Of these, 1 175 have a field label, and 893 of
    those match a caption key; 9 of the matches are ambiguous (two keys with the same German
    text).
  - Unmatched: 282 labels, whose text is built in code or sits outside the captions, and the
    74 items without a label.
  - **inferred** This is good enough to index terms per field, but every pair must be checked
    by hand.
  - A register number alone is not a key across devices: register 1 of the boiler is not
    register 1 of a room unit. Counts below are therefore (window, register) pairs.
- **read** Value lists (combo items) are in the Strings section, keyed by the combo
  component. They map to a field the same way, and entry by entry by index.

## 3. Coverage per language

**read** Text-bearing entries in the 24 forms that have a table: captions, multi-line texts,
strings and dialog captions. That is 2 574 entries, 2 240 of them with German text.

- Hints are left out: they are almost empty in every language (20 of 2 979 in German).
- "Other strings" are left out: they are mostly settings, not text.
- "Filled" counts any text in the slot. "Own" leaves out entries whose text is identical to the
  German: names, units, numbers, or untranslated copies.

| Code | Filled | Own | Own, % of German | (window, register) pairs with a term (of 750) | Of the 211 pairs released in 3.8.0 |
|---|---|---|---|---|---|
| de | 2 240 | — | 100 | 503 | 137 |
| en | 2 071 | 1 874 | 84 | 489 | 137 |
| fr | 2 072 | 1 927 | 86 | 489 | 137 |
| it | 2 061 | 2 022 | 90 | 489 | 137 |
| es | 2 061 | 2 013 | 90 | 489 | 137 |
| nl | 2 073 | 1 845 | 82 | 489 | 137 |
| da | 2 066 | 1 918 | 86 | 489 | 137 |
| sv | 2 065 | 1 961 | 88 | 489 | 137 |
| hr | 2 024 | 1 970 | 88 | 488 | 137 |
| hu | 2 065 | 1 987 | 89 | 489 | 137 |
| pl | 2 033 | 1 990 | 89 | 488 | 137 |
| ru | 1 749 | 1 707 | 76 | 394 | 108 |
| no | 840 | 734 | 33 | 300 | 128 |
| sl | 867 | 763 | 34 | 300 | 128 |
| el | 0 | 0 | 0 | 0 | 0 |

**Partial languages:**

- **Norwegian and Slovenian** are filled almost only in four windows: the two room-unit windows
  (FS 1.x and FS 2.0), the main window and the generation-5 boiler window (WCM-CPU R5).
  They have 14 of 162 entries in the system manager, and nothing in the remote control or the
  solar module.
- **Russian** is about three quarters of German. In the room-unit windows it reaches about half
  of the captions.
- **Greek** is declared but empty.

**Gaps that matter more than the totals:**

- The **solar-module** window has 40 of 89 captions and multi-line texts in every non-German
  language.
- The **oil-boiler windows** (WTO automat and WTC-OB) have no table at all: German only. They
  hold the oil-boiler work. The gas boiler windows are translated: the generation-5 (R5) window
  has a term for 101 of 102 captions and multi-line texts in the main languages.
- The 211 released pairs are counted from the window catalogue's 3.8.0 marks on register
  fields only:
  - room unit FS 2.0: 149 pairs, 128 with a term in most languages;
  - system manager: 39 pairs, 9 with a term;
  - WTC-OB: 23 pairs, none with a term.
  - Boiler memory fields (R5 and older automats) are not in the count: the code catalogue
    keys them by symbol, not register. Their windows are translated, except the oil boilers.

## 4. Ranking for our users

**inferred** The ranking weighs who writes to us, what ebusd itself serves, and what the tool
covers. No usage figures were measured.

1. **de, German.**
   - It is the source language of the tool and of most vendor manuals.
   - Stock ebusd serves only German or English from its default path ([i18n.md](i18n.md)).
   - Contributors write in it.
   - Check our terms first against upstream `src/de.yaml` of `ebusd-configuration` (3 006 keys):
     that file is the ebusd vocabulary and fits rule 2. Use the tool's German as a second check
     for vendor terms.
2. **nl, Dutch.** A contributor writes in it, and the tool covers it fully (82 % own text).
3. **fr and en.** Already in our metadata. Use the tool as a check on vendor terms only.
4. **pl, it, hu, hr, es, da, sv.**
   - All are fully covered by the tool (86–90 % own text).
   - **inferred** Polish and Italian seem the most likely of these among ebusd users. This is
     not measured.
5. **ru, no, sl.** Partial in the tool, so less of an index. Not before a user asks.
6. **el.** No content.

Not in the tool: Czech and Slovak. **inferred** Both are seen among ebusd users. Labels in
those languages would have no vendor index.

## 5. What the tool can and cannot do for v4.0.0

- It can be an **index**: for a released field, find the tool caption key, then read that key
  in another language when we write our own label. This is a check of terminology, not a
  source of text.
- It cannot be a source: rule of this repository, no vendor text copied.
- **First step:** a generated table (window, register or symbol, caption key, and which
  languages have a term), crossed with every field of the release, boiler memory fields
  included. The figures above are the register-field part of it. The table holds keys and
  flags only, never text.
