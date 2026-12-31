# Release 4.0.0 (unreleased)

Specification 4.0.0 is a major revision written against HED standard schema `8.5.0`; it applies to standard schemas >= `8.5.0` and the library schemas partnered with them. It makes the reserved tags (`Definition`, `Def`, `Def-expand`, `Onset`, `Offset`, `Inset`, `Delay`, `Duration`, `Event-context`) a single table of group rules that applies to every standard schema >= `8.0.0`, and publishes that table, the character sets of section 2.2, and the plurals of the unit names as machine-readable JSON files that validators load. It sets strict rules for tabular files and sidecars (column names, padded values, sidecar keys, nothing trimmed), makes units case-sensitive with per-component rules for compound units, defines how library schemas combine in namespace groups, and adds the JSON and TSV schema formats with the Sources, Prefixes and External annotations sections. Many annotations that passed under 3.3.0 are now errors; read the upgrade notes first. The repository no longer holds schemas or tests; the release PDFs are in `releases/` and are published with the documentation.

## Upgrade notes for implementers

These changes alter what is valid or how validators must report it.

- **Reserved tags (3.2.8).** The group rules of the reserved tags are one generated table, read from `docs/source/_static/reserved_tags.json`, and apply in every standard schema >= `8.0.0`, including `8.0.0` and `8.1.0`, which have no `reserved` attribute. A reserved tag MUST NOT be extended (`Onset/Blah`, TAG_EXTENSION_INVALID c); `Onset/#` may be reported as TAG_EXTENSION_INVALID or PLACEHOLDER_INVALID. `Delay` and `Duration` require a value (TAG_REQUIRES_CHILD b).
- **Versions of the machine-readable files (A.6.1).** `reserved_tags.json` carries `specificationVersion` and `fileVersion`, and `character_sets.json` and `unit_plurals.json` carry `specification_version` and `file_version`, each file in the case of its own keys. A validator MUST NOT apply a file whose file version major number it does not support.
- **`Delay` (3.2.8, 5.3.4).** `Delay` may share a top-level group with `Onset`, `Offset`, `Inset` or `Duration`; on its own it needs exactly one inner group. It may appear only in event tables (TEMPORAL_TAG_ERROR k, l, m). A group with `Delay` is validated as though it were in a row at the delayed time, joined with any rows at that time, or, where there is none, with the other groups delayed to that time, without its `Delay` (the inner group of a `Delay`-only group; otherwise the group with the `Delay` tag removed); it takes no part in the checks of its own row's event marker. Validation adds no row; an error SHOULD be reported for the row that holds the `Delay` group, with the delayed time. A tool may insert rows at the delayed times for analysis (3.2.8.4).
- **Values and units of `Delay` and `Duration` (3.2.8.4).** A negative value is an error (TEMPORAL_TAG_ERROR p); zero is allowed. The limit is the new `minValue` field of `reserved_tags.json` (A.6.2); `maxValue` is defined and unused. The default unit is `s`. In an event table the unit must have a `conversionFactor`, so `month` and `year` are errors there (TEMPORAL_TAG_ERROR n); a descriptor table may use any unit with `Duration`. Under `8.0.0`, whose time units have no conversion factors, a value with no unit or in `s`, `second` or `seconds` is taken as is.
- **Definitions (3.2.8.1).** A definition without a placeholder MAY have no inner group (3.3.0 required one). Only `#` may follow the definition name (DEFINITION_INVALID k). The contents may contain no structural reserved tag at any level (c) and no `unique` tag (i). A name defined twice with identical contents is accepted, even twice in one HED string: identical `Definition` groups are not a repeated expression (TAG_EXPRESSION_REPEATED). Only differing contents are DEFINITION_INVALID (h). An empty inner group (`(Definition/X, ())`) is TAG_EMPTY (c); DEFINITION_INVALID has no reason for it. Contents are compared under the case rule of 3.2.3, so contents that differ only in the case of a value are different. Definitions MUST NOT appear in the annotations of a tabular file. Each annotation of a dummy entry holds only definition groups: `Red, (Definition/X)` is DEFINITION_INVALID (j), while a definition nested in another group, `((Definition/X))`, is reason a only.
- **Time in an event table (3.2.8.3, 3.2.10.4).** The rules for `Onset`, `Offset` and `Inset` use the time in the `onset` column, not the position of a row, so the rows need not be in time order; a table whose rows are out of time order is valid and gets a warning (ONSETS_UNORDERED). The rules apply to one table at a time. An `Onset` with no `Offset` is not an error: its event process does not end within the table and is ongoing at every later row, including the last. A row whose `onset` value is `n/a` has no time and MUST NOT contain `Onset`, `Offset`, `Inset` or `Delay` (TEMPORAL_TAG_ERROR o); it MAY contain `Duration`.
- **`Event-context` (3.2.8.5, 5.5.2).** The group holds no tags outside its inner groups (TAG_GROUP_ERROR d), no `{column}` reference (TAG_GROUP_ERROR e) and no `Def-expand` group at any level (TAG_GROUP_ERROR f), and it may appear only in event tables (TAG_GROUP_ERROR g). Annotators SHOULD NOT write the group; tools generate it. The specification states the rules that the group must satisfy and no longer states how a tool generates it.
- **Tag extensions (3.2.5).** An extension term MUST contain only `name` characters and at least one letter (new rule 6), so `Item/Blech/3` and `Item/1-2` are TAG_EXTENSION_INVALID (b) while `Item/3D-printout` is valid; a letter may be any Unicode letter in standard schemas >= `8.3.0`. A `#` after an extension (`Item/Blech/#`) is PLACEHOLDER_INVALID (d) in every context. These apply to every standard schema >= `8.0.0`.
- **Tags (3.2.2, Appendix B).** Internal whitespace in a tag is TAG_INVALID (b), including a blank directly before or after a slash of the tag path or the slash that begins a value (`Label/ abc`, and `Label/ #` in a sidecar), which 3.2.2 now states; a slash inside a value is part of the value, so `Description/left / right` is valid; leading, trailing or consecutive slashes TAG_INVALID (c), and a non-`name` character TAG_INVALID (d); these replace NODE_NAME_EMPTY and the extension case of CHARACTER_INVALID.
- **Rows at the same time (3.2.10.4).** In an event table, rows whose times are equal as numbers are one event marker: their annotations are joined and checked together for repeated expressions and `unique` tags. Two times are equal when they differ by no more than `1e-9` seconds. Rows whose `onset` is not a number (`n/a`, an empty cell, or any other text) have no time and are never joined; such a row MUST NOT contain `Onset`, `Offset`, `Inset` or `Delay` (TEMPORAL_TAG_ERROR o). A negative number is a time like any other.
- **Onset numbers (3.2.10.4).** An `onset` value is a number, and so a time, only when, with any spaces before and after it removed, it is a valid `numericClass` value; these are the numbers of the BIDS number format. Notations that a programming language may read as numbers, such as `0x10`, `Infinity` or `1_000`, are not numbers and give the row no time, as `n/a` does. Whitespace other than spaces around the value is not removed.
- **Namespace names (3.1.1).** A namespace name is one or more ASCII letters; any other is SCHEMA_LOAD_FAILED (h). Namespace names are case-insensitive: `ts` and `TS` are one namespace in a version specification, and `TS:Red` is a tag of the namespace `ts`. A standard schema earlier than `8.0.0` is SCHEMA_LOAD_FAILED (g).
- **Partnered library schemas (3.1.1.2, 7.3).** A new version is partnered with the latest released standard schema; a partner earlier than `8.2.0` loads but is SCHEMA_LIBRARY_INVALID (c). New library schemas SHOULD be partnered, and current tools do not fully support the development of unpartnered library schemas (3.1.1.2, 7.4.2); B.3 covers SCORE `1.0.0`.
- **Forbidden characters (2.2, CHARACTER_INVALID a).** Control characters, `[`, `]`, `~` and `"` are invalid anywhere in a HED string; the tilde was TILDES_UNSUPPORTED.
- **Case of values (3.2.3, 3.2.7.4).** The schema node names of a tag are case-insensitive in every tag form, but the value that replaces a `#` placeholder is compared exactly as written: `Label/abc` and `label/abc` are a repeated expression, `Label/abc` and `Label/ABC` are not. A tag extension and a definition name are compared like node names, without regard to case. 3.3.0 said only that tags differing in capitalization are equivalent, which read as covering the value too; a validator that ignored the case of values must now compare them exactly. The `tagGroup`, `topLevelTagGroup` and `unique` attributes are inherited, as the schema says (3.2.7.2, 3.2.10.3): a descendant of a tag with `tagGroup` MUST also be in a tag group (TAG_GROUP_ERROR a), a descendant of a tag with `topLevelTagGroup` MUST also be in a top-level group and counts as a separate such tag in its group (TAG_GROUP_ERROR c), and a tag with `unique` and its descendants together may appear only once (TAG_NOT_UNIQUE). The name of each schema node MUST be unique without regard to case (3.1.2.3): a schema with two node names that differ only in capitalization, such as `Red` and `red`, is SCHEMA_DUPLICATE_NODE (a).
- **Units (3.1.2.4, 3.2.3).** Unit names, symbols and SI modifiers are case-sensitive, so units whose names differ only in case are different units and a schema may list both, but a unit name may appear only once in a schema, in one unit class or in two (SCHEMA_DUPLICATE_NODE d); unit names may be pluralized, symbols never. The plural of each unit name is listed in `docs/source/_static/unit_plurals.json` (A.1.1, A.8), which validators load; no plural is derived by a rule or a pluralize function, and a unit name that the file does not list has no plural. The listed plurals are the ones that validators already accept, with two changes: the plural of `degree-Celsius` is `degrees-Celsius`, not `degree-Celsiuses`, and `uV`, a unit name of `8.3.0` and `8.4.0`, has no plural. A value with units is the number, one blank and the unit: `3ms` and `3  ms` are VALUE_INVALID. The characters a unit allows (its `allowedCharacter`, such as `^` in `m^2`) apply to the unit only, never to the value: `Area/3^2 m^2` is VALUE_INVALID (3.2.4); Appendix A no longer says the value is checked against the union of the value-class and unit characters. A compound unit (`m-per-s`, `m-per-s^2`) with `SIUnit` takes one SI modifier on each component, and its conversion is computed per component (UNITS_INVALID c).
- **Case of schema names (3.1.3).** A table in 3.1.3 gives the case rule for each kind of schema name. Schema attribute names and schema property names are case-insensitive, like tag, unit class and value class names: `takesvalue` and `takesValue` are the same schema attribute, where it is defined and where it is used. 3.3.0 did not say. Unit and unit modifier names remain case-sensitive. Each of these names MUST appear only once in its section (3.1.2, SCHEMA_DUPLICATE_NODE e). The rules for combining schemas (3.1.1.5) compare names the same way.
- **Placeholders (3.2.4, Appendix B).** 3.2.4 now states where a `#` may appear in an annotation: only in a sidecar value entry and in a definition (PLACEHOLDER_INVALID a, b had no rule in chapter 3). A `#` must be the whole value of its tag, apart from units after one blank, or the whole second part of a `Definition`, `Def` or `Def-expand` value (`Def/MyDef/#`): `Label/x#` and `Label/#x` are PLACEHOLDER_INVALID (f), which a validator may instead report as VALUE_INVALID or CHARACTER_INVALID, depending on which check finds it first.
- **Tabular files and structures (3.2.10).** A tabular file is encoded in UTF-8, and a byte-order mark at its start is not part of the first column name. A column name MUST NOT be repeated, begin or end with whitespace, or be blank (TABULAR_INVALID a, b, c); names are compared exactly as written. A value in a column with categorical or value HED annotations MUST NOT begin or end with whitespace (TABULAR_INVALID d); an empty value and `n/a` are missing values and are not checked, and the `HED` column is not subject to the rule. In a `.tsv` file a line other than the first MUST NOT be empty (TABULAR_INVALID e) and MUST have as many tab-separated cells as the first line (TABULAR_INVALID f), as BIDS also requires; a single line ending at the end of the file is allowed and a line of only tabs with the right count is a row of missing values. Every offending line is reported by its line in the file (the column-name line is line 1), and the rows are then not validated. These two rules do not apply to spreadsheets or NWB tables. A validator applies the rules of 3.2.10 to every table that carries HED annotations, whether it is stored in a file or held in a data structure in memory (a `HED` column, recognized in a `.tsv` file also when the first line is empty or the name is padded, or a sidecar with HED annotations), and MAY skip a table that carries none. Every value of a value-annotated column other than `n/a` must yield a valid HED string, even when the column is used only in curly braces (VALUE_INVALID d).
- **Event tables (3.2.10, 3.3.4).** A table is an event table when it has an `onset` column anywhere (or the NWB `timestamp` column), and a descriptor table otherwise; 3.3.0 called these files timeline files and required `onset` to be the first column. `Onset`, `Offset`, `Inset` and `Delay` may appear only in event tables.
- **Sidecars (3.2.9).** A sidecar that is stored in a file is encoded in UTF-8, as BIDS requires of a JSON file. A top-level sidecar key and a categorical key under `"HED"` MUST NOT begin or end with whitespace (SIDECAR_INVALID c, d); keys match column names exactly. An annotation in a categorical entry MUST NOT be empty or blank; a column value with no annotation is given the annotation `n/a` (SIDECAR_INVALID e). A `{ref}` with no matching column is SIDECAR_KEY_MISSING (b). A sidecar annotation with curly braces is checked with the annotations of each referenced column substituted, one referenced column at a time, whether or not a file uses that value (3.2.9.3 rule 10); combinations of several referenced columns are not required to be checked in the sidecar and are found per row. A value column's template is substituted with its `#` unfilled, so errors that depend on its value are found per row. For the repeated-expression check only (TAG_EXPRESSION_REPEATED), the other references are removed, as for an `n/a` or blank value, and the annotation with all references removed is also checked; removal is the only substitution for `{HED}`: `(Red, {HED}), (Red)` and `(Red, {color}), (Red)` are invalid sidecar annotations. Rule 3 now removes a reference whose value is blank as well as `n/a`. Curly braces MUST NOT appear as part of another tag, such as the value of a placeholder (`Label/{b}`, rule 8); this is SIDECAR_BRACES_INVALID (d) or the new CHARACTER_INVALID (c).
- **Deprecation and identifiers in a schema (3.1.1.6, A.1.4.7).** The rules for deprecated elements are stated once, in 3.1.1.6: every unit of a deprecated unit class MUST be deprecated (SCHEMA_DEPRECATION_ERROR e), while a deprecated unit MAY stay in a unit class that is not deprecated (`$`, `degree Celsius`); the sentence of A.1.4.4 (now A.1.4.5) that "deprecated schema attributes, units, unit modifiers, or value classes cannot be applied except to elements that are deprecated" is replaced by rules for attributes (d) and for the unit and value classes a `#` placeholder names (f); the `#` placeholder of a deprecated tag MUST itself be deprecated (c). A bad `hedId` is the new SCHEMA_HED_ID_INVALID; 3.3.0 named no code for it. `isPartOf` that is not an existing tag is SCHEMA_ATTRIBUTE_VALUE_INVALID.
- **Loading schemas (3.1.1.5).** Loading does not check whether each schema is compliant: an error in a single schema, such as a duplicate node, does not prevent it from loading and is reported only by schema validation. A version specification fails to load (SCHEMA_LOAD_FAILED) only when a schema cannot be found or parsed, breaks the version and namespace rules of 3.1.1, or conflicts with another schema of its namespace group. Elements shared by libraries of one namespace group MUST be the same apart from their `inLibrary` and `hedId` values and the capitalization of a case-insensitive name (an element of the standard schema partner keeps the partner's spelling, and any other element the spelling of the first library schema in the version specification that contributes it; a merged partnered library schema MUST spell the partner's elements as the partner does, SCHEMA_LIBRARY_INVALID p), and a shared unit MUST be in a unit class of the same name in each library. An unmerged partnered library schema that reuses a name of its standard schema partner, other than a unit class it names only to add units (7.4.1), cannot be loaded (SCHEMA_LOAD_FAILED i).
- **Schema sections (3.1, Appendix A).** Sources, Prefixes and External annotations are required in every schema (SCHEMA_SECTION_MISSING); tools always write them, empty if they have no rows. A schema without them, such as a standard schema released before `8.4.0`, can still be loaded but does not pass schema validation.
- **Changed letter meanings in Appendix B.** Validators that report letters must remap: CHARACTER_INVALID (a) is now the forbidden-character list; TAG_NAMESPACE_PREFIX_INVALID swapped its letters (invalid characters is now (a), an undefined prefix is now (b)); SCHEMA_DEPRECATION_ERROR dropped its old (e), a deprecated property used on an attribute, because a schema property cannot be deprecated, and its old (h), which duplicated (f), so the old (f) is now (e), the old (g) is now (f), and the old (i) is now (g), a deprecated default unit of a non-deprecated unit class; DEFINITION_INVALID dropped its old (b) (an empty inner group is TAG_EMPTY c), so each of its old reasons c-k is now one letter earlier; TEMPORAL_TAG_ERROR (d) is now too many inner groups in an `Onset`, `Inset` or `Offset` group (`Duration` and `Delay` are under l), and (e) is now extra top-level tags in an `Offset` group.
- **Renumbered and renamed sections.** Chapter 1 no longer has 1.2 Brief history of HED; 1.2 Goals of HED, 1.3 and 1.4 keep their numbers. Chapter 3 was reorganized (old 3.1.1 Official schema releases is gone; the new 3.1.1 Version specification holds Namespaces, Partnering, Unmerged loading, Namespace groups and Combining schemas (3.1.1.1-3.1.1.5) and Version updates (3.1.1.6); 3.1.2.x and 3.1.3.x keep their numbers, and 3.1.2.10 is new; the MediaWiki and XML format sections moved to Appendix A.2 and A.3, semantic versioning moved from 3.3 to 1.5, and The `Event-context` tag moved from 3.2.8.4 to 3.2.8.5), Appendix A.1.4 gained two subsections (for example `#a142-conversionfactor` is now `#a143-conversionfactor`) and no longer has A.1.4.x Deprecated attributes, and B.2.3-B.2.5 are now B.2.2-B.2.4. In chapter 4, the old 4.1 (Instantaneous events) is gone, the old 4.2-4.6 are 4.1-4.5, 4.6 (Multiple events) and 4.7 (A complete example) are new, and What else? (old 4.7) is 4.8. In chapter 5, 5.4 (A complete example) is new, and the old 5.7 (Specialized annotation) is 5.5 and holds Event streams (old 5.4) as 5.5.1, Event context (old 5.5, Event contexts) as 5.5.2, Experimental design (old 5.6) as 5.5.3 and Parameter tags (old 5.7.1) as 5.5.4. Renamed headings also change anchors: 3.1 (Schema rules), 3.1.2 (Schema layout), 3.1.3 (Schema naming rules), 3.2 (Annotation rules), 3.2.7.1 (Parentheses and order), 3.2.8 (Reserved tags), 3.2.10 (Tabular files and structures), 3.2.10.2 (Table annotations), 3.2.10.4 (Table-level processing), 6.2 (Table-level handling), 8.1.4.2 and 8.1.4.3 (TSV files, TSV format), 8.3.1 (Schema namespaces versus the ontology namespace), and the Appendix A headings named under Clarifications. Links into the specification that use these anchors must be updated.
- **Keywords in uppercase.** MUST, MUST NOT, SHOULD and SHOULD NOT are written in uppercase wherever they state a requirement; a lowercase "must" or "should" is narrative, advice to annotators, or text in an example. Where a lowercase "should" described something that is an error, it is now MUST: tag forms are equivalent to tools (3.2.2), node names contain no blanks and descriptions no newline (3.1.3.1), the `#` of a sidecar value entry corresponds to a `#` in the schema (3.2.9.2), `Duration` has an inner group (5.3.3), `Definition` groups appear only in sidecars and definition lists (3.2.8.1), an unmerged partnered library schema has an empty Properties section and only the auxiliary items it adds (7.3.3, 7.4.3), a placeholder is replaced by a value (A.1.4), each allowed character has its own `allowedCharacter` entry (A.1.4.1), a MediaWiki entity is on one line and the file begins with its header line, whose library name is lowercase letters (A.2, A.2.2), and an XML attribute without `boolRange` has a `<value>` (A.3.4). Where a lowercase "must" described something reported only as the SCHEMA_ANNOTATION_INVALID warning, it is now SHOULD (A.1.4.2).

## New rules and features

### Reserved tags and temporal annotation

- The definitions from every source MUST be gathered before the rows of a table are assembled (3.2.10.3), so every `Def` and `Def-expand` is checked against all of them.
- 3.2.8 Reserved tags (formerly Special tags) names 19 reserved tags, 9 of them structural, by tag name in every schema version, and gives one table of group rules (value, anchor, other tags, minimum and maximum inner groups, event table only, curly braces), with each column explained before the table, a paragraph on `Delay` sharing a group, and a table of the two-part values of `Definition`, `Def` and `Def-expand`. The section says why the rules are a table generated from `reserved_tags.json`; Appendix A.6 defines the file's parameters.
- No `Def` or `Def-expand` is allowed at the top level of a group whose reserved tag takes no anchor (for example `Duration` or `Delay`).
- `Definition` and `Event-context` groups may not contain a `{column}` reference; group rules are checked after the row is assembled.
- An `Inset`, like an `Onset` or `Offset`, MUST NOT occur at the same time as another `Onset`, `Offset` or `Inset` with the same anchor (3.2.8.3, TEMPORAL_TAG_ERROR i).
- The value of a `Def` or `Def-expand` is checked against the value class and units of the definition's placeholder tag, and a `Def-expand` group stands wherever its `Def` could (3.2.8.2).
- New 3.2.8.4 on `Duration` and `Delay` (units and conversion, as in the upgrade notes).
- A definition with no contents can anchor `Onset` groups whose contents vary (5.1). Its expanded form is `(Def-expand/name)`, with no inner group (3.2.8.2).
- A process is not in the event context of the event marker at which it starts or ends (5.5.2 and the glossary entry Temporal scope now agree).
- The behavior of `Condition-variable` is not yet specified; 5.5.3 describes its intended use (3.2.8).

### Schemas: loading, partnering and namespace groups

- The version guarantee of 3.1.1.6 is stated precisely: a tag of version *X.Y.Z* is still a tag, with the same short form, in any later version with major version *X*, while values, units, tag extensions and the way a tag may be used may become invalid in a minor or patch change.
- New 3.1.1 and 3.1.1.2 define version strings, namespaces and namespace prefixes (the prefix includes the colon, is chosen per dataset and is not part of a schema), partnered and unpartnered libraries, merged and unmerged files (the `unmerged` value is case-insensitive), and namespace groups.
- Rules for combining schemas in a namespace group (3.1.1.4, SCHEMA_LOAD_FAILED): schemas may be listed in any order; no two schemas with the same name, whatever their versions, may be in one group (SCHEMA_LOAD_FAILED c); all libraries in a group must have the same standard partner, and a standard schema listed in the group must be that partner; an unpartnered library must be alone in its namespace; a schema that cannot be found is SCHEMA_LOAD_FAILED (d).
- Identical elements shared by libraries in one namespace group are compatible and kept once, carrying one `inLibrary` value per contributing library; their `inLibrary` and `hedId` values are not compared. 3.3.0 failed the load for any shared tag. Differences in prologue and epilogue are not conflicts. Chapter 7 (7.3.6) illustrates every rule with the test schemas used by hed-tests (testconflict, testclash, testminimal, testaux).
- An unmerged partnered library may not contain a tag of its partner or a Properties section; a merged library's Properties must equal its partner's (SCHEMA_LIBRARY_INVALID i, j, k). A library schema MUST NOT carry `reserved`, define a tag with a reserved name, or root a node under a reserved tag (SCHEMA_LIBRARY_INVALID l, m, n). A standard schema must define the reserved tags `reserved_tags.json` names for its version, and a reserved tag may have no child other than `#` (SCHEMA_RESERVED_INVALID).
- 3.1.1.6 version updates. The table now lists the major, minor and patch changes for each kind of schema item, and the level of a version change is at least that of its largest change. The rules are for schemas that comply with this specification. Changes not in the 3.3.0 table are, as major: a tag renamed or changed in meaning, a `#` child removed, a unit removed unless still derivable, a unit class, unit modifier, value class, schema attribute or schema property removed while in use, and a new major version of the standard schema partner; as minor: any schema attribute value changed other than `suggestedTag` or `relatedTag` (including `allowedCharacter`), a `#` child added, one of those items added or removed when not in use, the schema properties of a schema attribute changed, a schema element or schema attribute deprecated, and the standard schema partner changed to another minor or patch version; as patch: a listed unit removed but still derivable, an extra section item added, changed or removed, and the prologue or epilogue changed. Changing or removing the unit class of a node is minor; 3.3.0 made removal major.
- The prologue and epilogue of an unmerged library schema SHOULD be non-empty; 3.3.0 said they must explain the library (7.3.3).

### Schema formats and attributes (Appendix A)

- The prologue and epilogue are not interpreted, but their characters are checked, in every format; blank lines inside them are kept in MediaWiki. An unmerged library schema has an empty schema properties section, even for properties it uses (7.3.3). An `Attributes` or `Properties` cell of the TSV format is split at its commas, so its values cannot contain a comma.
- B.3 lists the extra TSV files of the libraries partnered with `8.3.0` (`lang_1.0.0`, `score_2.0.0`): a `Prefixes` file (`prefix`, `namespace IRI`, `definition`), an `AnnotationPropertyExternal` file (`Prefix`, `ID`), and a `Structure` file ending with `omn:EquivalentTo`; a TSV reader accepts them.
- 3.1.2.7 lists the rule for the value of each schema attribute (`allowedCharacter`, `conversionFactor`, `defaultUnits`, `isPartOf`, `relatedTag`, `suggestedTag`, `deprecatedFrom`, `hedId`, `unitClass`, `valueClass`, `inLibrary`, `rooted`) with its error code, and the rule that a `boolRange` attribute has no value in the `.mediawiki`, `.xml`, and TSV formats, while the JSON format writes it with the JSON value `true` (new SCHEMA_ATTRIBUTE_VALUE_INVALID b; the attribute is read as true whatever is written, and the released `lang` schemas, which write `requireChild=True` and `takesValue=true`, still load); the A.1.4 entries point to it. `isPartOf` that is not an existing tag is SCHEMA_ATTRIBUTE_VALUE_INVALID.
- Four schema formats: MediaWiki, XML, and the new JSON (A.4) and TSV (A.5) formats.
- New schema sections Sources, Prefixes and External annotations (A.1.6-A.1.8, with subsections in each format). An empty required cell is the SCHEMA_MISSING_EXTRA warning.
- In a merged library schema, the rows that the library contributes to Sources, Prefixes and External annotations carry `inLibrary`, as its schema elements and schema attributes do (3.1.1.3; the form in each format is in A.2.5.7, A.3.5.7, A.4.5.6 and A.5.11.1). A row is identified by its key (`source`; `prefix`; `prefix` and `id`), which appears at most once in its section of a schema file, compared without regard to case (SCHEMA_DUPLICATE_NODE f); a schema with a repeated key still loads with all of its rows, and in a namespace group each of those rows is compared with the rows of the other library schemas. A partnered library schema, merged or unmerged, must not have a row of its own (in merged form, a row with `inLibrary`) with the key of a row of its standard schema partner (SCHEMA_LIBRARY_INVALID h); such a schema still loads if the two rows have the same contents, and fails the load if they differ (SCHEMA_LOAD_FAILED e); in a namespace group, rows of two libraries that are identical apart from `inLibrary` are kept once, with one `inLibrary` value per contributing library, and rows with the same key and different contents fail the load (SCHEMA_LOAD_FAILED e).
- MediaWiki format (A.2.5.7-A.2.5.9): in a row of the Sources, Prefixes or External annotations section the pairs are in a fixed order with `description` last; the value of `description` runs to the end of the row and may contain commas, and the value of any other pair MUST NOT contain one.
- TSV format (A.5.2): the header row of each of the thirteen files is the one written for standard schema `8.5.0`. A tool that writes TSV writes these header rows for a schema of any version; a tool that reads TSV also accepts the earlier header rows, listed in B.3.
- JSON format (A.4): the layout includes the top-level `units` object.
- Every section of a schema, including the prologue and epilogue, is present and may be empty; nothing is optional. The order of sections is a rule of the MediaWiki and XML formats only (3.1.2).
- An unrecognized header attribute does not prevent a schema from loading, does not affect the validation of annotations, is an error in schema validation, and is written back unchanged when a tool writes the schema (3.1.2.1); A.2.2 and A.3.2 point to that rule and no longer call it a warning. The same is stated for an undefined attribute on a schema element (3.1.2.7).
- `annotation` attribute (A.1.4.2): one grammar, `prefix:id value`, where `prefix:id` is a row of External annotations and `prefix` a row of Prefixes; a link to an external ontology term uses a SKOS mapping property (`skos:exactMatch ncit:C25499`). A `dc:source` value must name a row of Sources, by its name or by a URL under its link. A violation is the SCHEMA_ANNOTATION_INVALID warning (a-e). Applies to standard schemas >= `8.5.0` and libraries partnered with them.
- `hedId` (A.1.4.7): `HED_` plus seven digits, assigned only at release and never reused; retired identifiers are recorded under `retired_ids` in hed-schemas `library_data.json`.
- `isPartOf` (A.1.4.9, added in schema `8.3.0`) is documented, and every attribute in A.1.4 now has a description.
- `allowedCharacter` (A.1.4.1): a name is a row of the 2.2 table, the alias `slash`, or a single character naming itself. From standard schema `8.5.0` and in partnered libraries, the names a value class declares define its characters; older schemas use the recorded defaults.
- Value classes (A.1.3): `textClass` is the new `value-text` set from `8.5.0` and `text` before; `nameClass` drops `blank` and `period`; `numericClass` drops `caret`; `dateTimeClass` follows the BIDS Datetime format (RFC 3339 with optional offset, one to six fractional digits, hour 00-23), and the date must exist in the Gregorian calendar; `IRIClass` is removed; `posixPath` is the POSIX portable filename character set and the slash (letters, digits, slash, period, underscore, hyphen) in standard schemas >= `8.6.0`, and digits, letters, slash, colon before (B.3); no placeholder of a standard schema uses it.
- Schema properties use their domain and range names, with the old names listed (A.1.5).

### Units

- `anyUnits` (`8.5.0`, with `Quantity`): a pseudo unit class whose placeholder accepts a unit from any unit class; a listed unit wins over a derived form (`dB`); a string derived by two classes and listed by none is SCHEMA_DUPLICATE_NODE (c); `anyUnits` may list no units or `defaultUnits` (SCHEMA_ATTRIBUTE_INVALID d).
- A `#` placeholder has at most one unit class and, when it has one, `valueClass=numericClass` as its only value class; several value classes are allowed only without a unit class (SCHEMA_ATTRIBUTE_VALUE_INVALID; checked for `8.5.0` and libraries partnered with it).
- No unit of a class may be derivable from another unit of the class by an SI modifier (SCHEMA_DUPLICATE_NODE b, `8.5.0` and libraries partnered with it); `defaultUnits` may be such a derived form (`mA`, `uV`).
- `conversionFactor` (A.1.4.3) is the factor by which a value in the unit is multiplied to obtain default units; a unit without one has no defined conversion.
- The `unitPrefix` attribute and `$` are deprecated as of `8.5.0`, and `unitPrefix` no longer has an effect on validation: every unit is written after its value, so `Quantity/$ 50` is an error and `Quantity/50 $` is valid with the deprecation warning (3.1.2.4, 3.2.4, A.1.4.23). 3.3.0 said that a unit with `unitPrefix` appears before the value. The A.1.1 unit table reflects `8.5.0` (25 unit classes).
- The A.1.1 table of unit plurals is generated from `docs/source/_static/unit_plurals.json`, which lists the plural of every unit name of the released schemas that has one (38 entries); validators load the file instead of deriving plurals. The plural of a unit name with an SI unit modifier is the modifier followed by the listed plural (`milliseconds`). Appendix A.8 defines the file.

### Character sets

- The 2.2 table is generated from `docs/source/_static/character_sets.json`, which gives each set as a regular expression usable from Python and JavaScript, the per-version defaults of the standard value classes, and the characters that structure a HED string; validators load the file instead of transcribing the table. Appendix A.7 defines the file and its fields.
- An element description, the prologue, and the epilogue may contain the `text` characters and the comma; 3.3.0 allowed no comma in the prologue and epilogue (2.2, 3.1.2.2, 3.1.2.9, SCHEMA_CHARACTER_INVALID d, e).
- The name of every schema element, schema attribute and schema property consists of `name` characters; the name of a unit or unit modifier may also contain the characters it declares with `allowedCharacter`, as `m^2` declares `caret` (3.1.2). SCHEMA_CHARACTER_INVALID b and c are reworded to match: b covers the schema elements other than tags, the schema attributes and the schema properties, c a blank in a unit name or symbol. The deprecated unit `degree Celsius` is the one exception, and an annotation that uses it is valid with a deprecation warning (3.1.2.4, A.1.1).
- `text` and `value-text` do not include the double quote, which no HED string may contain (CHARACTER_INVALID a); a double quote in an element description, the prologue, or the epilogue of a schema is SCHEMA_CHARACTER_INVALID (d, e). The epilogues of the `score` library schemas `1.0.0` to `2.0.0` contain double quotes; these schemas still load.
- New set `value-text`; `slash` is renamed `forward-slash` and kept as its alias; the misspelled name of `vertical-bar` is corrected; `name` no longer lists `period`; `nonascii` is code 160 and above.

### Tabular files and sidecars

- The column-name rules apply to spreadsheets with a header row and to NWB tables; the NWB `timestamp` column counts as `onset`, so a table with both repeats a name.
- Curly-brace notation applies to any container of named columns. How the annotations of an NWB table are assembled and validated, including column references, is not yet finalized (6.4.3).
- The BIDS `duration` column has no HED meaning of its own: it is not a `Duration` tag and contributes to a row's annotation only through a sidecar entry (6.3.1).
- The limits of one `HED` column per NWB table and one `HedLabMetaData` per NWB file are checked by NWB, not by HED validation (6.4.2, 6.4.4).
- A value of a categorical column that has no annotation in the sidecar, and a curly-brace reference to a column that the tabular file does not have, are warnings (3.2.9.2, SIDECAR_KEY_MISSING a, b); the text no longer says a tool may choose to warn.

## Error codes (Appendix B)

Error codes are defined only in Appendix B. The chapters and Appendix A state what is required or invalid and name the code a tool reports in only a few places: for some rules about schemas in 3.1 and 7.3.6, and once in 3.2.4 for the characters of a value.

### Added

- ONSETS_UNORDERED (warning): the rows of an event table are not in time order.
- SCHEMA_ATTRIBUTE_INVALID (d): the pseudo unit class `anyUnits` lists a unit or has `defaultUnits`.
- SCHEMA_ATTRIBUTE_INVALID (e): a schema property is used but is not defined in the properties section.
- SCHEMA_PLACEHOLDER_INVALID (a, b): a `#` placeholder has another child beside it, which may be a second `#` (a), or has children of its own (b); the rule is stated in 3.1.2.3.
- TABULAR_INVALID (a-f): repeated, padded or blank column name; padded value in an annotated column; empty line (e); line with a different number of cells than the column-name line (f).
- SCHEMA_ANNOTATION_INVALID (warning, a-e).
- SCHEMA_MISSING_EXTRA (warning).
- SCHEMA_RESERVED_INVALID (a, b).
- SCHEMA_HED_ID_INVALID (a-e): a `hedId` that is malformed, outside the identifier range of its schema, used by two entities, changed from the previous released version, or retired (A.1.4.7). 3.3.0 named no code for these.
- B.3 Differences for earlier schema versions: the schema-version notes are removed from the chapters and appendices, and the rules that a validator applies differently to an earlier standard schema (or a library partnered with one) are collected here, including how attribute inheritance is decided in standard schemas < `8.3.0`, which do not use `annotationProperty`. Its opening says that a standard schema < `8.5.0`, or a library partnered with one, loads and validates annotations but is not fully compliant, and that every entry applies to the unpartnered SCORE `1.0.0` as to standard schema `8.1.0`, whose auxiliary sections it has.

### Removed

- NODE_NAME_EMPTY: the slash cases are TAG_INVALID (c).
- TILDES_UNSUPPORTED: the tilde is CHARACTER_INVALID (a).
- UNITS_MISSING (warning): no replacement; units are optional (3.2.4). VERSION_DEPRECATED (warning): no replacement; a standard schema earlier than `8.0.0` is SCHEMA_LOAD_FAILED (g).
- REQUIRED_TAG_MISSING: no replacement. The `required` schema attribute, defined only in standard schemas < `8.3.0` and the unpartnered SCORE `1.0.0` and put on no tag by any released schema, has no effect (B.3, which says the same of `recommended`); its rules in 3.2.10.3 and in the 3.3.0 DEFINITION_INVALID (j) are removed.
- STYLE_WARNING (warning): no replacement. The capitalization of schema nodes and of tag extensions remains a convention (3.1.3.1), and no code is reported for it.

### New or changed reasons

- CHARACTER_INVALID a, c (curly braces as part of another tag in a sidecar annotation); DEF_EXPAND_INVALID e (only a definition with contents); DEFINITION_INVALID c (structural reserved tags at any level), h (only differing contents), i (`unique` only), j (a definition outside a dummy sidecar entry or a separate definitions list), k (a part after the name other than `#`), and the old b is gone; ELEMENT_DEPRECATED b (a deprecated unit or unit modifier; unit classes and value classes are no longer named); PLACEHOLDER_INVALID d, e (several `#`), f (`#` not the whole value); SCHEMA_CHARACTER_INVALID b, c, d, e; SCHEMA_DEPRECATION_ERROR e (its rule is now stated), f (a non-deprecated `#` placeholder that names a deprecated unit class or value class), g (a deprecated default unit of a non-deprecated unit class), and the old e and h are gone; SCHEMA_DUPLICATE_NODE a (node names compared without regard to case), b, c, d (a unit name listed twice in a schema, in one unit class or in two), e (a unit class, unit modifier, value class, schema attribute or schema property name listed twice in its section); SCHEMA_HEADER_INVALID c (`unmerged="true"` in a standard schema header); SCHEMA_LIBRARY_INVALID c, d (`rooted` needs `library` and `withStandard`, no longer `unmerged`), e (the rule for a merged schema), g (also rows of the extra sections), h (now a row of the extra sections with a key of the partner), i-n, o (`unmerged="true"` in a library schema header without `withStandard`), p (a merged partnered library schema spells an element or attribute of its standard schema partner with different capitalization); SCHEMA_LOAD_FAILED a (also a listed standard schema whose version differs from the group partner), b (conflicting shared elements, no longer any shared tag), c, d, e, f (a schema file that cannot be parsed in its format, when no MediaWiki or XML format code applies; no code is specific to the JSON or TSV format), g, h, i (an unmerged partnered library schema that reuses a name of its standard schema partner), j (an unpartnered library schema that shares its namespace with another schema); SCHEMA_SECTION_MISSING b; SIDECAR_BRACES_INVALID b (also a column whose annotation references the column itself), d (curly braces as any part of another tag, not only a placeholder value); SIDECAR_INVALID c, d, e; SIDECAR_KEY_MISSING b; TAG_EXTENSION_INVALID b, c; TAG_GROUP_ERROR c, d, e, f, g; TAG_INVALID b, c, d; TAG_NAMESPACE_PREFIX_INVALID a, b (letters swapped; b now also covers a tag without a prefix when every schema in the version specification has one); TAG_NOT_UNIQUE a (a `unique` tag and its descendants count together); TAG_REQUIRES_CHILD b; TEMPORAL_TAG_ERROR d, e, h, i (`Inset` included), k, l, m, n, o, p; UNITS_INVALID c; VALUE_INVALID a, b, c, d (renumbered: the old a is gone); WIKI_DELIMITERS_INVALID e (a piece of a Sources, Prefixes or External annotations row that is not a `name=value` pair).

## Clarifications

- Appendix B says what the star on a code means: the code is a warning, which does not make the annotation or the schema invalid and which a tool may let the user suppress; every other code is an error. ELEMENT_DEPRECATED, which had the star, now also has the (WARNING) line.
- B.2.4 names the four schema formats instead of saying that a file "is not proper XML", and says that the Python exception carries SCHEMA_LOAD_FAILED when the schemas of a version specification cannot be combined.
- Appendix B says that an annotation or a schema that breaks more than one rule may fit more than one reason or code, that a validator MAY report any of them, and that the specification does not fix the order of checks. Earlier versions said so only for particular pairs of codes.
- Blanks before and after a comma or a parenthesis in a HED string are not significant (3.2.7). Earlier versions said so only in the definition of TAG_EMPTY.
- New 3.3 Annotation semantics: reversibility, grouping, event structure, row assembly, and event tables versus descriptor tables. Tags describing properties of one object SHOULD be grouped; a descriptor table may use `Event` tags but not `Onset`, `Offset`, `Inset` or `Delay`.
- The short form of a tag is its last node alone; a path that starts between the root and the last node is an intermediate form (Chapter 2). All unit modifiers are case-sensitive (A.1.4.16). The tags of one namespace group are the ones written without a namespace prefix (3.2.6, 6.3.5).
- Schema file formats are described only in Appendix A. The MediaWiki and XML format sections of Chapter 3 and their example schema are now in A.2.1 and A.3.1; Schema layout (3.1.2) lists the sections without markup; the rooted-node example of Chapter 7 is in A.2.4; and Chapter 8 no longer repeats a tag and an attribute in MediaWiki and XML form (its sections 8.1.4.4, 8.2.2.1, 8.2.2.2, 8.2.3.4 and 8.2.3.5 are removed and the following ones renumbered).
- The rules that a schema attribute and a property must be defined before use, which were stated only in the MediaWiki format section, are in 3.1.2.7 and 3.1.2.8.
- The `requireChild` rule, which was stated only in A.1.4.11, is in 3.2.4: a tag MUST NOT end at a schema node that has the attribute. A value satisfies it when the node has a `#` child; otherwise a descendant of the node or a tag extension does (TAG_REQUIRES_CHILD a).
- The rules for schema version changes are stated once, in 3.1.1.6 Version updates, which is normative; 1.5 Semantic versioning points to it.
- Chapter 2 has 30 new entries, each a short definition that stands on its own and links only to other glossary entries: Anchor, Assembled annotation, Definition, Descriptor table, Event process, Event table, HED entity, HED ontology, hedId, Library schema, Namespace, Namespace group, Namespace prefix, Node, Partnered library schema (with unpartnered), Placeholder (with value), Point-event model, Reserved tag, Schema attribute, Schema element, Schema item, Schema property, Schema section, Sidecar, Standard schema, Structural element, Table, Tag extension, Top-level tag group, and Version specification. The `Event-context` entry is rewritten. The Reserved tag entry names `reserved_tags.json` as the file that validators use, and the Event table entry gives the NWB `timestamp` column as an equivalent of `onset`.
- The terms for the parts of a schema follow the HED ontology: a schema element is a tag, unit class, unit, unit modifier or value class; schema attributes, schema properties and the structural elements (header, prologue, epilogue) are HED entities but not schema elements; the classes and properties common to all schemas are the base ontology (2.1, 8.2). A schema attribute with `elementDomain` may also be assigned to a schema attribute, a schema property carries only `hedId` and cannot be deprecated, and no schema attribute is assigned to the header (3.1.2.8). Chapter 8 is corrected against the ontology release of 2024-06-10.
- "Auxiliary sections" has one meaning, the one in Chapter 2: the sections for unit classes with their units, unit modifiers, value classes, schema attributes and schema properties. The prologue, the epilogue and the three extra sections are not auxiliary sections (7.3.3, 7.3.6, 7.4.3, A.2.3). Three headings of Appendix A are renamed to say what they contain, which changes their anchors: A.1 is "Auxiliary and extra schema sections", and A.2.5 and A.3.5 are "MediaWiki (XML) sections after the schema section"; the new A.4.5 is named the same way. The merge rules for auxiliary sections (3.1.1.5) now name unit modifiers and schema attributes.
- 3.2.8 names the ten reserved tags that are not structural, says that they carry no rules beyond their schema attributes, and points to 5.5.3 for the intended use of `Condition-variable`. A.1.4.12 points to 3.2.8 for this.
- Chapters 4 and 5 were rewritten. Annotations are given in short form only, and chapter 5 summarizes the forms of `Definition`, `Def`, `Def-expand`, `Onset`, `Offset`, `Inset`, `Duration` and `Delay` in boxes with notes. Each chapter has a complete example of the same experiment, with an event table and its sidecar: 4.7 models the events as point events, and 5.4 models the display of each shape as an event process. Chapter 5 also has new examples for `Inset`, a sidecar with `Delay`, event processes that overlap, condition variables, and `Time-block` with `Experimental-trial`. An event that lasts is called an event process, and 5.3 explains why temporal scope applies only to an event table.
- Chapter 6 (6.2 Table-level handling) defines a tabular file as one table with a one-line header and one or more sidecars.
- New 6.4 HED support of NWB: the four types of the ndx-hed extension (`0.3.0`), where an NWB file holds what a BIDS dataset holds in a `HED` column, a sidecar and `dataset_description.json`, the forms of the HED version in an NWB file, and pointers to the chapter 3 rules for NWB tables. Chapters 1 and 6 name NWB beside BIDS.
- Chapter 7 was rewritten: unpartnered libraries (7.2), partnered file formats and filenames (7.3.1, 7.3.2), merged versus unmerged files (7.3.3), and rules for designing libraries (7.4); the SCORE `1.0.0` and `1.1.0` examples are marked historical.
- Examples of library schema headers, rooted nodes and version specifications use SCORE `1.0.0` (unpartnered) and MOUSE `1.0.0` (partnered) instead of TESTLIB, which is removed from hed-schemas.
- Chapter 8 separates schema namespaces from the `hedId` ontology namespace (8.3.1) and describes the 13 files of the TSV format, including the Sources, Prefixes and External annotations files. The identifier range table (8.3.2) adds the tag ranges of the MOUSE and SLAM library schemas. 8.3.3 states the IRI of an entity: its `hedId` appended to the undated entity prefix `http://purl.org/hed/hed/`. The ontology release of 2024-06-10, which declared a dated prefix, is the one exception.
- Each rule is now stated in full in one place, and other places point to it. Where copies disagreed, this now holds. A definition appears only in a dummy entry of a sidecar, whose top-level key is not a column name and whose `"HED"` value (a dictionary of annotations or a single HED string) holds only definitions, or in definitions supplied apart from any sidecar or table, such as the `definitions` of an NWB `HedLabMetaData` (3.2.8.1, DEFINITION_INVALID j); 3.2.10.2 had allowed any sidecar entry that holds only definitions. An `Inset` needs an ongoing `Onset`, not a later `Offset` (5.3). An unmerged partnered library schema MUST NOT repeat a schema element or schema attribute of its partner, except a unit class that it names only to add units (7.4.1, SCHEMA_LIBRARY_INVALID i); chapter 7 had named only tags. The equivalence of the long, intermediate and short forms of a tag is stated in 3.2.2.
- The sentences that named the specification version `3.2.0` as the one that introduced curly braces (3.2.9.3) and partnered library schemas (chapter 7) are removed; this file records those changes, and the rules they qualified are unchanged. The differences for earlier schema versions stay in B.3.

## Corrections

- The examples of Chapters 4 and 5 were checked against the `8.5.0` schema: a `Def-expand` group carries the placeholder value and its contents as an inner group, a definition with a placeholder leaves the units to the `Def` value, the `Delay` example is one HED string, the swapped `xxx`/`yyy` of the `Delay` notes are fixed, and `Item-count-interval`, which no schema defines, is replaced by `Item-interval`.
- Chapter 5 drops the notes that `Delay`, `Duration` and `Inset` would not be supported until `8.2.0`.
- Chapter 1 has unique section numbers: the section Brief history of HED was removed (3.3.0 had two sections 1.2, that one and Goals of HED). The chapter links to hed-tests and the HED schema browser. Its overview of the chapters (1.4) lists Chapter 8.

## Document and repository

- The specification PDFs moved from `hedspec/` to `releases/`, renamed `hed-specification-X.Y.Z.pdf` (the 3.x PDFs are kept). Each release's PDF is built from the HTML by `scripts/do_spec_release.py`; a maintainer attaches it to the GitHub release and adds it to the Zenodo record. The site publishes the releases at `/releases/` with `hed-specification-latest.pdf`, and the unreleased state of `main` with its PDF under `/prerelease/`. See `RELEASE_GUIDE.md`.
- The standard schemas (`hedxml/`, `hedwiki/`) were removed; their home is the hed-schemas repository. The JSON validator tests (`tests/`) moved to the hed-tests repository.
- The documentation is built with Sphinx and the Furo theme and published on GitHub Pages; ReadTheDocs and its PDF build were retired. `pyproject.toml` owns the specification version.
- CI checks spelling (typos, which replaces codespell), markdown format (mdformat), the generated tables (`scripts/generate_character_table.py --check`, `scripts/generate_reserved_table.py --check`, `scripts/generate_unit_plural_table.py --check`) and the release PDFs (`scripts/do_spec_release.py check`) on every push and pull request, and links (lychee) weekly.

# Release 3.3.0 July 5, 2024

Specification 3.3.0 accompanies HED standard schema `8.3.0`. It adds Chapter 8 on the HED ontology and the `hedId` identifiers, "lazy partnering" for loading several partnered libraries together, named character sets with UTF-8 support, domain and range names for the schema properties, and deprecation. The onset errors are merged into TEMPORAL_TAG_ERROR with new rules for `Delay` and `Duration`, and tabular files whose first column is not `onset` may not use `Onset`, `Offset` or `Inset`.

## Upgrade notes for implementers

- Error codes renamed: ONSET_OFFSET_INSET_ERROR -> TEMPORAL_TAG_ERROR; TAG_PREFIX_INVALID -> TAG_NAMESPACE_PREFIX_INVALID (3.2.6 is now Tag namespace prefixes).
- Schema properties renamed (A.1.5): `boolProperty` -> `boolRange`, `elementProperty` -> `elementDomain`, `nodeProperty` -> `tagDomain`, `unitClassProperty` -> `unitClassDomain`, `unitModifierProperty` -> `unitModifierDomain`, `unitProperty` -> `unitDomain`, `valueClassProperty` -> `valueClassDomain`; `isInheritedProperty` is replaced by `annotationProperty`.
- `rooted` takes a value: `rooted=XXX` names the standard-schema node the library node goes under when merged (7.2).
- A tabular file whose first column is not `onset` may not contain `Onset`, `Offset` or `Inset` (3.2.10.1).
- `Delay` and `Duration` must each be in a top-level group with exactly one inner group, and may share it only with each other (TEMPORAL_TAG_ERROR a, b, d, l, m; TAG_GROUP_ERROR c).
- Definitions are barred from any sidecar entry that contains anything other than definitions (DEFINITION_INVALID k).
- Curly braces may not appear in the `HED` column, may not be nested, and may not substitute for a placeholder (3.2.9.3, SIDECAR_BRACES_INVALID d).
- Units are case-insensitive except unit symbols and unit modifiers (3.1.2).
- Schema versions earlier than `8.0.0` are no longer supported by validators.
- The schema attributes `required` and `recommended` are removed in schema `8.3.0`.

## New rules and features

### Character sets

- New 2.2 Character sets and restrictions: named classes (`ascii`, `nonascii`, `printable`, `text`, `name`, ...) and named single characters such as `comma` and `dollar`. UTF-8 is allowed from schema `8.3.0`. Node names and tag extensions use `name` characters; unit class and value class names too.

### Library schemas

- Lazy partnering (7.3.6, introduced with schema `8.3.0`): libraries listed without a prefix form one merge group, and libraries sharing a prefix form another; all must have the same standard partner, group prefixes must be unique, and violations are SCHEMA_LOAD_FAILED.
- New examples of unmerged and merged rooted nodes; the examples use TESTLIB `2.0.0` instead of SCORE `1.1.0`.

### Schema formats and attributes (Appendix A)

- The schema attribute table has Domain and Range columns, with subsections A.1.4.1 onwards.
- New attributes `deprecatedFrom`, `hedId`, `inLibrary`, `reserved`, `rooted`; new properties `annotationProperty`, `numericRange`, `stringRange`, `tagRange`, `unitClassRange`, `unitRange`, `valueClassRange`.
- Deprecation (A.1.4.4 `deprecatedFrom`): the value must be an earlier released version; a deprecated tag may not be a `suggestedTag` or `relatedTag`; children of a deprecated tag must also be deprecated or moved. Use of a deprecated element is the ELEMENT_DEPRECATED warning.
- Value classes: new `IRIClass`; `textClass` is `printable` or `nonascii` without curly braces; `nameClass` adds `blank`, `period` and `nonascii`; `dateTimeClass` gains a BIDS regular expression. New unit class `temperatureUnits`.
- The MediaWiki header table adds `withStandard` and `unmerged`.

### Ontology

- New Chapter 8, The HED ontology: annotator and ontologist views and the HED information space (8.1); the schema-to-OWL mapping (8.2); global identifiers `HED_xxxxxxx`, their ranges, and their IRIs (8.3).

### Tabular files

- New 3.2.10.1 Tabular types: a file whose first column is `onset` is a timeline. 6.3.1 adds a table of BIDS tabular file types; HED is not supported in BIDS timeseries files (6.3.2).

## Error codes (Appendix B)

### Added

- ELEMENT_DEPRECATED (warning), SCHEMA_LOAD_FAILED, SCHEMA_ATTRIBUTE_VALUE_INVALID, SCHEMA_DEPRECATION_ERROR; TEMPORAL_TAG_ERROR and TAG_NAMESPACE_PREFIX_INVALID by renaming.

### Removed

- ONSET_OFFSET_INSET_ERROR and TAG_PREFIX_INVALID (renamed).

### Changed reasons

- CHARACTER_INVALID a (a tag extension contains a non-`name` character, replacing "contains a UTF-8 character"); SIDECAR_BRACES_INVALID d; DEFINITION_INVALID k; SCHEMA_ATTRIBUTE_INVALID c; SCHEMA_CHARACTER_INVALID a-d; TEMPORAL_TAG_ERROR k-m; WIKI_DELIMITERS_INVALID d; WIKI_SEPARATOR_INVALID a, b.

## Clarifications

- The terms of Chapter 2 are under 2.1 Definitions; "Def-expand-group" is written "`Def-expand` group"; the sections of 5.3 and 6.3 are renumbered.

## Document and repository

- `HedResources.md` and `UnderDiscussion.md` were removed. Spelling (codespell) and link (lychee) checks were added to CI. The repository adds the `8.3.0` schema files, the JSON test files for the new codes, and `hedspec/HEDSpecification_3_3_0.pdf`.

# Release 3.2.0 May 12, 2023

Specification 3.2.0 introduces the `Inset` tag for intermediate points of events of temporal extent, partnered library schemas (merged and unmerged, with the `withStandard` and `unmerged` header attributes and the `rooted` and `inLibrary` attributes), and curly-brace column references in sidecars.

## Upgrade notes for implementers

- Error codes renamed or merged: ONSET_OFFSET_ERROR -> ONSET_OFFSET_INSET_ERROR; LIBRARY_NAME_INVALID -> SCHEMA_LIBRARY_INVALID (a).
- DEFINITION_INVALID gains a new (e), definitions may not use curly braces, so the old e-j are now f-k.
- CHARACTER_INVALID (b) now means curly braces in a HED string that is not in a sidecar. Its old meaning, a value not allowed by its value class, duplicated VALUE_INVALID (b), which remains.

## New rules and features

### Temporal annotation

- `Inset` (3.2.8.3, 5.3.2) marks an intermediate point of an ongoing event: it is anchored by the `Def` or `Def-expand` of an ongoing `Onset`, takes at most one additional tag group, and a `Def/xxx/#` value must match the `Onset`'s. `Def-expand` groups may also anchor `Onset` and `Offset` (5.3.1).

### Sidecars

- New 3.2.9.3 Sidecar curly braces: the name in braces is `HED` or a HED-annotated column; the column's annotation replaces the braces; when the value is `n/a` the reference and its extra parentheses and commas are removed; a column may not both be referenced and use braces itself; no braces inside `Definition`.

### Library schemas

- New 7.2 Partnered schemas: merged and unmerged files and their names (`HED_score_1.1.0_unmerged.mediawiki`); an unmerged file has `unmerged="true"` in its header, only the auxiliary sections it extends, `rooted` nodes at the top level, and no `inLibrary`; a merged library's nodes carry `inLibrary`. A partnered library's terms must not overlap the standard schema. 7.3 separates general, standalone and partnered design rules; 7.3.4 covers schema namespaces.

## Error codes (Appendix B)

### Added

- SIDECAR_BRACES_INVALID (a-c); SCHEMA_LIBRARY_INVALID (a-h: library name, `withStandard` without `library`, invalid `withStandard` version, `rooted` outside an unmerged partnered library, `rooted` node not at the top level or not in the partner, `inLibrary` in an unmerged schema, unmerged schema duplicating the partner's auxiliary items); ONSET_OFFSET_INSET_ERROR by renaming.

### Removed

- ONSET_OFFSET_ERROR (renamed), LIBRARY_NAME_INVALID (now SCHEMA_LIBRARY_INVALID a).

### Changed reasons

- ONSET_OFFSET_INSET_ERROR i (same anchor at the same time for any of `Onset`, `Inset`, `Offset`), j (`Inset` without the anchor of an ongoing `Onset`), k (more than one additional group); DEFINITION_INVALID e; CHARACTER_INVALID b.

## Document and repository

- The repository adds schema `8.2.0` (`hedxml/HED8.2.0.xml`, `hedwiki/HED8.2.0.mediawiki`), `hedspec/HEDSpecification_3_2_0.pdf`, and test files for the new codes; the README gains the Zenodo DOI.

# Release 3.1.1 April 15, 2023

A patch release. The JSON validator tests moved from the documentation source (`docs/source/_static/data/error_tests/`) to `tests/json_tests/`, and the documentation configuration was fixed so the site built correctly on ReadTheDocs. The only change to the specification text is a new error reason, TAG_EXTENSION_INVALID (c): a tag has an extension where none is allowed.

# Release 3.1.0 April 5, 2023

Specification 3.1.0 reorganizes the document around a new Chapter 3, HED formats, whose section 3.2 states each annotation rule and links it to an Appendix B error code. Every error code lost its `HED_` prefix and got its own linkable section. Although presented as a clarification, the release tightens several rules: definitions must have contents and may appear only in sidecar definition entries, `Def-expand` needs an inner group, `Onset` and `Offset` groups have a fixed form, and units are separated from values by exactly one blank. A set of JSON test files keyed to the error codes was added for the Python and JavaScript validators.

## Upgrade notes for implementers

- A definition must have a non-empty inner group (3.2.8.1, DEFINITION_INVALID b); 3.0.0 allowed an anchor-only definition.
- Definitions may appear only in sidecar entries that hold definitions, or in external definition lists, not in the `HED` column or in column annotations (3.2.9.1, 3.2.10.1, 5.1, DEFINITION_INVALID j); 3.0.0 allowed them anywhere.
- `Def-expand` is written `(Def-expand/xxx, (contents))` with an inner group (5.2.2, DEF_EXPAND_INVALID e, f).
- `Onset` and `Offset` groups (3.2.8.3, ONSET_OFFSET_ERROR c, e, h, i): exactly one `Def` or `Def-expand` anchor; `Onset` may add at most one inner group, and its other tags must be inside it; `Offset` contains only the anchor; the same anchor may not appear twice in one event marker.
- Units are separated from values by a single blank, prefix or suffix (VALUE_INVALID d); 3.0.0 said at least one blank.
- A placeholder with no `valueClass` is treated as `textClass` (3.0.0: `nameClass`).
- Definition names and values substituted for `#` may be schema node names.
- Sidecars (3.2.9.1): no annotation for `n/a`, and `"HED"` only as a second-level key (SIDECAR_INVALID).
- Tags are case-insensitive except units, which keep their case, and unit modifiers, which are case-sensitive (3.2.3).
- Library prefixes must be alphabetic (3.0.0: alphanumeric); an invalid prefix in the version specification is a schema loading error; at most one schema in the version list may be unprefixed (Chapter 7).
- Error codes renamed (all lost the `HED_` prefix): HED_DEF_UNMATCHED and HED_DEF_VALUE_INVALID -> DEF_INVALID; HED_LIBRARY_UNMATCHED -> TAG_PREFIX_INVALID; HED_TAG_REPEATED -> TAG_EXPRESSION_REPEATED; HED_UNITS_DEFAULT_USED -> UNITS_MISSING; HED_SCHEMA_REQUIRED_SECTION_MISSING -> SCHEMA_SECTION_MISSING.

## New rules and features

- The 5.3 table places `Duration`, `Delay`, `Inset` and `Event-context` in top-level groups and gives the forms `(Duration/x, (group))` and `(Delay/x, (group))`, noted as not fully supported until schema `8.2.0`.
- Tools must state whether they support temporal scope and the expansion of `Delay` and `Duration` (6.2).
- A library schema should not duplicate tags of the standard schema (3.0.0 allowed identical terms), and tools must handle several schemas, including a prefixed standard schema (`["st:8.1.0", "score_1.0.0"]`, 6.3.4).

## Error codes (Appendix B)

- Every code has its own section with lettered reasons, so validators can link to it.
- Added: SIDECAR_INVALID; TAG_EXTENSION_INVALID (split from HED_TAG_INVALID); LIBRARY_NAME_INVALID.
- Removed: HED_VERSION_WARNING, HED_SCHEMA_NODE_NAME_INVALID, HED_SCHEMA_LOAD_FAILED.

## Schema formats (Appendix A)

- Reorganized into A.1 auxiliary sections, A.2 MediaWiki and A.3 XML, each with prologue and epilogue subsections.
- `conversionFactor` (added in schema `8.1.0`) and `unitProperty` are listed; `nameClass` is alphanumeric plus `-` and `_`; commas and single quotes are allowed in the prologue, epilogue and descriptions; `allowedCharacter` group names `letters`, `blank`, `digits`, `alphanumeric`.
- Official schemas come from the hed-schemas repository.

## Clarifications

- New 3.1 rules for schemas: section order, header and library names, characters of the prologue and epilogue, the is-a requirement and unique node names. New 3.2.5 lists five requirements for tag extensions, 3.2.7 covers tag groups, empty groups and repeated expressions, and 3.2.10 covers row assembly and the `required` and `unique` checks.
- The temporal scope of an event includes its start sample and excludes its end sample (Chapter 2).
- Chapter 1: HED-1G is versions < `4.0.0` and HED-2G is `4.0.0` to `7.x.x`.

## Document and repository

- Chapters renamed: `03_Schema` -> `03_HED_formats`, `06_Infrastructure` -> `06_Infrastructure_and_tools`, `07_Library_schema` -> `07_Library_schemas`; the old 6.3 Levels of validation was folded into 3.2.9 and 3.2.10.
- 27 JSON test files were added under `docs/source/_static/data/error_tests/`.
- The prerelease `8.2.0` schema files and `HEDSchemaRevisions.md` were removed; `hedspec/HEDSpecification_3_1_0.pdf` was added.

# Release 3.0.0 October 27, 2022

The first separately versioned HED specification. In October 2022 the versions of the HED specification and of the HED schemas were separated: the specification starts at 3.0.0 for HED-3G and applies to standard schema versions >= `8.0.0`, and the official home of the standard schemas became the hed-schemas repository. The text continues the specification that accompanied schema `8.0.0`.

## Contents

- Chapters: 1 Introduction, 2 Terminology, 3 HED schemas (MediaWiki and XML formats, rules for names, tags and placeholders), 4 Basic annotation, 5 Advanced annotation (definitions, temporal scope with `Onset`, `Offset`, `Duration` and `Delay`, event context, experimental design), 6 Infrastructure (short and long forms, BIDS event files and sidecars, levels of validation), 7 Library schemas, Appendix A Schema format, Appendix B Error codes.
- Library schemas: a library name is alphabetic and uses semantic versioning, and a library should include the auxiliary classes of the standard schema.
- Error codes carry the `HED_` prefix (HED_CHARACTER_INVALID, HED_DEF_UNMATCHED, HED_ONSET_OFFSET_ERROR, ...).

## Document and repository

- Added `hedspec/HEDSpecification_3_0_0.pdf`. Copies of the standard schemas remained in `hedxml/` and `hedwiki/`, with the prerelease `8.2.0` files under `prerelease/`.
