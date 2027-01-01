# 3. HED formats

A **HED schema** is a formal specification of a standardized HED vocabulary including its properties and constraints.

Each HED schema vocabulary is organized hierarchically so that similar concepts and terms appear close to one another in the hierarchy.

The individual vocabulary terms (the HED schema nodes or HED tags) MUST satisfy an "is-a" relationship with their parent nodes in the schema. That is, if node *A* is an ancestor of node *B* in the schema, then *B* is a type of *A*. This relationship is fundamental to HED and permits search generality. Searches for *A* are able to also return instances of *B*.

A **HED annotation** is a string consisting of comma-separated (and possibly parenthesized) terms from a HED schema. HED annotations provide a standardized language for describing virtually anything. HED's primary application is to describe what happens during an experiment (the experimental events). HED annotations MUST be associated with one or more specific HED schema versions.

This chapter describes the requirements and formats for HED schemas and HED annotations. Additional details about HED schema formats can be found in appendix [A. Schema format details](./Appendix_A.md). [7. Library schemas](./07_Library_schemas.md#7-library-schemas) discusses the additional requirements and restrictions on library schemas. [B.2. Schema validation errors](./Appendix_B.md#b2-schema-validation-errors) describes the schema errors.

The HED ecosystem supports a standard schema and additional discipline-specific library schemas. (See the [expandable schema viewer](https://www.hedtags.org/hed-schema-browser) to explore existing schemas.) Releases of the HED standard schema are stored in the [standard_schema/hedxml](https://github.com/hed-standard/hed-schemas/tree/main/standard_schema/hedxml) directory of the [hed-standard/hed-schemas](https://github.com/hed-standard/hed-schemas) GitHub repository. Releases of HED library schemas are stored in a subdirectory of [library_schemas](https://github.com/hed-standard/hed-schemas/tree/main/library_schemas) in the [hed-standard/hed-schemas](https://github.com/hed-standard/hed-schemas) GitHub repository.

Additional examples of HED annotations can be found in [4. Basic event annotation](./04_Basic_annotation.md) and [5. Advanced annotation](./05_Advanced_annotation.md). The [Making HED meaningful](https://www.hedtags.org/hed-resources/HedAnnotationSemantics.html) tutorial explains the semantics of HED and rules for making meaningful, standardized, and complete annotations. [B.1. HED validation errors](./Appendix_B.md#b1-hed-validation-errors) gives a complete list of HED annotation validation errors.

## 3.1. Schema rules

### 3.1.1. Version specification

A HED standard schema version is a string representing a valid [semantic version](https://semver.org/) (e.g., `8.5.0` specifies standard schema version `8.5.0`). HED library schemas have their semantic version appended to `"XXX_"`. Here `"XXX"` is the name of the library (e.g., `lang_1.2.0` represents version `1.2.0` of the HED LANG library schema). The library name in a version specification is case-insensitive: `Lang_1.2.0` and `lang_1.2.0` specify the same schema. A standard schema version earlier than `8.0.0` is not supported and will not be loaded by current tools. A version specification MUST name at least one schema. A tool MUST NOT choose a schema version when none is given. A tool MAY also accept a version specification as a single string in which the entries are separated by commas (`8.4.0, score_2.1.0`); spaces around an entry of such a string are ignored. An entry MUST NOT be empty, and a version MUST be written exactly as a semantic version, with no prefix such as `v` and no spaces.

#### 3.1.1.1. Namespaces

Namespaces are the mechanism HED uses to allow HED annotations to use HED tags from possibly conflicting schemas in the same annotation. Namespaces are declared in a HED version specification by preceding the HED version with a **namespace prefix**: a user chosen name followed by a colon (`:`). A version that is not preceded by a namespace prefix is said to be in the **default namespace**.

```{admonition} **Example:** A version specification and annotation using tags from a schema in the ts namespace.

**Version specification:** `['ts:8.5.0']`

**Annotation:** `ts:Sensory-event, ts:Visual-presentation, (ts:Green, ts:Triangle)`

Here `ts` is the namespace name and `ts:` is the namespace prefix. Every tag drawn from standard schema `8.5.0` carries the prefix. The annotation `Sensory-event` without the prefix would be invalid, because no schema of this version specification is in the default namespace.
```

```{admonition} Rules for namespace names and prefixes.
---
class: tip
---
1. A namespace name MUST consist of one or more ASCII letters (`A`-`Z`, `a`-`z`) and nothing else, so `v2` and `my_lib` are not namespace names.
2. Namespace names are case-insensitive: `ts`, `TS`, and `Ts` are the same namespace. This holds both among the entries of a version specification and between a version specification and the tags of an annotation, so `['ts:8.5.0', 'TS:lang_1.2.0']` lists two schemas in one namespace, and `ts:Red` and `TS:Red` are the same tag.
3. If a schema version specification has a namespace prefix, every tag drawn from that specified schema MUST appear in an annotation with that prefix prepended.
```

#### 3.1.1.2. Partnering

HED library schemas are of two types: **partnered** and **unpartnered**. A partnered library schema is designed to be used with a specific version of the HED standard schema, its standard schema partner, to form a single unified vocabulary. The `withStandard` attribute in the header of a partnered library schema gives the version of its partner. A library schema whose header has no `withStandard` attribute is unpartnered. All current versions of the supported HED library schemas are partnered.

```{admonition} **Example:** The header of a partnered library schema in XML format.

**Header:** `<HED version="2.2.0" library="score" withStandard="8.5.0">`

Version `2.2.0` of the score library schema is partnered with standard schema version `8.5.0`.
```

```{admonition} Rules for partnered and unpartnered library schemas.
---
class: tip
---
1. The value of `withStandard` MUST be a standard schema version >= `8.2.0`, the first version with the attributes that partnering uses. A library schema whose `withStandard` value is not a semantic version does not load. A library schema whose partner is earlier than `8.2.0` loads and merges, but it is not a compliant schema. A library schema under development MAY be partnered with a prerelease standard schema: it loads and merges, and schema compliance checking reports a warning.
2. An unpartnered library schema MUST be completely self-contained.
```

New library schemas SHOULD be partnered except in unusual circumstances; current tools do not fully support the development of unpartnered library schemas.

#### 3.1.1.3. Unmerged loading

A partnered library schema can be saved in two equivalent forms: **merged** or **unmerged**. A merged library schema holds the library together with all the [schema items](./02_Terminology.md#schema-item) present in its standard schema partner as a single vocabulary. Because merged schema files are very large, library schemas are also saved in an unmerged file format that holds only the library's own schema items and contains the `unmerged` attribute in the header information. This allows tools to cache frequently used schemas in unmerged form and create the merged vocabulary trees on the fly.

The official merged versions of the library schemas, as given in the [hed-standard/hed-schemas](https://github.com/hed-standard/hed-schemas) GitHub repository, are definitive. The rules presented in this section assure that the loading of an unmerged library schema produces the same internal representation as loading a merged library schema.

In a merged schema, all of the schema items that belong to the library carry the `inLibrary` attribute with the library name as a value. Schema items that came from the standard schema partner do not have `inLibrary`. An unmerged schema contains no `inLibrary` attributes. Both merged and unmerged versions of the released HED library schemas are available in the [hed-standard/hed-schemas](https://github.com/hed-standard/hed-schemas) GitHub repository.

```{admonition} **Example:** The headers of the merged and unmerged forms of a partnered library schema in XML format.

**Merged:** `<HED version="2.2.0" library="score" withStandard="8.5.0">`

**Unmerged:** `<HED version="2.2.0" library="score" withStandard="8.5.0" unmerged="True">`

Both merged and unmerged formats hold version `2.2.0` of the score library schema. The merged format also contains the schema items of standard schema `8.5.0`. A tool that loads the unmerged format MUST also load standard schema `8.5.0` so that the implementation behaves as though the merged format has been loaded.
```

It is important to distinguish between the process of **schema loading** and **schema compliance checking**. The rules for loading are as lenient as possible without resulting in ambiguity or problems with downstream processing of HED annotations. Schema compliance checking is a schema validation step that officially released schemas undergo to assure that the released schemas are as clean and uniform as possible. Many of the officially released schemas are not compliant under the current rules, but validators SHOULD still load all of them.

```{admonition} Rules for loading merged and unmerged library schemas.
---
class: tip
---
1. The value of the `unmerged` attribute is case-insensitive (`true` and `True` are equivalent).
2. An unmerged library schema MUST NOT have a schema element or a schema attribute with the same name as one in its standard schema partner. The exception is a unit class that is named only to add new units.
3. Schema loaders MUST load the standard schema partner when loading an unmerged partnered library schema.
4. Schema loaders MUST combine the schema elements, schema attributes, schema properties, and extra section information of the library and standard partner in a unified schema.
5. Tools that only validate HED annotations MAY discard the extra section information after checking it for conflicts (see [3.1.1.5. Combining schemas](#3115-combining-schemas)).
6. Schema loaders MUST distinguish between library and standard schema items by adding the `inLibrary` attribute to the library's schema items in the internal merged representation.
7. The `inLibrary` attribute's value MUST be the library name of the library from which the item was drawn. This name MUST be lowercase. A schema whose library name is not lowercase still loads, but it is not compliant.
8. A merged library schema MUST hold every schema item of its standard schema partner, and its items that do not have the `inLibrary` attribute MUST be the same as those of the partner. A merged library schema that leaves out or changes an item of its partner still loads, but it is not compliant.
9. Schema loaders MUST distinguish items in the extra sections by key: `source` in Sources, `prefix` in Prefixes, and `prefix` together with `id` in External annotations.
10. Extra section keys are case-insensitive, both in the extra section items themselves and in references to them elsewhere in the schema.
11. A key MUST NOT appear more than once among the extra section items of a standard schema, or among a library schema's own extra section items. A schema that breaks this rule still loads, but it is not compliant. A library schema that repeats a key of its standard schema partner with the same contents also loads but is not compliant; with different contents it does not load (see [3.1.1.5. Combining schemas](#3115-combining-schemas)).

```

#### 3.1.1.4. Namespace groups

The schemas that a version specification lists in the same namespace form a **namespace group**. The schemas of a namespace group are combined into a single vocabulary, so a user can build a vocabulary from several compatible library schemas. Schemas that are not compatible can still be used in the same annotation if they are placed in different namespaces. Namespace groups are defined by the version specification, not by the schemas themselves.

```{admonition} **Example:** A version specification with two namespace groups.

**Version specification:** `['lang_1.1.0', 'score_2.1.0', 'bc:mouse_1.0.0']`

**Annotation:** `Vietnamese, Manual-eye-opening, bc:Groom`

The default namespace group holds the LANG and SCORE library schemas, both partnered with standard schema `8.4.0`. Their tags, such as `Vietnamese` from LANG and `Manual-eye-opening` from SCORE, are written without a prefix. The `bc` namespace group holds the MOUSE library schema, which is partnered with standard schema `8.5.0`. Its tags, such as `bc:Groom`, are written with the prefix.
```

```{admonition} **Example:** Library schemas that cannot be in the same namespace group.

**Fails to load:** `['lang_1.1.0', 'score_2.2.0']`

**Loads:** `['lang_1.1.0', 'sc:score_2.2.0']`

Version `1.1.0` of lang is partnered with standard schema `8.4.0`, but version `2.2.0` of score is partnered with standard schema `8.5.0`. Giving score its own namespace puts the two library schemas in different namespace groups.
```

```{admonition} Rules for namespace groups.
---
class: tip
---
1. A namespace group MUST NOT contain the same schema more than once, whether in the same or in different versions. All versions of the standard schema count as the same schema.
2. All partnered library schemas in a namespace group MUST have the same standard schema partner, called the **group partner**.
3. A standard schema listed with partnered library schemas MUST be the group partner. Listing it is optional and has no effect.
4. An unpartnered library schema MUST be the only schema in its namespace group.
5. Each namespace group is loaded independently. Different namespace groups MAY have different group partners.
6. The order in which schemas are listed MUST NOT affect whether a namespace group loads. It can affect which conflict is found first and which capitalization of a shared name or key is kept.
7. The schemas in a namespace group MUST be compatible (see [3.1.1.5. Combining schemas](#3115-combining-schemas)).
```

#### 3.1.1.5. Combining schemas

The partnered library schemas of a namespace group are combined with their group partner into a single vocabulary. A **shared item** is a schema item that belongs to more than one library schema of the namespace group. Schema elements and schema attributes are matched by name, as stated in [3.1.3. Schema naming rules](#313-schema-naming-rules), and extra section items are matched by key, as stated in [3.1.1.3. Unmerged loading](#3113-unmerged-loading). Library schemas are **compatible** if they satisfy rules 1 through 6 below.

Loading does not check whether each schema is compliant. An error that concerns a single schema, such as a duplicate node or a schema attribute that is used but not defined, does not prevent the schema from loading; it is reported only when that schema is validated. A version specification fails to load (SCHEMA_LOAD_FAILED) only when a schema cannot be found or parsed, when a schema file does not have a required section or a valid version in its header (see [3.1.2. Schema layout](#312-schema-layout)), when an unmerged library schema reuses a name of its standard schema partner (rule 2 of [3.1.1.3. Unmerged loading](#3113-unmerged-loading), with its exception for a unit class), or when the specification breaks a rule of [3.1.1. Version specification](#311-version-specification) that concerns versions, namespaces, namespace groups, or compatibility.

```{admonition} **Example:** Compatible library schemas.

**Loads:** `['score_2.2.0', 'lang_1.2.0']`

Both library schemas are partnered with standard schema `8.5.0`, and they have no shared items. The combined vocabulary holds the standard schema, the SCORE tags, and the LANG tags.

See [7.3.6. Lazy partnering](./07_Library_schemas.md#736-lazy-partnering) for more examples, including library schemas that are not compatible.
```

```{admonition} Rules for combining schemas.
---
class: tip
---
1. A shared schema element MUST have the same attribute values, the same description, and the same ancestor path in each library schema. The ancestor path of a unit is its unit class.
2. A shared schema attribute MUST have the same attribute values, the same description, and the same schema properties in each library schema.
3. A shared tag with a `#` child in one library schema MUST have a `#` child, and no other children, in every library schema that has the tag. The `#` children of a shared tag MUST have the same attribute values and the same description in all schemas.
4. A shared tag without a `#` child MAY have different child tags in different schemas. Any of these child tags that are themselves shared MUST also follow these rules.
5. A shared unit class MAY have different units.
6. Extra section items with the same key MUST have the same contents, whether they are in two library schemas or in a library schema and its standard schema partner.
7. The `inLibrary` and `hedId` attributes MUST NOT be compared when determining whether library schemas are compatible, because they necessarily differ between libraries.
8. Differences in the capitalization of case-insensitive names and extra section keys, in the prologue, and in the epilogue are not conflicts.
9. A shared item is kept once, with one `inLibrary` value for each library that contributes it.
10. A name or extra section key that is in the standard schema partner has the partner's capitalization. Any other shared name or key has the capitalization of the first library schema listed that contributes it.
11. A tag whose parent comes from another schema is placed under that parent, even if the two schemas capitalize the parent differently.
```

#### 3.1.1.6. Version updates

HED schemas use semantic versioning, in which a version has the form *major.minor.patch*. The level of a version change tells annotators whether their annotations are affected. A tag that is in version *X.Y.Z* of a schema is still a tag, with the same short form, in every later version with the same major version *X*, so a dataset annotated with short-form tags does not have to be retagged after a minor or patch change. Values, units, tag extensions, and the way a tag may be used MAY become invalid in a minor or patch change.

**Note:** Schemas released before these rules were adopted do not necessarily follow them.

The following table gives the level of each type of change:

| What changes | Semantic version change |
| -- | -- |
| Tag | <ul><li>**Major:** Removed, renamed, or changed in meaning</li><li>**Minor:** Added, or moved with the same meaning</li></ul> |
| `#` child of a tag | <ul><li>**Major:** Removed</li><li>**Minor:** Added</li></ul> |
| Schema attribute value | <ul><li>**Minor:** Changed, for any attribute not listed under Patch</li><li>**Patch:** Changed, for `suggestedTag` or `relatedTag`</li></ul> |
| Unit | <ul><li>**Major:** Removed</li><li>**Minor:** Added</li><li>**Patch:** Listing removed, but the unit is still derivable</li></ul> |
| Unit class, unit modifier, value class, schema attribute, or schema property | <ul><li>**Major:** Removed while in use</li><li>**Minor:** Added, or removed when not in use</li></ul> |
| Schema properties of a schema attribute | <ul><li>**Minor:** Changed</li></ul> |
| Any schema element or schema attribute | <ul><li>**Minor:** Deprecated</li></ul> |
| Extra section item | <ul><li>**Patch:** Added, changed, or removed</li></ul> |
| Prologue or epilogue | <ul><li>**Patch:** Changed</li></ul> |
| Description or file syntax | <ul><li>**Patch:** Revised or corrected</li></ul> |
| Standard schema partner | <ul><li>**Major:** Changed to a new major version</li><li>**Minor:** Changed to a new minor or patch version</li></ul> |
| HED functionality | <ul><li>**Major:** Major addition</li></ul> |

```{admonition} **Example:** The version change from standard schema 8.4.0 to 8.5.0.

Version `8.5.0` adds tags such as `Catch-trial`, moves `Line-noise-artifact` under the new tag `Electrical-artifact`, and adds unit classes such as `chargeUnits`. These are minor changes.

It also removes the listing of the unit `uV`. This is only a patch change, because `uV` is still derived from the unit `V` and the SI unit modifier `u`, and so remains valid in annotations.

The largest of these changes is minor, so the minor version increases.
```

```{admonition} Rules for version updates.
---
class: tip
---
1. The level of a version change MUST be at least the level of the largest change made to the schema.
2. A tag MUST NOT be removed from a schema or renamed without a change of major version.
3. A unit class or value class is in use if a `#` placeholder of the schema names it or uses it implicitly: a placeholder without a `valueClass` attribute uses `textClass` (see [3.1.2.6. Value classes](#3126-value-classes)), and a placeholder with `unitClass=anyUnits` uses every unit class of the schema (see [3.1.2.4. Unit classes and units](#3124-unit-classes-and-units)). A unit modifier is in use if it can modify a unit of the schema, a schema attribute if it is assigned in the schema, and a schema property if a schema attribute has it.
4. The units of a unit class that is not in use MAY be removed together with the unit class.
5. A schema element or schema attribute that becomes out of date SHOULD be deprecated by giving it the `deprecatedFrom` attribute (see [A.1.4.5. deprecatedFrom](./Appendix_A.md#a145-deprecatedfrom)). Its description SHOULD suggest a replacement.
```

A deprecated schema element or schema attribute stays in the schema. A schema that breaks one of the following rules has the error [SCHEMA_DEPRECATION_ERROR](./Appendix_B.md#schema_deprecation_error).

```{admonition} Rules for deprecation.
---
class: tip
---
1. The value of `deprecatedFrom` MUST be a released schema version earlier than the version of the schema.
2. A child of a deprecated tag, whether a tag or the `#` placeholder, MUST be deprecated.
3. Every unit of a deprecated unit class MUST be deprecated. A deprecated unit MAY stay in a unit class that is not deprecated (`$` in `currencyUnits`, `degree Celsius` in `temperatureUnits` in HED `8.5.0`).
4. A non-deprecated tag MUST NOT name a deprecated tag in its `suggestedTag` or `relatedTag` attribute.
5. A deprecated schema attribute MUST NOT be used on a non-deprecated schema element.
6. A non-deprecated `#` placeholder MUST NOT name a deprecated unit class or value class in its `unitClass` or `valueClass` attribute.
7. A deprecated unit MUST NOT be the `defaultUnits` of a non-deprecated unit class.
```

### 3.1.2. Schema layout

Schemas can be specified in any of four equivalent formats: MediaWiki, TSV, XML, or JSON. This section gives the rules that hold in every format; appendix [A. Schema format details](./Appendix_A.md) describes each of the four formats. The HED schema [online tools](https://hedtools.org/hed/schemas) provide an easy way for users to validate schemas and convert between formats.

HED schema developers usually use `.mediawiki` format for more convenient editing, display, and viewing on GitHub. However, the stable links provided for tools to access and download the HED schema are to the XML versions. TSV format is sometimes used early in schema development and JSON format is used primarily by AIs. All formats MUST be available and synchronized in the [hed-standard/hed-schemas](https://github.com/hed-standard/hed-schemas) GitHub repository.

The sections of a HED schema are listed below in the order in which they MUST appear in the MediaWiki and XML formats. The JSON format stores the sections under keys and the TSV format in separate files, so order has no meaning there. A schema file MUST have every section, although a section may be empty, and a tool that writes a schema file writes every section.

| Order | Section | Rules |
| -- | -- | -- |
| 1 | Header | [3.1.2.1. The header](#3121-the-header) |
| 2 | Prologue | [3.1.2.2. The prologue](#3122-the-prologue) |
| 3 | Schema | [3.1.2.3. The schema section](#3123-the-schema-section) |
| 4 | Unit classes | [3.1.2.4. Unit classes and units](#3124-unit-classes-and-units) |
| 5 | Unit modifiers | [3.1.2.5. Unit modifiers](#3125-unit-modifiers) |
| 6 | Value classes | [3.1.2.6. Value classes](#3126-value-classes) |
| 7 | Schema attributes | [3.1.2.7. Schema attributes](#3127-schema-attributes) |
| 8 | Schema properties | [3.1.2.8. Schema properties](#3128-schema-properties) |
| 9 | Epilogue | [3.1.2.9. The epilogue](#3129-the-epilogue) |
| 10 | Sources | [3.1.2.10. Sources, prefixes, and external annotations](#31210-sources-prefixes-and-external-annotations) |
| 11 | Prefixes | [3.1.2.10. Sources, prefixes, and external annotations](#31210-sources-prefixes-and-external-annotations) |
| 12 | External annotations | [3.1.2.10. Sources, prefixes, and external annotations](#31210-sources-prefixes-and-external-annotations) |

**Sections required for loading.** A schema file MUST have the following sections in order to load:

- Header, with a valid version (see [3.1.2.1. The header](#3121-the-header))
- Schema
- Unit classes
- Unit modifiers
- Value classes
- Schema attributes
- Schema properties

**Sections required for compliance only.** A schema file that is missing any of the following sections loads, but the schema is not compliant:

- Prologue
- Epilogue
- Sources
- Prefixes
- External annotations

**Section order.** A schema file in the MediaWiki or XML format whose sections are not in the order of the table loads, but the schema is not compliant.

The names and markers that delimit the sections in each format are given in [A.2.1. Overall file layout](./Appendix_A.md#a21-overall-file-layout) (MediaWiki), [A.3.1. XML file layout](./Appendix_A.md#a31-xml-file-layout), [A.4.1. JSON file layout](./Appendix_A.md#a41-json-file-layout), and [A.5.1. TSV file organization](./Appendix_A.md#a51-tsv-file-organization).

The HED tags are defined in the schema section, where the entry for a tag is called a node; the remaining sections specify additional information and behavior.

The name of every schema element other than the `#` placeholder, of every schema attribute, and of every schema property MUST consist of `name` characters (see [2.2 Character sets and restrictions](./02_Terminology.md#22-character-sets-and-restrictions)). The name of a unit or unit modifier MAY also contain the characters that the unit or unit modifier itself declares with the `allowedCharacter` attribute: the unit `m^2` declares `allowedCharacter=caret`. Any other character in such a name is an error. The one exception is the deprecated unit `degree Celsius`, whose name contains a blank (see [3.1.2.4. Unit classes and units](#3124-unit-classes-and-units)).

The name of a unit class, unit modifier, value class, schema attribute, or schema property MUST appear only once in its section, compared as stated in [3.1.3. Schema naming rules](#313-schema-naming-rules). The corresponding rules for node names and unit names are stated in [3.1.2.3. The schema section](#3123-the-schema-section) and [3.1.2.4. Unit classes and units](#3124-unit-classes-and-units).

Each of the schema sections has "schema attributes", which are the attributes that may be assigned to elements in a given section. If a schema attribute is applied improperly to an element in a given section, an error occurs.

See [Appendix A](./Appendix_A.md) for additional details on format.

#### 3.1.2.1. The header

The schema header MUST specify a valid semantic version. A schema file whose header has no version, or a version that is not a semantic version, does not load. The required header formats for MediaWiki, XML, JSON, and TSV are given in [A.2.2. MediaWiki header](./Appendix_A.md#a22-mediawiki-header), [A.3.2. XML header](./Appendix_A.md#a32-xml-header), [A.4.2. JSON header](./Appendix_A.md#a42-json-header), and [A.5.3. TSV structure file](./Appendix_A.md#a53-tsv-structure-file), respectively.

A schema may optionally contain `library`, `withStandard`, and `unmerged` attributes for library schemas. The `unmerged` attribute MUST NOT have the value true in a header that does not also have `withStandard` and `library` values: only a partnered library schema has an unmerged form. A schema's library name or lack thereof is used to locate the schema in the [hed-schemas](https://github.com/hed-standard/hed-schemas) GitHub repository.

The header may optionally contain an XSD namespace specification. An unrecognized header attribute does not prevent the schema from loading and does not affect the validation of annotations with that schema. It is an error in schema validation, and a tool that writes the schema writes the attribute and its value unchanged.

See [A.2.2. MediaWiki header](./Appendix_A.md#a22-mediawiki-header) and [A.3.2. XML header](./Appendix_A.md#a32-xml-header) for more detailed information on the MediaWiki and XML header formats, respectively.

#### 3.1.2.2. The prologue

The prologue SHOULD contain a concise introduction to the schema and its purpose. Together with [the epilogue](#3129-the-epilogue) section, the contents are used by tools to provide information about the schema to the users.

The prologue may contain `text` characters, the comma, or `newline`. Any other character is invalid.

#### 3.1.2.3. The schema section

The schema section contains the actual vocabulary contents of the schema. Each entry in this section is a *node*: it defines one tag or is the `#` placeholder of a tag that takes a value. The location of a node within the section specifies its relationship to the other nodes of the schema.

The node of a tag specifies a name, schema attributes, and an informative description of the tag's meaning. A node name may only contain valid `name` characters (`alphanumeric`, `hyphen`, `underscore`, and `nonascii`; see [2.2 Character sets and restrictions](./02_Terminology.md#22-character-sets-and-restrictions)).

This also applies to tag extensions. Substitutions for the `#` placeholder that have value classes are governed by the rules of that value class.

The name of each node MUST be unique in the schema, without regard to case: two names that differ only in capitalization are the same name (see [3.2.3. Tag case-sensitivity](#323-tag-case-sensitivity)).

A node that has a `#` child MUST NOT have any other child, and a `#` node has no children.

#### 3.1.2.4. Unit classes and units

A unit class is an attribute of a `#` schema placeholder node. A placeholder MUST NOT have more than one unit class; a `unitClass` attribute listing several unit classes is an error. A placeholder with a unit class MUST have `valueClass=numericClass` as its only value class, because a value with units is a number to be converted; a unit class on a placeholder with any other value class, with several value classes, or with none, is likewise an error. A schema MAY define the pseudo unit class `anyUnits`, which lists no units and has no `defaultUnits`; a placeholder with `unitClass=anyUnits` accepts a unit from any unit class of the schema, listed or derived, and, when that unit has a `conversionFactor`, its value converts to the default units of the class that unit belongs to; otherwise conversion is undefined, as for any unit without a factor. A value on such a placeholder MAY be written without a unit: it is then valid as a plain number with no default unit and no conversion; unlike `Delay` and `Duration`, whose bare numbers are in the default unit `s`, it has no default unit. When a unit string resolves in more than one unit class, the class that lists it outright wins over a class that only derives it (`dB` is the decibel of `intensityUnits`, not `d` + `B` of `memorySizeUnits`); a string that two classes derive and none lists is a schema error ([SCHEMA_DUPLICATE_NODE](./Appendix_B.md#schema_duplicate_node) c), and `anyUnits` with units or `defaultUnits` is a schema error ([SCHEMA_ATTRIBUTE_INVALID](./Appendix_B.md#schema_attribute_invalid) d). The unit class definition section specifies the allowed unit classes for the schema as well as the associated units that can be used with tags that take values.

Only the singular version of each unit name is explicitly specified, but the corresponding plurals are also allowed. No plural is derived by a rule: the plural of a unit name is the one that the unit plurals file [`unit_plurals.json`](https://github.com/hed-standard/hed-specification/blob/main/docs/source/_static/unit_plurals.json) lists for it (`seconds` for `second`, `feet` for `foot`, `inches` for `inch`, `degrees-Celsius` for `degree-Celsius`; `hertz` is its own plural). The plurals are shown as a table in [A.1.1. Unit classes and units](./Appendix_A.md#a11-unit-classes-and-units), and the file is described in [A.8. Unit plurals file](./Appendix_A.md#a8-unit-plurals-file). A unit name that the file does not list has no plural, and no other plural is valid (`foots` and `inchs` are invalid). Only unit names may be pluralized; unit symbols never are (`mss` and `Hzs` are invalid). A unit name that takes an SI unit modifier takes it in the plural too, as the modifier followed by the listed plural (`milliseconds`, `kilohertz`).

Units may be in one of four forms as designated by their unit type attributes:

| Unit type | Unit type attributes |
| -- | -- |
| SI unit | only `SIUnit` |
| SI unit symbol | both `SIUnit` and `unitSymbol` |
| unit that is not an SI unit | no unit type attribute |
| symbol that is not an SI unit | only `unitSymbol` |

Units appear after the value in annotations. The `unitPrefix` attribute once marked a unit that was written before its value. The attribute and the only unit that carries it, `$`, are deprecated and will be removed in a future major version, and the attribute has no effect on validation: a unit with `unitPrefix` is written after its value like any other unit. Currency values are written with the unit name, as in `5 dollars`.

If the `SIUnit`, `unitSymbol`, or `unitPrefix` attribute appears in a section other than the unit class definition section of the schema, an error occurs. See appendix [A.1.1. Unit classes and units](./Appendix_A.md#a11-unit-classes-and-units) for additional details and a listing.

**Unit names and unit symbols are case-sensitive and MUST NOT contain blanks. A unit in an annotation MUST be a unit listed in the schema, the plural of a listed unit name, or a form derived from a listed unit that has the `SIUnit` attribute, or from the plural of such a unit name, by prepending an SI unit modifier (for a compound unit, one modifier per component; see [3.1.2.5. Unit modifiers](#3125-unit-modifiers)), with the case of the unit and of the modifier exactly as listed. `Feet`, `Milliseconds`, and `MS` are invalid.** The deprecated unit `degree Celsius`, listed since before this rule, is the one legacy exception: its name contains a blank. It MAY still be written in an annotation, where the unit is everything after the first blank: `Temperature/3 degree Celsius` is valid with a deprecation warning. Unit class names MUST contain only valid `name` characters. Any other character is invalid.

A unit class MUST NOT list a unit that can be formed by applying an SI unit modifier to another unit of the same class that has the `SIUnit` attribute; such a unit is derived, not listed. For example, `uV` is `u` + `V` and is not listed once `V` has `SIUnit`. A violation is an error. A unit name MUST appear at most once in a schema, compared exactly as written, whether in one unit class or in two; a violation is an error. Units whose names differ only in case are different units, and a schema MAY list both (`volt` and `Volt`), in one unit class or in two. See appendix [A.1.1. Unit classes and units](./Appendix_A.md#a11-unit-classes-and-units) for the units of HED `8.5.0`.

#### 3.1.2.5. Unit modifiers

The unit modifier definition section lists the SI unit multiples and submultiples that are allowed to be prepended to units that have the `SIUnit` schema attribute.

Unit modifiers can only be used with SI units and SI unit symbols. SI unit modifiers used with ordinary SI units have the `SIUnitModifier` attribute, while unit modifiers used with SI unit symbols have the `SIUnitSymbolModifier` attribute.

A **compound unit** is a unit whose name contains `-per-` or a `^` exponent, such as `m-per-s`, `m-per-s^2`, `m^2`, `m^3`, and `mol-per-L`. Its components are unit symbols, and a compound unit that has the `SIUnit` attribute takes one SI unit symbol modifier on each component independently, never on the string as a whole. The grammar is:

```text
unit      := component ("-per-" component)*
component := [modifier] base ["^" digits]
```

Here `base` is a component of the listed unit and `modifier` is an `SIUnitSymbolModifier`. Thus `cm-per-us`, `mm-per-s^2`, and `mm^3` are valid forms of `m-per-s`, `m-per-s^2`, and `m^3`, while `kmm-per-s` (two modifiers on one component), `m-per-sec` (not a symbol), and `m-per-S` (wrong case) are not. An exponent applies to the prefixed component, so `mm^3` is a cubic millimeter. The conversion factor of a compound form is the listed `conversionFactor` multiplied, for each component, by the modifier's `conversionFactor` raised to that component's exponent, negative for components after `-per-`: `cm-per-us` = 1.0 x 0.01 x (1e-6)^-1 = 10000 `m-per-s`, and `mm^3` = (0.001)^3 = 1e-9 `m^3`. A compound form that breaks these rules is an error.

If a `SIUnitModifier` or `SIUnitSymbolModifier` attribute appears in a section other than the unit modifiers section of the schema, an error occurs.

**Unit modifiers are case-sensitive.**

See appendix [A.1.2. Unit modifiers](./Appendix_A.md#a12-unit-modifiers) for additional details and a listing of values for the standard schema.

#### 3.1.2.6. Value classes

The value class definition section specifies rules for the values that are substituted for placeholders (`#`). Examples are special characters that are allowed for numeric values or dates. Placeholders that have no `valueClass` attributes are assumed to take `textClass` values.

See appendix [A.1.3. Value classes](./Appendix_A.md#a13-value-classes) for additional details and a listing of values for the standard schema.

Value class names MUST contain only valid `name` characters.

#### 3.1.2.7. Schema attributes

The schema attributes section defines the schema attributes that may be assigned to the schema elements: nodes, unit classes, units, unit modifiers, and value classes.

The specification of which type of schema elements a particular schema attribute may apply to is specified by its schema properties. If a schema attribute appears in a section contradicted by its properties, an error occurs. A schema attribute that is used in the schema MUST be defined in the schema attribute definition section; otherwise an error occurs. An undefined attribute on a schema element does not prevent the schema from loading: it is an error in schema validation, and a tool that writes the schema writes the attribute and its value unchanged.

The value of a schema attribute MUST satisfy the rule for that attribute; a violation is [SCHEMA_ATTRIBUTE_VALUE_INVALID](./Appendix_B.md#schema_attribute_value_invalid) unless another code is named:

01. `allowedCharacter`: a row of the table in [2.2 Character sets and restrictions](./02_Terminology.md#22-character-sets-and-restrictions), an alias listed there, or a single character.
02. `conversionFactor`: a positive number.
03. `defaultUnits`: a unit of the unit class or a form derived from one by an SI unit modifier (see [3.1.2.4. Unit classes and units](#3124-unit-classes-and-units)).
04. `isPartOf`, `relatedTag`, and `suggestedTag`: an existing tag of the schema, or of the merged schema for a partnered library schema.
05. `deprecatedFrom`: as stated in [3.1.1.6. Version updates](#3116-version-updates) ([SCHEMA_DEPRECATION_ERROR](./Appendix_B.md#schema_deprecation_error)).
06. `hedId`: as stated in [A.1.4.7. hedId](./Appendix_A.md#a147-hedid) ([SCHEMA_HED_ID_INVALID](./Appendix_B.md#schema_hed_id_invalid)).
07. `unitClass`: a unit class defined in the schema, or in the merged schema for a partnered library schema, under the further rules of [3.1.2.4. Unit classes and units](#3124-unit-classes-and-units).
08. `valueClass`: a value class defined in the schema, or in the merged schema for a partnered library schema.
09. `inLibrary`: the name of the library that the schema element, schema attribute, or row of an extra section belongs to (see [3.1.1.3. Unmerged loading](#3113-unmerged-loading)).
10. `rooted`: as stated in [7.3.3. Merged vs unmerged](./07_Library_schemas.md#733-merged-vs-unmerged) ([SCHEMA_LIBRARY_INVALID](./Appendix_B.md#schema_library_invalid)).
11. A schema attribute that has the `boolRange` property: no value in the `.mediawiki`, `.xml`, and TSV formats (see [3.1.2.8. Schema properties](#3128-schema-properties)). Its presence is true whatever is written after it, so `takesValue=false` is read as `takesValue`. In the JSON format, where every attribute is a key with a value, the attribute is written with the JSON value `true` (`"takesValue": true`).

See appendices [A.1.4. Schema attributes](./Appendix_A.md#a14-schema-attributes) and [A.1.5. Schema properties](./Appendix_A.md#a15-schema-properties) for additional details and a listing for the standard schema.

#### 3.1.2.8. Schema properties

The schema properties section lists the allowed properties of the schema attributes. These properties help tools validate certain requirements directly based on the HED schema rather than on a hard-coded implementation. A property that is used on a schema attribute MUST be defined in the schema properties section; otherwise an error occurs.

There are two main types of properties: **domain** properties and **range** properties. Property names ending in `Domain` indicate the types of schema element a schema attribute may apply to. The domain properties are `elementDomain`, `tagDomain`, `unitClassDomain`, `unitModifierDomain`, `unitDomain`, and `valueClassDomain`. Schema attributes without any domain property are assumed to apply to nodes. A node (a tag or a `#` placeholder) may have the schema attributes that have the `tagDomain` or the `elementDomain` property or no domain property. A schema attribute that has the `elementDomain` property may be assigned to a schema element of any kind and to a schema attribute. A schema property is assigned no schema attribute other than `hedId`, so a schema property cannot be deprecated.

Property names ending in `Range` indicate the type of value a schema attribute may have. The range properties are `boolRange`, `numericRange`, `stringRange`, `tagRange`, `unitClassRange`, `unitRange`, and `valueClassRange`. A schema attribute with the `boolRange` property does not take a value: its presence indicates true, and its absence indicates false. The remaining property, `annotationProperty`, marks a schema attribute whose value is not inherited by child nodes.

A schema attribute may have multiple domain properties, indicating that the attribute may appear in multiple sections of the schema, and multiple range properties, indicating that its values may be of several types.

See [A.1.4 Schema attributes](./Appendix_A.md#a14-schema-attributes) and [A.1.5. Schema properties](./Appendix_A.md#a15-schema-properties) for information and a listing of schema attributes and their respective properties.

#### 3.1.2.9. The epilogue

The epilogue SHOULD give license information, acknowledgments, and references.

The epilogue may contain `text` characters, the comma, or `newline`. Any other character is invalid.

#### 3.1.2.10. Sources, prefixes, and external annotations

The rules in this section apply to every schema: standard schemas and partnered and unpartnered library schemas. Schemas that do not have one or more of these sections or have a different format than specified in this document do not pass schema compliance, but they can still be loaded (see [3.1.1.5. Combining schemas](#3115-combining-schemas)).

The purpose of these sections is to provide a mechanism for HED to link to external sources including other ontologies. The sources section defines external sources with links, the prefixes section defines the prefixes of the external ontologies and vocabularies, and the external annotations provide the ID links to actual UUIDs within the resources specified in the sources.

These sections are written like every other section (see [3.1.2. Schema layout](#312-schema-layout)). See [A.2.5. MediaWiki sections after the schema section](./Appendix_A.md#a25-mediawiki-sections-after-the-schema-section), [A.3.5. XML sections after the schema section](./Appendix_A.md#a35-xml-sections-after-the-schema-section), [A.4.5. JSON sections after the schema section](./Appendix_A.md#a45-json-sections-after-the-schema-section), and [A.5.11. TSV sources, prefixes, and annotations](./Appendix_A.md#a511-tsv-sources-prefixes-and-annotations) for specific format details.

### 3.1.3. Schema naming rules

The different parts of the HED schema have different rules for the characters and the names that are allowed. The following table gives how the case of each kind of schema name is compared. Two case-insensitive names that differ only in capitalization are the same name, both where the name is defined and where it is used.

| Kind of name | Case | Example |
| -- | -- | -- |
| Tag (node) | case-insensitive | `Red` and `red`: one name |
| Unit class | case-insensitive | `timeUnits` and `TimeUnits`: one name |
| Value class | case-insensitive | `textClass` and `TextClass`: one name |
| Schema attribute | case-insensitive | `takesValue` and `takesvalue`: one name |
| Schema property | case-insensitive | `boolRange` and `BoolRange`: one name |
| Unit | case-sensitive | `volt` and `Volt`: two names |
| Unit modifier | case-sensitive | `m` (milli) and `M` (mega): two names |

The rules for tags, units, and unit modifiers as they appear in annotations are stated in [3.2.3. Tag case-sensitivity](#323-tag-case-sensitivity), [3.1.2.4. Unit classes and units](#3124-unit-classes-and-units), and [3.1.2.5. Unit modifiers](#3125-unit-modifiers).

#### 3.1.3.1. Node elements

Schema designers and users that extend HED schema or develop library schema will be mainly concerned with nodes (tag terms) found in the schema section. The names of these elements MUST consist of `name` characters (see [3.1.2.3. The schema section](#3123-the-schema-section)).

Other conventions and requirements for the contents of schema node elements are as follows:

```{admonition} Naming conventions for nodes (tag terms) in HED schemas.
---
class: tip
---
1. By convention, the first letter of a schema node (tag term) SHOULD be capitalized with the remainder lower case.
2. Schema node names consisting of multiple words MUST NOT contain blanks and SHOULD be hyphenated.
3. Schema descriptions SHOULD be concise sentences, possibly with clarifying examples.
4. Schema descriptions may include only `text` characters and the comma, and MUST NOT contain `newline`.
```

#### 3.1.3.2. Epilogue and prologue

The characters allowed in the epilogue and prologue are given in [3.1.2.2. The prologue](#3122-the-prologue) and [3.1.2.9. The epilogue](#3129-the-epilogue); new lines are preserved.

#### 3.1.3.3. Naming in other blocks

The names of schema attributes, schema properties, unit classes, and value classes SHOULD start with a lower case letter, with the remainder in camel case.

Units and unit modifiers follow the naming conventions of the units they represent.

## 3.2. Annotation rules

**HED annotations** are comma-separated strings of HED tags drawn from a HED schema vocabulary. HED validators and other tools use the information encoded in the relevant schema when performing validation and other processing of HED annotations.

Users MUST provide the version of the HED schema they are using when creating an annotation.

Deprecated schema elements are defined in [3.1.1.6. Version updates](#3116-version-updates). An annotation that uses a deprecated tag, unit, or unit modifier remains valid, but a validator issues a warning for each such use.

### 3.2.1. Vocabulary organization

HED tags are nodes (tag terms) organized hierarchically under their respective root or **top nodes**. In HED standard schemas these top nodes are: `Event`, `Agent`, `Action`, `Item`, `Property`, and `Relation`. Each top node and its subtrees represent distinct **is-a** relationships for the vocabulary schema.

The `Event` subtree tags indicate the general event category, such as whether it is a sensory event, an agent action, a data feature, or an event indicating experiment control or structure.

The HED annotations describing each event may be assembled from a number of sources during processing and the annotations associated with a single event marker may represent multiple events.

Many analysis tools use the `Event` tags as a primary means of segregating, epoching, and processing the data. The recommendation for `Event` tags in event annotations is stated in [3.3.2.2. Event structure](#3322-event-structure).

The `Agent` subtree tags indicate the types of agents (e.g., persons, animals, avatars) that take an active role or produce a specified effect. An `Agent` tag SHOULD be grouped with property tags that provide information about the agent, such as whether the agent is an experiment participant.

The `Action` subtree tags indicate actions performed by agents. Generally these are grouped in a triple (`A`, (`Action`, `B`)) which is interpreted as `A` does `Action` on `B`. If the action does not have a target, it SHOULD be annotated (`A`, (`Action`)), meaning `A` does `Action`.

The `Item` subtree tags represent things with (actual or virtual) physical existence such as objects, sounds, or language.

Descriptive tags are organized in the `Property` subtree. These descriptive tags SHOULD always be grouped with the tags they describe using parentheses.

Binary relations are in the `Relation` subtree. Like items from the `Action` subtree, these SHOULD be annotated using (`A`, (`Relation`, `B`)).

### 3.2.2. Tag forms

A **HED tag** is a term in the HED vocabulary identified by a path consisting of the individual node names from some branch of the HED schema hierarchy separated by forward slashes (`/`).

Valid HED tags do not have leading or trailing forward slashes (`/`). A HED tag path MUST NOT have consecutive forward slashes. A blank MUST NOT appear directly before or after a forward slash of the tag path, including the slashes of a tag extension and the slash that begins a value (for `Definition`, `Def` and `Def-expand`, also the slash before the second part of the value): `Event/ Sensory-event`, `Label/ abc` and, in a sidecar, `Label/ #` are invalid. A slash inside a value is part of the value, and the blanks next to it are judged by the rules for the value's class: `Description/left / right` is valid.

Because node names are unique in the schema (see [3.1.2.3. The schema section](#3123-the-schema-section)), the user may specify as much of the path to the root as desired when using the tag in annotation.

The full path version is referred to as **long form**, and the version with only the final tag element (excluding placeholder) is called **short form**.

Any **intermediate form** of the tag path is also allowed as illustrated by this example:

```{Admonition} Examples of allowed forms of HED tags with and without values.
| Short-form |  Intermediate form(s) | Long-form |
| -----------|  ------------------ |--------- |
| `Cough`  |  `Move/Breathe/Cough`<br/> `Breathe/Cough` | `Action/Move/Breathe/Cough` |
| `Weight/3 lbs` | `Data-property/Data-value/Physical-value/Weight/3 lbs`<br/> `Data-value/Physical-value/Weight/3 lbs`<br/> `Physical-value/Weight/3 lbs` | `Property/Data-property/Data-value/Physical-value/Weight/3 lbs` |
```

The long, intermediate, and short forms of a tag are the same tag; validators and other tools MUST treat them as equivalent.

HED tools are available to map between shortened and long forms as needed. The tag MUST be associated with a schema and MUST correspond to a path in the schema (excluding any extension or value).

See [the invalid-tag errors in Appendix B](./Appendix_B.md#tag_invalid) for errors involving forward slashes (`/`), extra white-space, and other types of tag syntax errors.

### 3.2.3. Tag case-sensitivity

Although by convention tag terms start with a capital letter with the remainder being lower case, tag processing is case-insensitive. This convention makes annotation strings more readable and is recommended for tag extensions. Validators and other tools MUST treat schema node names that differ only in capitalization as equivalent, in every tag form. A tag extension and the name of a definition (the part that follows `Definition`, `Def`, or `Def-expand`) are treated like node names: `Red/Blech` and `Red/blech` are the same tag expression, and so are `Def/MyDef` and `Def/mydef`.

The value that replaces a `#` placeholder is not part of this rule: a value is compared exactly as written. `Label/abc` and `label/abc` are the same tag expression, whereas `Label/abc` and `Label/ABC` are different. The value that follows a definition name, as in `Def/MyDef/abc`, is such a value.

Units and unit modifiers are matched with their case preserved, as stated in [3.1.2.4. Unit classes and units](#3124-unit-classes-and-units) and [3.1.2.5. Unit modifiers](#3125-unit-modifiers).

### 3.2.4. Tags that take values

A HED tag that takes a value corresponds to a schema node whose unique child is a `#` leaf node. The actual schema `takesValue` attribute appears on the `#` placeholder rather than on the tag itself.

These tags may appear with or without a value, unless the schema node has the `requireChild` schema attribute. When used with a value, the tag term is followed by a slash, followed by a value.

A tag MUST NOT end at a schema node that has the `requireChild` schema attribute. If the node has a `#` child, the tag has a value (`Def/MyDef`, not `Def`). If it has none, the tag is replaced by one of the node's descendants or is extended (see [3.2.5. Tag extensions](#325-tag-extensions)). The attribute is not inherited: a tag that ends at a descendant of the node satisfies the rule. The structural reserved tags that require a value are also given by the Value column of [3.2.8. Reserved tags](#328-reserved-tags).

A placeholder or its direct parent tag MUST NOT be extended in any other way. Thus, tags that have placeholder children cannot be extended even if they inherit an `extensionAllowed` attribute from an ancestor. The parsers treat any child of these tags as a value substituted for the placeholder rather than as a tag extension.

If a `unitClass` is specified as an attribute of the `#` node, then the units specified MUST be valid units for that `unitClass`. A `#` node has at most one unit class, and its unit string is checked as stated in [3.1.2.4. Unit classes and units](#3124-unit-classes-and-units).

The characters that may be used in the value that replaces the `#` placeholder MUST be in the union of the values allowed by the `valueClass` attributes of the `#` node. When units are given, the number and the unit, on either side of the blank, are checked separately: the number against its value classes and the unit against its unit class. A unit's `allowedCharacter` attribute applies to the unit only, never to the value: `Area/3 m^2` is valid, while `Area/3^2 m^2` is VALUE_INVALID.

Units appear after the value. **HED parsers assume that units are separated from values by a single blank.** A value with units is the number, one blank, and the unit: `Duration/3 ms` is valid, while `Duration/3ms` (no blank), `Duration/3  ms` (two blanks), `Duration/ms` (no value), and `Quantity/$ 50` (unit before the value) are errors.

Units are always optional. Some unit classes have the `defaultUnits` attribute specifying the units that downstream analysis tools SHOULD assume if units are omitted.

Additional checks are made on the substituted values depending on the `valueClass`: `numericClass` values MUST be valid floating point numbers and `dateTimeClass` values MUST have the [BIDS Datetime format](https://bids-specification.readthedocs.io/en/stable/glossary.html#datetime-formats), RFC 3339 with an optional offset, and MUST name a date that exists in the Gregorian calendar, in every schema version: `2026-02-31` and `2027-02-29` are invalid, `2028-02-29` is valid. The whole-value rules are the `value_class_words` entries of [`character_sets.json`](_static/character_sets.json); see [A.1.3. Value classes](./Appendix_A.md#a13-value-classes).

The values of HED tag placeholders cannot stand alone, but MUST include the parent when used in a HED string. For example, the `Label` node in the HED schema has the `#` child. Thus, the value `myLabel` meant to substitute for the `#` child of the `Label` node MUST include `Label` term when used in a HED tag (e.g., `Label/myLabel` not `myLabel`).

The values substituted for `#` may themselves be schema node names provided they conform with any value class requirements associated with that `#`. Thus, `Label/Item` is a valid HED tag even though `Item`, itself, is a valid top tag. It is the `Label` tag with its value `Item` and is unrelated to the `Item` HED tag. However, `Data-maximum/Item` is not valid because the `#` child of `Data-maximum` has a `valueClass=numericClass` attribute and the `Item` value is not numeric.

A `#` MAY appear in an annotation in only two places: the annotation of a sidecar value entry (see [3.2.9.2. Sidecar validation](#3292-sidecar-validation)) and a definition (see [3.2.8.1. The `Definition` tag](#3281-the-definition-tag)). In any other annotation, such as a categorical entry of a sidecar or the `HED` column of a table, a `#` is an error.

Certain value classes allow other special characters in their value specification. These special characters are specified in the schema with the `allowedCharacter` attribute. An example of this is the colon in the `dateTimeClass` value class.

### 3.2.5. Tag extensions

A tag extension, in contrast to a value, is a tag that users add as a child of an existing schema node as a more specific term for an item already in the schema. For example, a user might want to use `Helicopter` instead of the more general term `Aircraft`. Since `Aircraft` inherits the `extensionAllowed` attribute, users may use extended tags such as `Aircraft/Helicopter` in their annotation. The requirements for such an extension are:

```{warning} **Requirements for tag extensions by users:**

1. Unlike values, an extension term MUST NOT already be a node in the schema.
2. The extension term MUST contain only `name` characters.
3. The parent of the tag extension MUST always be included with the extended tag in annotation.
4. The extension term MUST satisfy the "is-a" relationship with its parent node.
5. The `#` placeholder cannot be used as an extension - in particular it cannot be used as a placeholder in definitions or as value annotations in sidecars. A `#` after an extension term (`Item/Blech/#`) is an error in every context, in a table or a sidecar alike.
6. An extension term MUST contain at least one letter. A term made only of digits, hyphens, and underscores (`3`, `42`, `1-2`) reads as a value and is an error. A letter is `A`-`Z` or `a`-`z`, or any Unicode letter in schema versions whose `nameClass` allows non-ASCII characters (see [A.1.3. Value classes](./Appendix_A.md#a13-value-classes)).

**Note:** The is-a relationship is not checked by validators.
It is needed so that term search works correctly.

```

A reserved tag (see [3.2.8. Reserved tags](#328-reserved-tags)) MUST NOT be extended, although it inherits `extensionAllowed` from `Property`: `Onset/Blah` and `Event-context/Blah` are errors. A `#` after a reserved tag that takes no value (`Onset/#`) is also an error in every context.

**Examples:** `Item` and `Property` have `extensionAllowed`; `Age` has a `#` child.

- `Item/Blech` and `Item/Blech/Blech1/Blech2` are valid extensions, of one and of three levels.
- `Item/3D-printout` and `Item/Blech/1red` are valid: a term may begin with a digit when it contains a letter.
- `Item/Blech/Red` is an error: `Red` is already a node in the schema (rule 1).
- `Item/Blech/3` and `Item/1-2` are errors: the term has no letter (rule 6).
- `Item/Blech/#`, `Item/#`, and `Item/Blech/#/Foo` are errors: `#` cannot be an extension (rule 5).
- `Age/3` is the tag `Age` with the value `3`, not an extension: `Age` has a `#` child, so any child of `Age` is a value (see [3.2.4. Tags that take values](#324-tags-that-take-values)). For the same reason `Age/Blech` is not an extension: `Blech` is a value of `Age`, and is an error because the value of `Age` must be numeric.

Tag extensions SHOULD follow the same naming conventions as those for schema nodes. See [3.1.3. Schema naming rules](#313-schema-naming-rules) for more information about HED naming conventions. No warning is issued for an extension that does not follow the convention.

Users SHOULD NOT use tag extension unless necessary for their application, as this breaks the commonality among annotations across datasets. Please open an [issue](https://github.com/hed-standard/hed-schemas/issues) proposing that the new term be added to the schema in question, if you think the term would be useful to other users.

**Note:** User tag extensions are sometimes accidental and due to misspelling, particularly when a long or intermediate form of the tag is used. For this reason a warning is issued for extended tags during validation.

### 3.2.6. Tag namespace prefixes

Users may select tags from multiple schemas, but additional schemas MUST be included in the HED version specification.

Users are free to choose any namespace name made of ASCII letters (see [3.1.1.1. Namespaces](#3111-namespaces)) and associate it with a specific schema in the HED version specification. The namespace prefix is that name followed by a colon (e.g., `sc:`); the rules for writing it on the tags of the associated schema are stated in [3.1.1.1. Namespaces](#3111-namespaces). The namespace name and its prefix are chosen per dataset and are not part of any schema; they are an import mechanism, like `import pandas as pd` in Python, and the same schema may be given a different prefix in another dataset.

Only the tags of one namespace group, the schemas listed without a namespace prefix in the version specification, appear in an annotation without a prefix (see [3.1.1.4. Namespace groups](#3114-namespace-groups)).

A namespace prefix is recognised only at the start of a tag: it is the text before the first colon, when that colon comes before the first `/`. A colon after the first `/` does not end a prefix: it is a character of the tag's value or extension, and the character rules for that part apply. A value MAY contain a colon where its value class allows it, so `ts:Creation-date/2009-04-09T12:04:14` has the prefix `ts:` and a value with two colons. An extension term MUST contain only `name` characters (see [3.2.5. Tag extensions](#325-tag-extensions)), so `Item/Blech:Foo` is an invalid extension, not a tag with a prefix. A tag without a prefix, when every schema in the version specification has a namespace prefix, belongs to no schema and is an error, as is a prefix that names no schema in the version specification.

See [7.5. Library schemas in BIDS](./07_Library_schemas.md#75-library-schemas-in-bids) for an example of how the namespace prefix notation is used in BIDS.

### 3.2.7. Strings and groups

A **HED string** is an unordered, comma-separated list of HED tags and/or HED tag groups.

A **HED tag group** is an unordered, comma-separated list of HED tags and/or tag groups enclosed in parentheses. Tag groups may include other tag groups.

Blanks before and after a comma or a parenthesis are not significant: `(Red,Blue)` and `( Red , Blue )` are the same HED string.

The validation errors for HED tags and HED strings are summarized in [Appendix B: HED errors](Appendix_B.md#b-hed-errors).

#### 3.2.7.1. Parentheses and order

Any ordering of HED tags and HED tag groups at the same level within a HED string is equivalent. Valid HED strings may have parentheses nested to arbitrary levels (nested groups). The parentheses MUST be properly nested and matched.

Parentheses are meaningful and convey association. If `A` and `B` represent HED expressions, (`A`, `B`) is not equivalent to the HED string `A`, `B`. The distinction SHOULD be preserved if possible. (`A`, `B`) means that HED tag `A` and HED tag `B` are associated with each other, whereas `A`, `B` means that `A` and `B` are each annotating some larger construct.

Specific rules of association will be encoded in a future version of the HED specification.

#### 3.2.7.2. Tag group attributes

The `tagGroup` attribute is inherited: a tag has it when its schema node or any ancestor of that node has it. A HED tag that has the `tagGroup` attribute MUST appear inside parentheses (i.e., MUST be in a HED tag group).

The `topLevelTagGroup` attribute is inherited: a tag has it when its schema node or any ancestor of that node has it. A HED tag that has the `topLevelTagGroup` attribute MUST appear in an unnested HED group in an assembled HED annotation. A top-level group MUST NOT contain more than one tag that has the `topLevelTagGroup` attribute, counting a tag and its descendants as separate tags (if `A` has the attribute, `(A, A/B)` is an error), except that a `Delay` tag MAY share a group with `Onset`, `Offset`, `Inset`, or `Duration` (see [3.2.8. Reserved tags](#328-reserved-tags)). The `topLevelTagGroup` attribute is usually associated with tags that have special meanings in HED such as `Definition` and `Onset`.

#### 3.2.7.3. Empty tags and groups

Empty parentheses and multiple commas with no intervening tags represent empty tags and are invalid, as are HED strings with leading or trailing commas. Hence, if `A` and `B` are any HED expressions,\
(`A`, ((`B`))) is valid but (`A`, ()) is not.

A namespace prefix (see [3.2.6. Tag namespace prefixes](#326-tag-namespace-prefixes)) MUST be followed by a tag. A prefix with nothing after it before the next comma, parenthesis, or the end of the string, such as `ts:` in `Red, ts:` or `(ts:)`, is an empty tag and is invalid.

#### 3.2.7.4. Repeated expressions

Duplicated tag expressions at the same level in a HED tag group or HED string are not allowed. Tags are compared under the case rule of [3.2.3. Tag case-sensitivity](#323-tag-case-sensitivity). For example, the expressions (`Red`, `Blue`, `Red`) and (`Red`, `Blue`), (`Red`, `Blue`) have duplicated tag expressions at the same level and are hence invalid. Identical `Definition` groups are not repeated expressions (see [3.2.8.1. The `Definition` tag](#3281-the-definition-tag)).

### 3.2.8. Reserved tags

A **reserved tag** is one of the nineteen tags that standard schemas mark with the `reserved` attribute (see [Chapter 2](./02_Terminology.md#reserved-tag)). Nine of these tags are *structural*: `Definition`, `Def`, `Def-expand`, `Onset`, `Offset`, `Inset`, `Delay`, `Duration`, and `Event-context`. These tags determine the structure of an annotation and carry the validation rules of this section.

The other reserved tags (`Collection`, `Condition-variable`, `Task`, `Control-variable`, `Indicator-variable`, `Experimental-trial`, `Experimental-intertrial`, `Time-block`, `Recording` and `Event-stream`) carry no rules beyond their schema attributes. However, these tags are expected to be used by downstream analysis tools in specific ways. [5.5.3. Experimental design](./05_Advanced_annotation.md#553-experimental-design) describes the intended use of `Condition-variable`; how tools interpret it, like the behavior of the other tags in this list, is not yet specified. The `reserved` attribute indicates that these tags have an assigned meaning and are not to be used or modified for other purposes.

A library schema MUST NOT carry the `reserved` attribute on its own elements, define a tag with a reserved name, or place a node under a reserved tag with the `rooted` attribute; a merged partnered library schema keeps its partner's reserved tags unchanged. An annotation drawn only from unpartnered library schemas therefore contains no reserved tags. A reserved tag has no child node other than `#`. A standard schema MUST define every tag that `reserved_tags.json` names, each row of its `tags` with the `reserved` and `topLevelTagGroup` attributes and `Def` and `Def-expand` with `reserved`, and MUST mark the ten other reserved tags with `reserved`.

**Why the rules are given as a table.** The rules for the structural reserved tags are given as one table, generated from a file, rather than as prose and schema attributes, for two reasons:

- Schema attributes cannot express most of these rules. No attribute says that a group needs a definition as its anchor, how many inner groups it may hold, or which other tags may share it.
- The table is generated from the file [`reserved_tags.json`](https://github.com/hed-standard/hed-specification/blob/main/docs/source/_static/reserved_tags.json), which HED validators load unchanged, so this section and the validators cannot disagree.

Each column of the table is a parameter of that file. This section states what each column requires of an annotation; [Appendix A.6](./Appendix_A.md#a6-reserved-tags-file) defines the file and its parameters.

**The parts of a group.** Each row of the table gives the rules for the top-level tag group that contains its tag. `Def` and `Def-expand` are not rows of the table: they appear in these groups as the anchor. The parts of such a group are named using the example `(Onset, Def/MyDef, Delay/2 s, (Red, Circle))`:

- the **reserved tag**: `Onset`;
- the **anchor**: `Def/MyDef`, the definition the group refers to, written either as a `Def` tag or as the equivalent `Def-expand` group (see [3.2.8.2](#3282-def-and-def-expand-tags));
- **other top-level tags**: `Delay/2 s`;
- **inner groups**: `(Red, Circle)`.

**The columns of the table.**

- **Value**: "yes" means the tag MUST have a value, as in `Duration/3 s`. "no" means the tag is written without a value.
- **Anchor**: "yes" means the group MUST contain exactly one anchor. "no" means the group MUST NOT have a `Def` tag or `Def-expand` group at its top level: `(Duration/3 s, Def/MyDef)` is invalid. Except in a definition (see [3.2.8.1](#3281-the-definition-tag)), a `Def` tag or `Def-expand` group MAY appear inside an inner group: `(Duration/3 s, (Def/MyDef))` is valid.
- **Other tags**: the only tags, besides the reserved tag and its anchor, that MAY appear at the top level of the group. "none" means that the group MUST NOT contain any other tag at its top level: `(Onset, Def/MyDef, Red)` is invalid.
- **Min groups** and **Max groups**: the smallest and the largest number of inner groups that the group MUST have. A `Def-expand` group that is the anchor is not counted. `(Onset, Def/MyDef)` and `(Onset, Def/MyDef, (Red))` are valid; `(Offset, Def/MyDef, (Red))` is invalid.
- **Event table only**: "yes" means the tag MUST NOT appear in a table without an `onset` column (or equivalent, such as the `TimestampVectorData` column named `timestamp` in NWB; see [3.3.4. Event tables and descriptor tables](#334-event-tables-and-descriptor-tables)).
- **{ } allowed**: "yes" means a sidecar column reference (`{column}`) MAY appear in the group; the rules of the row are then checked on the assembled annotation (see [3.2.9.3](#3293-sidecar-curly-braces), rule 9). "no" means the group MUST NOT contain a column reference.

<!-- reserved-tags:begin -->

Every tag in the following table MUST NOT be extended and MUST appear in a top-level tag group.

| Tag | Value | Anchor | Other tags | Min groups | Max groups | Event table only | { } allowed |
| -- | -- | -- | -- | -- | -- | -- | -- |
| `Definition` | yes | no | none | 0 | 1 | no | no |
| `Delay` | yes | no | `Duration`, `Onset`, `Offset`, `Inset` | 1 | 1 | yes | yes |
| `Duration` | yes | no | `Delay` | 1 | 1 | no | yes |
| `Event-context` | no | no | none | 0 | no limit | yes | no |
| `Inset` | no | yes | `Delay` | 0 | 1 | yes | yes |
| `Offset` | no | yes | `Delay` | 0 | 0 | yes | yes |
| `Onset` | no | yes | `Delay` | 0 | 1 | yes | yes |

Tags whose value has two parts:

| Tag | Value | After the name |
| -- | -- | -- |
| `Definition` | `name` or `name/#` | only `#`, present exactly when the definition's contents hold one `#` |
| `Def` | `name` or `name/value` | the value of the definition's placeholder, checked against that placeholder tag's value class and units; present exactly when the definition has a placeholder |
| `Def-expand` | `name` or `name/value` | the value of the definition's placeholder, checked against that placeholder tag's value class and units; present exactly when the definition has a placeholder |

<!-- reserved-tags:end -->

**`Delay` in a group with another tag of the table.** `Delay` is the only tag of the table that may share a group with another tag of the table: `Onset`, `Offset`, `Inset`, or `Duration`. In such a group the row of the other tag gives the rules for the group, and `Delay` is one of its allowed other tags: `(Onset, Def/MyDef, Delay/2 s)` is valid with no inner group, as `(Onset, Def/MyDef)` is. The `Delay` row gives the rules for a group only when `Delay` is the only tag of the table in it: `(Delay/2 s, (Red))` is valid and `(Delay/2 s)` is invalid. Wherever `Delay` appears, it MUST have a value and MUST be in an event table: `(Duration/3 s, Delay/2 s, (Red))` is invalid in a descriptor table.

The subsections below describe each structural reserved tag.

#### 3.2.8.1. The `Definition` tag

A definition gives a name to a group of tags, so that annotations can refer to the whole group with a `Def` tag. Definitions are useful for lab-specific concepts and are the anchors of `Onset`, `Offset`, and `Inset` groups. Each definition is independent and stands alone.

A definition is a tag group `(Definition/name)`, `(Definition/name, (contents))`, or `(Definition/name/#, (contents))`: a definition without a placeholder MAY omit the inner group, for example when it serves only as an anchor, and a definition with a placeholder MUST have it. A definition MUST appear only in a dummy entry of a sidecar, whose top-level key is not a column name and whose value under `"HED"`, a dictionary of annotations or a single HED string, holds only definitions: each of its annotations is made only of definition groups, so `Red, (Definition/MyDef)` is invalid (see [3.2.9.1. Sidecar entries](#3291-sidecar-entries)), or in definitions supplied to a tool apart from any sidecar or table, such as the `definitions` attribute of an NWB `HedLabMetaData`. It MUST NOT appear in the `HED` column of a table or in a categorical or value entry of a sidecar. An entry whose top-level key is a column name of the table is a categorical or value entry, so a definition in it is an error whether or not a row of the table uses its annotation. Which keys are column names is known only when a sidecar is validated with a table; a sidecar validated without a table is not checked for this, except that an entry named in curly braces is the entry of a column (see [3.2.9.3. Sidecar curly braces](#3293-sidecar-curly-braces)).

`Definition`, `Def`, and `Def-expand` are the only tags that permit values with two parts, `name` or `name/value`, an exception to the rule that the value of a `nameClass` tag contains no `/`. The name MUST be a `nameClass` value. After a `Definition` name only `#` MAY follow, and when it does, the contents MUST contain exactly one tag with a `#` placeholder: `Definition/MyDef/3` is an error.

The contents of a definition MUST NOT contain, at any level, a structural reserved tag (`Definition`, `Def`, `Def-expand`, `Onset`, `Offset`, `Inset`, `Delay`, `Duration`, `Event-context`) or a tag with the `unique` attribute.

A definition name MAY be defined more than once only when every definition of that name is identical: the same placeholder form and the same contents in any order, compared under the case rule of [3.2.3. Tag case-sensitivity](#323-tag-case-sensitivity). `(Definition/X, (Label/abc))` and `(Definition/X, (Label/ABC))` are therefore different definitions of `X`. This holds also when the copies are in the same HED string: each definition is processed on its own, apart from the annotation it appears in, so identical `Definition` groups are not a repeated expression.

See [5.1. Creating definitions](./05_Advanced_annotation.md#51-creating-definitions) for examples.

#### 3.2.8.2. `Def` and `Def-expand` tags

A definition is used in an annotation as the tag `Def/name`, or `Def/name/value` when the definition has a placeholder. The equivalent expanded forms are the groups `(Def-expand/name, (contents))` and `(Def-expand/name/value, (contents))`, whose inner group holds the definition's contents with the value substituted for the placeholder. The expanded form of a definition that has no contents, such as `(Definition/Anchor1)`, is `(Def-expand/Anchor1)`, a group with no inner group. The value MUST be present in the assembled annotation exactly when the definition has a placeholder, and it is checked as the value of the definition's placeholder tag, with that tag's value class and units: `Def/MyDef/3 Hz`. The `#` in a definition MAY be followed by a unit, as in a sidecar value entry; the value of a `Def` or `Def-expand` tag for that definition is then a number without a unit, and a value with a unit is an error: with `(Definition/Freq/#, (Frequency/# Hz))`, `Def/Freq/3` stands for `Frequency/3 Hz`, while `Def/Freq/3 kHz` and `Def/Freq/3 Hz` are invalid. In a sidecar, the value may itself be a `#` placeholder that is filled in during assembly.

Annotators SHOULD avoid writing `Def-expand` groups: the expanded form is generally created by tools that need the actual tags of a definition's contents during processing. Tools SHOULD be able to transform between the two forms; transforming a `Def` tag into a `Def-expand` group requires the definition, while the reverse does not.

The two forms are equivalent. A `Def-expand` group stands wherever its `Def` tag would stand, and every rule about the place of a `Def` tag, such as the rule of the Anchor column, applies to it unchanged: `(Duration/3 s, (Def-expand/MyDef, (Red)))` is an error, as `(Duration/3 s, Def/MyDef)` is. The inner group of a `Def-expand` group MUST match the definition's contents, with the value substituted, and is never counted as an inner group of the group that contains it.

See [5.2. Using definitions](./05_Advanced_annotation.md#52-using-definitions) for examples.

#### 3.2.8.3. `Onset`, `Offset`, and `Inset`

Many events are not instantaneous but unfold over time as event processes. An `Onset` group marks the start of such a process, identified by its anchor; an `Offset` group with the same anchor marks its end. A later `Onset` group with the same anchor also ends the process and starts a new one. A process that has neither does not end within the table: it is ongoing at every later time in the table, including the time of the last row. An `Onset` with no `Offset` is not an error. The inner group of an `Onset` holds the tags that are specific to that instance of the event, not to every instance. An `Inset` group marks an intermediate time point of an ongoing process, and its inner group describes that point; a process may have several.

An `Offset` or `Inset` group MUST have the same anchor as an `Onset` that is ongoing at its time: an `Offset` before the corresponding `Onset`, or after an `Offset` with no `Onset` of that anchor in between, is an error. In these rules the time of a group is the time of its row plus the value of any `Delay` in the group, and "before", "after" and "later" refer to that time, not to the position of a row in the table (see [3.2.10.4. Table-level processing](#32104-table-level-processing)). An `Onset`, `Offset`, or `Inset` group MUST NOT occur at the same time as another `Onset`, `Offset`, or `Inset` group with the same anchor. Anchors with different placeholder values are different anchors.

See [5.3.1. Using Onset and Offset](./05_Advanced_annotation.md#531-using-onset-and-offset) for examples.

#### 3.2.8.4. `Duration` and `Delay`

A `Duration` group represents an event that begins at the time of the row's event marker and lasts for the given time; the other tags of the group describe the event. A `Delay` group represents an event that begins at the row's time plus the given delay; if the group also contains `Duration`, the event lasts for that time, otherwise it is a point event. A `Delay` in an `Onset`, `Offset`, or `Inset` group places that marker at the row's time plus the delay. The start or end time computed this way need not coincide with any event marker in the file.

A validator MUST validate a group that contains `Delay` as though the group were in a row at the delayed time, which is the time of its row plus the delay. If the table has rows at the delayed time, the group is validated as part of their event marker (see [3.2.10.4. Table-level processing](#32104-table-level-processing)); otherwise it forms an event marker of its own, together with every other group delayed to a time equal to it under the rule of 3.2.10.4, and these groups are joined and checked as one assembled annotation. What is placed at the delayed time is the group without `Delay`. For a group in which `Delay` is the only reserved tag, this is its inner group: `(Delay/2 s, (Sound))` in a row at time `1.0` is validated as `(Sound)` at time `3.0`. For a group in which `Delay` accompanies `Onset`, `Offset`, `Inset`, or `Duration`, this is the group with the `Delay` tag removed. The group is moved, not copied: it takes no part in the checks of the event marker of its own row, where `(Sound), (Delay/2 s, (Sound))` is not a repeated expression. The rules for the form of the group itself ([3.2.8. Reserved tags](#328-reserved-tags)) apply to it as it is written. Validation does not add a row to the table. An error found at the delayed time SHOULD be reported for the row in which the `Delay` group appears and SHOULD give the delayed time. A tool MAY insert rows at the delayed times for analysis.

The value of `Duration` and `Delay` is a number, optionally followed by a unit of the `timeUnits` unit class; without a unit, the class's default unit (`s`) applies, so `Duration/3` means `Duration/3 s` (see [A.1.4.4](./Appendix_A.md#a144-defaultunits)). The value MUST NOT be negative; zero is allowed. In a sidecar the value may be a `#` placeholder for such a value. In an event table (see [3.3.4. Event tables and descriptor tables](#334-event-tables-and-descriptor-tables)) the value is placed on the timeline represented by the table, so its unit, given or default, MUST have a `conversionFactor` in the schema; `month` and `year` have none. In a descriptor table, `Duration` MAY use any unit of its unit class.

See [5.3.3. Using Duration](./05_Advanced_annotation.md#533-using-duration) and [5.3.4. Using Delay](./05_Advanced_annotation.md#534-using-delay) for examples.

#### 3.2.8.5. The `Event-context` tag

An `Event-context` group records the event processes that are ongoing at the time of an event marker, for example an image displayed from its `Onset` until its `Offset`. The group is generated by tools during event processing; annotators SHOULD NOT write one. This specification does not state how a tool generates the group; it states the rules that the group MUST satisfy wherever it appears.

Because `Event-context` has the `unique` attribute, the annotation of an event marker contains at most one `Event-context` group (see [3.2.10.3. Table row processing](#32103-table-row-processing)). The form of the group is given by the table of [3.2.8. Reserved tags](#328-reserved-tags). In addition, an `Event-context` group MUST NOT contain a `Def-expand` group at any level: a definition is referred to there by its `Def` tag (see [3.2.8.2. `Def` and `Def-expand` tags](#3282-def-and-def-expand-tags)).

See [5.5.2. Event context](./05_Advanced_annotation.md#552-event-context) for background.

### 3.2.9. Sidecars

JSON sidecars are an integral part of the [BIDS](https://bids.neuroimaging.io/) (Brain Imaging Data Structure) neuroimaging standard and are used to associate metadata with data files.

The JSON sidecars that are relevant to HED are associated with tables. For example, the rows of an event table represent event markers on the experimental timeline, and the assembled HED annotations for each row describe what happened at that event marker. A sidecar containing annotations associated with the columns of such a table allows HED tools to assemble HED annotations for each row of the table.

In addition to sidecars, HED annotations can also be given in the `HED` column of a table. At validation or analysis time the HED information from both the `HED` column of a table and its associated sidecar are assembled to provide the annotation.

HED validators assume that the annotation dictionary is saved in JSON format and that it complies with the [BIDS sidecar](https://bids-specification.readthedocs.io/en/stable/appendices/hed.html) format. A sidecar that is stored in a file is encoded in UTF-8, as BIDS requires of a JSON file.

#### 3.2.9.1. Sidecar entries

A BIDS sidecar is a JSON dictionary with several types of entries, three of which are relevant to HED:

```{Admonition} Three types of JSON sidecar HED-related entries.
**Categorical entries**
- The top-level JSON key corresponds to a column name in the table.
- The value associated with the HED key is a dictionary of HED annotations.
- The keys of the annotation dictionary are the unique column values.
- The entry is not required to have annotations for every possible unique column value.
- An annotation is a HED string or `n/a`; it is never empty (see [3.2.9.2. Sidecar validation](#3292-sidecar-validation)).
- A warning is issued if a column value does not have an annotation (see [3.2.9.2. Sidecar validation](#3292-sidecar-validation)).
- The annotation dictionary may include annotations for values that do not appear in a particular table.


**Value entries**:
- The top-level JSON key corresponds to a column name in the table.
- The value associated with the HED key is a HED string.
- The entry's annotation is applicable to all values in its associated table column.
- The HED annotation contains a `#` placeholder (see [3.2.9.2. Sidecar validation](#3292-sidecar-validation)).
- Each row's column value is substituted for the `#` in the annotation
when the row annotation is assembled.

**Dummy entries**:
- The top-level JSON key MUST NOT correspond to a column name in the table.
- The value associated with the HED key is a dictionary of HED annotations or a single HED string.
- The keys of the annotation dictionary are arbitrary labels, not column values.
- Used to gather HED definitions; each annotation holds only definition groups.
- A dummy entry that is a single HED string is not a value entry: the placeholder requirement of value entries does not apply to it.

```

The other types of sidecar entries include categorical and value entries with no `"HED"` key, as well as arbitrary entries whose keys do not correspond to column names in an associated table.

A top-level sidecar key corresponds to a column name only when the two strings are identical: no trimming, change of case, or other normalization is applied. A key or column name with leading or trailing whitespace is itself an error ([3.2.9.2. Sidecar validation](#3292-sidecar-validation), [3.2.10. Tables and tabular files](#3210-tables-and-tabular-files)). In the same way, a categorical value matches a key of its entry's annotation dictionary only when the two strings are identical, and a value is substituted for the `#` exactly as written.

When annotations are assembled, sidecar entries with no `"HED"` key are ignored as are entries in the corresponding table that have `n/a` or blank values.

See [3.2.9.4. A sidecar example](./03_HED_formats.md#3294-a-sidecar-example) for an elaborated example of these different types of entries and [3.2.10.3. Table row processing](./03_HED_formats.md#32103-table-row-processing) for an example of how the resulting HED annotations are assembled.

#### 3.2.9.2. Sidecar validation

All HED-related entries in a JSON sidecar MUST have `"HED"` as a key in a second-level dictionary. `"HED"` MUST NOT appear as a sidecar key at any other level. The value of a `"HED"` key MUST be a string or a dictionary whose values are strings. A categorical entry MUST NOT have `n/a` as a key.

A top-level sidecar key MUST NOT begin or end with whitespace, as defined for column names in [3.2.10. Tables and tabular files](#3210-tables-and-tabular-files). The rule applies to every top-level key, whether or not its entry has a `"HED"` key.

In a categorical entry, a column value listed as a key under `"HED"` (such as `go` in `{"trial": {"HED": {"go": "Sensory-event"}}}`) MUST NOT begin or end with whitespace either. Only these keys are checked; the keys of other dictionaries in the entry, such as a BIDS `Levels` dictionary, are not. Since values are matched exactly, such a key could only match a column value that begins or ends with whitespace, which is itself an error (see [3.2.10.2. Table annotations](#32102-table-annotations)), so it could never annotate a row.

An annotation in a categorical entry MUST NOT be empty or consist only of blanks. A column value that has no HED annotation is given the annotation `n/a` (as in `{"trial": {"HED": {"go": "Sensory-event", "rest": "n/a"}}}`), which contributes nothing when the annotation of a row is assembled; the column value then has an entry, so no warning is reported for it. The annotation of a value entry MUST contain a `#`, so it is never `n/a`: a value column that has no annotation has no `"HED"` key. The dictionary of a `"HED"` key MAY be empty (`{"trial": {"HED": {}}}`): such an entry annotates nothing.

Where definitions may appear in a sidecar is stated in [3.2.8.1. The `Definition` tag](#3281-the-definition-tag).

The sidecar does not have to provide a HED-relevant entry for every table column. Columns with no corresponding sidecar entry are skipped during assembly of the HED annotation for a table row. Two conditions are reported as warnings, not errors: a value in a column that the sidecar annotates as a categorical column has no HED annotation in the sidecar, and a column referenced in curly braces in the sidecar is not a column of the associated table.

HED value sidecar entries MUST contain exactly one `#` placeholder in the HED string annotation associated with the entry. The `#` placeholder MUST correspond to a `#` in the HED schema, indicating that the parent tag (also included in the annotation) expects a value. The `#` of a `Def-expand` tag and the `#` in the inner group of the same `Def-expand` group are one placeholder: `(Def-expand/Acc/#, (Acceleration/# m-per-s^2, Red))` contains exactly one placeholder.

If the placeholder is followed by a unit designator, the validator checks that these units are consistent with the unit class of the corresponding `#` in the schema. The units are not mandatory.

#### 3.2.9.3. Sidecar curly braces

The notation was introduced to facilitate proper nesting of HED tags associated with different table columns when the complete HED annotation for an event marker is assembled.

When a column name appears in curly braces within a HED annotation in a JSON sidecar, the corresponding HED annotation for that row is substituted for the curly braces and their contents when the HED annotation is assembled.

The notation is defined here for BIDS sidecars, but it applies to any tabular container whose per-row annotation is assembled from named columns in the same way: a column-level annotation (a value template or a categorical mapping) may reference another HED-annotated column of the same table, or `HED` for the table's per-row HED column. The same rules apply.

```{admonition} Rules for curly braces notation in sidecars.
---
class: tip
---
1. The item within the curly braces MUST either be the word `HED` or
the name of another HED-annotated column within the sidecar.
2. The HED annotation for the column in curly braces directly replaces the curly braces and their contents in the target annotation.
3. During assembly of a HED annotation for an event, if an `n/a` or blank value appears in a curly brace column,
the curly brace expression including the curly braces as well as any extra parentheses or commas are removed.
Values in a curly brace column are validated as stated in [3.2.10.2. Table annotations](#32102-table-annotations).
4. A sidecar column name MUST NOT both appear in curly braces and have
an annotation that uses curly braces (to prevent circular references).
5. Curly braces MUST NOT appear in a `Definition` or an `Event-context` group, and MUST NOT name an entry that holds a definition.
6. Curly braces MUST NOT appear in the `HED` column of a table.
7. Curly braces MUST NOT be nested.
8. A pair of curly braces MUST appear syntactically as a tag. Curly braces MUST NOT appear as part of another tag, such as the value that replaces the placeholder of a tag (`Label/{b}`).
9. The group rules of a structural reserved tag (its anchor, the number of inner groups, and the tags allowed beside it, see [3.2.8](#328-reserved-tags)) are checked on the assembled annotation. A sidecar entry such as `(Duration/#, {stim_desc})` is valid when each annotation of `stim_desc` supplies the required inner group.
10. A sidecar annotation with curly braces is valid only if it is valid when the annotations of each referenced column are substituted, one referenced column at a time, whether or not a table uses the substituted values.

```

Rule 10 is checked on the sidecar alone. For each annotation with curly braces, a validator MUST check these substitutions:

- **One referenced column at a time.** Each annotation of that column is substituted for its reference, and every other reference is removed as in rule 3.
- **No column.** All references are removed.

A substitution with no reference removed gets every check; this happens only when the annotation references a single column. Every other substitution is checked only for repeated expressions, since the annotation may rely on the removed columns being filled. A value column's template is substituted with its `#` unfilled, and a `{HED}` reference is always removed. Because the values are not known, the number of `#` placeholders is checked on each sidecar entry as written, not on a substitution, and a tag with an unfilled `#` is never counted as repeating another tag. A column referenced more than once counts as one column.

Examples:

- `(Red, {color})` is invalid if any annotation of `color` is `Red`, since it gives `(Red, Red)`, even when no file uses that value.
- `(Red, {color}), (Red)` and `(Red, {HED}), (Red)` are invalid, since removing the reference leaves `(Red), (Red)`.
- `(Label/#, {b})`, where the value column `b` is annotated `Label/#`, is valid: the substitution `(Label/#, Label/#)` has two placeholders and two equal tags, but a row with `left` and `right` gives `(Label/left, Label/right)`. A row whose two values are equal fails when it is assembled.
- `(Duration/#, {stim_desc})` is valid if every annotation of `stim_desc` supplies the inner group. A row whose `stim_desc` is `n/a` fails when it is assembled because `Duration` requires an inner group.

Errors that this check does not find are reported when a row is assembled: those that need two or more referenced columns filled (the repeat in `({color}, {shade})` when both give `Red`), those that depend on a row's values, and those that need the whole row, such as `unique` tags or reserved tags. A validator MAY also check combinations of referenced columns in the sidecar.

#### 3.2.9.4. A sidecar example

The following example illustrates the different types of JSON sidecar entries.

(example-sidecar-anchor)=

````{Admonition} Different types of annotation entries that might appear in a sidecar.
---
class: tip
---
```json
{
   "event_type": {
      "LongName": "Event category",
      "Description": "Indicator of type of event.",
      "Levels": {
          "show": "Show a face to a participant.",
          "press": "Participant presses key to indicate symmetry."
       },
      "HED": {
          "show": "Sensory-event, Visual-presentation, {stim_file}",
          "press": "Agent-action, (Experiment-participant, (Press, {key}))"
       }
   },
   "stim_file": {
       "LongName": "Stimulus image file",
       "Description": "Name of the stimulus image file.",
       "HED": "(Image, Face, Pathname/#)"
   },
   "key":   {
       "LongName": "Indicates which key is pressed.",
       "Description": "Indicator of participant evaluation.",
       "HED": {
          "left-arrow": "((Leftward, Arrow), Keypad-key)",
          "right-arrow": "((Rightward, Arrow), Keypad-key)"
       }
   },
   "symmetry":   {
       "LongName": "Indicates symmetrical or asymmetrical.",
       "Description": "Indicates the participant's judgement of symmetry.",
       "HED": {
          "symmetric": "(Judge, Symmetrical)",
          "asymmetric": "(Judge, Asymmetrical)"
       }
   },

   "dummy_defs": {
        "HED": {
            "MyDef1": "(Definition/Cue1, (Buzz))",
            "MyDef2": "(Definition/Image/#, (Image, Face, Label/#))"
        }
   }
}
```
````

In the example, `"event_type"` is the name of a column that is annotated using the **categorical** strategy. Its top-level dictionary has `"LongName"`, `"Description"`, `"Levels"`, and `"HED"` keys.

The value of `"Levels"` is a dictionary with the unique values in the `"event_type"` column keyed to full text descriptions of these unique values.

The value of `"HED"` is a dictionary with the unique values in `"event_type"` keyed to the corresponding HED annotations of these unique values. In the above example, the unique values are `"show"` and `"press"`. The HED annotation for `show` is `"Sensory-event, Visual-presentation, {stim_file}"`.

Notice use of curly braces in the notation. Here `"stim_file"` must correspond to another HED-annotated column in the sidecar. The `"stim_file"` column is an example of a value column. Its top level dictionary keys are `"LongName"`, `"Description"`, and `"HED"`, and its annotation entry is `"(Image, Face, Pathname/#)"`. This annotation has a single `#`. The filename in the `stim_file` column replaces this `#` when the HED annotation for a row in an associated event table is assembled.

Since `"stim_file"` and `"key"` appear within curly braces in annotations for `"event_type"`, their HED annotations cannot use curly braces.

The `"dummy_defs"` is an example of a **dummy annotation**. The value of this entry is a dictionary with a `"HED"` key pointing to a dictionary. A dummy annotation is similar in form to a **categorical annotation**, but its keys do not correspond to any table column values. Rather it is used as a container to organize HED definitions. The `"HED"` key of a dummy entry may also point to a single HED string that holds only definitions.

In the example, `Definition/Cue1` is a definition that does not use a placeholder (`#`) modifier in its name, while `Definition/Image/#` is a definition whose name `Image` is modified by a placeholder value. Notice that `Image` is both a definition name and an actual tag in the schema in this example. This is permitted.

### 3.2.10. Tables and tabular files

A **table** is an array of cells arranged in rows and columns, in which each column has a name. Each row represents an item, such as an event marker or a participant. Each column represents a property of the items, such as the time of an event marker or the age of a participant. The cell in a given row and column holds the value of that property for that item.

A table may be stored in a tabular (`.tsv`) file, in a spreadsheet, or in a container such as an NWB table, or it may be held in a data structure in memory. HED annotations for a table can be given in a column named `HED`, in an associated sidecar (or its equivalent), or in both.

HED distinguishes two kinds of table, which are defined in [3.3.4. Event tables and descriptor tables](#334-event-tables-and-descriptor-tables):

| Table type | A row represents | Example |
| -- | -- | -- |
| Event table | An event marker on the experimental timeline. | The table in a BIDS `events.tsv` file. |
| Descriptor table | An entity, such as a participant. | The table in a BIDS `participants.tsv` file. |

See [6.2.2. HED in BIDS tables](06_Infrastructure_and_tools.md#622-hed-in-bids-tables) for more examples.

A validator MUST apply the rules of this section to every table that carries HED annotations, whether the table and its sidecar are stored in files or held in memory. A table carries HED annotations if it has a column named `HED` or if its associated sidecar contains HED annotations. A validator MAY skip a table that carries no HED annotations, whatever its structure.

Validation and other processing of a table generally has three stages:

1. Process the individual HED tags and HED strings (tag-level and string-level processing).
2. Assemble the annotations for each row (see [3.2.10.3. Table row processing](#32103-table-row-processing)).
3. Check the consistency and relationships of the annotations of different rows (see [3.2.10.4. Table-level processing](#32104-table-level-processing)).

Two terms are used in the rules that follow:

- **Whitespace** means the blank (ASCII code 32), tab (9), line feed (10), and carriage return (13) characters. No other character, such as a no-break space, counts as whitespace.
- A **missing value** is a cell that is empty or that contains exactly `n/a`.

#### 3.2.10.1. Table structure

The following rules apply to every table that carries HED annotations and whose columns have names, however the table is stored. They apply whether a tool refers to the columns by name or by column number.

```{admonition} Rules for column names.
---
class: tip
---
1. A column name MUST NOT appear more than once in a table.
2. A column name MUST NOT begin or end with whitespace.
3. A column name MUST NOT be blank, that is, the empty string.
```

Column names are compared exactly as written. The following table shows how the rules apply in some special cases.

| Case | Result |
| -- | -- |
| Two names that differ only in leading or trailing whitespace, such as `trial` and `trial ` (with a trailing blank) | This is not a repeated name. The name with the whitespace breaks rule 2. |
| A name made only of whitespace | The name is not blank. It breaks rule 2. |
| A first line of a `.tsv` file that ends with a tab | The last column name is blank and breaks rule 3. |
| An empty first line of a `.tsv` file | The file has a single column name, which is blank and breaks rule 3. |

A spreadsheet with no header row has no column names, so these rules do not apply to it.

**Tabular files.** A tabular file is a text file with the extension `.tsv` in which each line represents a row of a table and the cells of a row are separated by tabs. The file is encoded in UTF-8. A byte-order mark at the start of the file is not part of the first column name, and the line terminator of the first line (LF or CRLF) is not part of the last column name. This description conforms to that used by [BIDS](https://bids.neuroimaging.io/).

```{admonition} Rules for the lines of a tabular file.
---
class: tip
---
1. The first line MUST contain a tab-separated list of the column names.
2. A line other than the first MUST NOT be empty, that is, have no characters before its line terminator.
3. A line other than the first MUST have as many tab-separated cells as the first line.
```

BIDS also has these requirements, and it also requires that a column name not be blank. The following table shows how the rules apply in some special cases.

| Case | Result |
| -- | -- |
| A single line ending at the end of the file | This is allowed. It does not make an empty last line. |
| Two line endings at the end of the file | The last line is empty and breaks rule 2. |
| A line made only of tabs, with as many cells as the first line | This is allowed. It is a row of missing values. |
| A line made only of blanks, in a table with more than one column | The line has one cell and breaks rule 3. |
| A line made only of blanks, in a table with one column | The cell is a value made only of whitespace. This is an error if the column has categorical or value HED annotations (see [3.2.10.2. Table annotations](#32102-table-annotations)). |

When a file has an empty line or a line with the wrong number of cells, every such line is reported, and the rows of the file are not validated.

An error in the first line of a tabular file must not hide the `HED` column. A tabular file therefore also counts as having a `HED` column when a cell of its first non-empty line is `HED` after leading and trailing whitespace is removed. The file is then validated, and the error in its first line is reported under the rules for column names.

**NWB tables.** The rules for column names apply to an NWB `DynamicTable`, but the rules for lines do not apply to NWB tables or to spreadsheets. NWB requires column names to be unique, but it accepts some names that HED does not:

- NWB accepts an empty column name, which HED treats as a blank name.
- NWB accepts names that differ only in leading or trailing whitespace, such as `onset` and ` onset` (with a leading blank). HED treats the name with the whitespace as an error.

The rules apply to the names under which the columns are assembled, which may differ from the names in the file. The `TimestampVectorData` column named `timestamp` is assembled as an `onset` column (see [3.3.4. Event tables and descriptor tables](#334-event-tables-and-descriptor-tables)). An NWB table that has this column and also a separate column named `onset` has two columns assembled as `onset`, which HED treats as a repeated name.

#### 3.2.10.2. Table annotations

In BIDS, the HED annotations for a table can be in a column named `HED` within the table, in an associated JSON sidecar, or in both.

**The `HED` column.** The HED strings in a `HED` column MUST be valid HED strings. They may have blanks around their tags.

**Columns with categorical or value annotations.** In BIDS, these are the columns whose sidecar entry has a `"HED"` key. Two rules apply to the values in such a column. Missing values are not checked.

1. In a column with categorical or value annotations, a value MUST NOT begin or end with whitespace. This includes a value made only of whitespace and an `n/a` with whitespace before or after it. Values are used exactly as written (see [3.2.9.1. Sidecar entries](#3291-sidecar-entries)), so a value with extra whitespace would match no annotation key or would be substituted with its whitespace.
2. In a column with a value annotation, the string obtained by substituting the value for the `#` in the annotation MUST be a valid HED string.

Each rule is checked column by column before the annotations of the rows are assembled, and rule 1 is checked before rule 2. Rule 2 applies to every row, whether or not the assembled annotation of the row uses the column. For example, a column may appear only in the curly braces of an annotation that the row does not select, but its value in that row is still checked.

These rules do not apply to columns that have no HED annotations.

The tags that a descriptor table may not contain are given by the Event table only column of [3.2.8. Reserved tags](#328-reserved-tags). Where definitions may appear is stated in [3.2.8.1. The `Definition` tag](#3281-the-definition-tag).

#### 3.2.10.3. Table row processing

After the individual HED tags and HED strings of a table and its sidecar have been processed, the HED strings associated with each row MUST be assembled into an overall annotation for the row. This is called **table row processing**.

The definitions from every source allowed by [3.2.8.1. The `Definition` tag](#3281-the-definition-tag) MUST be gathered before the rows are assembled, so that every `Def` tag and `Def-expand` group is checked against all of them.

```{admonition} Procedure for assembling the annotation of a row.
---
class: tip
---
1. Start with an empty result list.
2. List the columns that have HED annotations in the sidecar and whose names do not appear in the curly braces of other annotations.
3. For each column in this list, look up the annotation for the row in the sidecar. Replace a `#` with the value in the column. Replace each column name in curly braces, including the braces, with the annotation of that column for the row (see [3.2.9.3. Sidecar curly braces](#3293-sidecar-curly-braces)). Add the annotation to the result list.
4. If the row has an annotation in the `HED` column, and `HED` does not appear in curly braces in the sidecar, add that annotation to the result list.
5. Join the entries of the result list with commas.

**Note:** Missing values are skipped in every step.
```

To illustrate the procedure, consider the following excerpt from an event table:

```{admonition} **Example:** Excerpt from an event table.

| onset | duration | event_type | stim_file | key | symmetry | HED |
| -- | -- | -- | -- | -- | -- | -- |
| 3.42 | n/a | show | h234.bmp | n/a | n/a | `(Recording, Label/Setup)` |
| 3.86 | n/a | press | n/a | left-arrow | asymmetric | n/a |
| 7.42 | n/a | show | h734.bmp | n/a | n/a | n/a |

```

Using the [example sidecar](example-sidecar-anchor), the first row of the table has the following assembled annotation:

```{admonition} **Example:** Assembled annotation for the first row.

> `Sensory-event, Visual-presentation, (Image, Face, Pathname/h234.bmp), (Recording, Label/Setup)`
```

The annotation `(Image, Face, Pathname/h234.bmp)` of the `stim_file` column has replaced `{stim_file}` in the annotation of the `event_type` column. The annotation in the `HED` column of the table comes last. The `key` and `symmetry` columns contribute nothing, because their values are `n/a`.

For more examples, see the [How HED works in BIDS](https://www.hedtags.org/hed-resources/BidsAnnotationQuickstart.html#how-hed-works-in-bids) tutorial.

**Unique tags.** If a tag in the HED schema has the `unique` attribute, an assembled annotation MUST NOT contain more than one occurrence of that tag and its descendants, taken together. For example, if `A` has the `unique` attribute, `A, A` and `A, A/B` are errors. The attribute is inherited, so a descendant of `A` is itself unique. In an event table the rule applies to the joined annotation of each event marker (see [3.2.10.4. Table-level processing](#32104-table-level-processing)), and in a descriptor table to the annotation of each row. Currently, only `Event-context` has the `unique` attribute.

#### 3.2.10.4. Table-level processing

HED allows annotations that relate the rows of a table to each other. Processing therefore generally requires that the annotations of all the rows be assembled, so that their consistency can be checked.

In an event table, a validator MUST check the rules of [3.2.8.3. `Onset`, `Offset`, and `Inset`](#3283-onset-offset-and-inset) over the whole table. The rules apply to one table at a time: an event process that starts in one table cannot end in another.

The rules use the times of the rows, not the positions of the rows in the table:

- **Time of a row.** The time of a row is the value in its `onset` column, or in the equivalent column (see [3.3.4. Event tables and descriptor tables](#334-event-tables-and-descriptor-tables)). A negative number is a time like any other.
- **Numbers.** An `onset` value is a number when, with any spaces before and after it removed, it is a valid `numericClass` value (see [A.1.3. Value classes](./Appendix_A.md#a13-value-classes)). These are the numbers of the BIDS number format: `1.5`, `-2`, and `1e-3` are numbers, but `0x10`, `Infinity`, and `1_000` are not.
- **Rows without a time.** A row whose `onset` value is not a number (`n/a`, an empty cell, or any other text) has no time and takes no part in the order of the rows. Its annotation MUST NOT contain `Onset`, `Offset`, `Inset`, or `Delay`, but it MAY contain `Duration`. The rest of its annotation is validated as in any other row.
- **Order of the rows.** The rows need not be in time order, because `Onset`, `Offset`, and `Inset` groups are matched by their times. If the time of a row is earlier than the time of a row above it, the table is valid, but a validator reports a warning, once for the table.
- **Rows with equal times.** Rows whose times are equal as numbers form one event marker, so `1.0` and `1.00` are the same time. Two times are equal when they differ by no more than `1e-9` seconds. Rows are grouped in increasing order of time: a row belongs to an event marker when its time equals the earliest time of that marker. A row without a time is never joined with another row.
- **Annotation of an event marker.** The assembled annotations of the rows of an event marker are joined, in row order, with commas. The joined annotation is checked as one assembled annotation, so the rules for repeated expressions ([3.2.7.4. Repeated expressions](#3274-repeated-expressions)) and for unique tags ([3.2.10.3. Table row processing](#32103-table-row-processing)) apply to it. For example, `Red` in two rows at time `1.0` is a repeated expression.

## 3.3. Annotation semantics

HED annotations describe events and entities using tags drawn from a HED schema vocabulary. The semantic interpretation of these annotations depends on their structure and context.

### 3.3.1. The reversibility principle

**A well-formed HED annotation SHOULD be translatable back into a coherent English description.**

This reversibility principle serves as the fundamental semantic validation test. If a HED string cannot be converted back into a meaningful English sentence, the annotation likely has structural problems, usually related to incorrect grouping.

For example, the HED string:

> `Experimental-stimulus, Sensory-event, Visual-presentation, (Red, Circle)`

translates to: "An experimental stimulus sensory event consisting of a visual presentation of a red circle."

In contrast, the ungrouped version:

> `Experimental-stimulus, Sensory-event, Visual-presentation, Red, Circle`

is ambiguous: "An experimental stimulus sensory event with visual presentation; something red; something circular."

The grouping `(Red, Circle)` makes it clear that both properties describe the same object.

When one event has multiple sensory presentations, such as a visual and an auditory one, each presentation tag is grouped with what it presents: `Experimental-stimulus, Sensory-event, (Visual-presentation, (Red, Circle)), (Auditory-presentation, Beep)`.

### 3.3.2. Semantic grouping

**Parentheses group tags that describe the same entity, relationship, or concept.**

Tags within a group are semantically bound and work together to describe one thing. Tags outside the group describe different aspects or entities.

#### 3.3.2.1. Basic grouping rules

The following rules govern how tags should be grouped:

1. **Object properties** - Tags describing properties of an object SHOULD be grouped together.

   - Example: `(Red, Circle)` indicates a single red circular object.

2. **Agent-action-object** - Agent-action-object triples SHOULD be grouped as the action with its object, inside a group with the agent (see [3.2.1. Vocabulary organization](#321-vocabulary-organization)).

   - Pattern: `(Agent-tags, (Action-tag, Object-tags))`
   - Example: `(Experiment-participant, (Press, Mouse-button))`
   - The agent MAY be left out when the experiment has a single human participant and that participant performs the action: `(Press, Mouse-button)`. In all other cases the agent SHOULD be given.

3. **Directional relationships** - Tags from the `Relation/` subtree SHOULD be nested as follows.

   - Pattern: `(A, (Relation-tag, C))` means "A has the relationship to C"
   - Example: `((Red, Circle), (To-left-of, (Green, Square)))`

4. **Independent facts** - Tags describing independent separate events SHOULD be grouped separately.

   - Pattern: `(Event-type1, Task-event-role1, Sensory-presentation1, (...)), (Event-type2, Task-event-role2, Sensory-presentation2, (...))`.
   - Example: `(Experimental-stimulus, Sensory-event, Visual-presentation, (Red, Circle)), (Sensory-event)` not `(Experimental-stimulus, Sensory-event, Red, Circle)`

5. **Structural reserved tags** - Structural reserved tags have special rules for grouping and location in an annotation.

   - Tags: `Definition`, `Def`, `Def-expand`, `Onset`, `Inset`, `Offset`, `Delay`, `Duration`, `Event-context`
   - See: [3.2.8. Reserved tags](./03_HED_formats.md#328-reserved-tags) for details of the specification.
   - See: [5. Advanced annotation](./05_Advanced_annotation.md) for example usage.

#### 3.3.2.2. Event structure

In an event table, each assembled annotation SHOULD include an `Event` tag and a `Task-event-role` tag, at the top level or in a top-level group, so that analysis tools can segregate and epoch the data by event type:

- **Event tags** (from `Event/`) classify the nature of what happened:

  - `Sensory-event`, `Agent-action`, `Data-feature`, `Experiment-control`, `Experiment-procedure`, `Experiment-structure`, or `Measurement-event`

- **Task-event-role tags** (from `Task-event-role/`) classify the event's role in the task:

  - `Experimental-stimulus`, `Cue`, `Participant-response`, `Feedback`, `Instructional`, etc.

For `Sensory-event` types, a `Sensory-presentation` tag (e.g., `Visual-presentation`, `Auditory-presentation`) SHOULD appear with the `Sensory-event` tag.

### 3.3.3. Assembly semantics

When annotations are assembled from multiple sources (sidecar columns, HED column), the semantic interpretation depends on the assembly method.

#### 3.3.3.1. Concatenation assembly

When columns are NOT referenced in curly braces, their annotations are concatenated with commas at the top level. Tags at the same level are independent.

#### 3.3.3.2. Curly brace assembly

When curly braces `{column_name}` appear in a sidecar annotation, the referenced column's annotation REPLACES the curly braces, allowing explicit control over grouping structure.

The rules for curly braces are stated in [3.2.9.3. Sidecar curly braces](#3293-sidecar-curly-braces).

### 3.3.4. Event tables and descriptor tables

A table with an `onset` (or equivalent) column is an **event table**: each row describes what happened at the time in its `onset` column. Currently the only event tables in BIDS are in `*_events.tsv` files. In NWB the equivalent of the `onset` column is a `TimestampVectorData` column named `timestamp`, the column that an `EventsTable` requires, and a `DynamicTable` that has such a column is an event table. A table may hold other `TimestampVectorData` columns, such as the offset time of a stimulus; a `TimestampVectorData` column with any other name is an ordinary column, which does not make the table an event table and is not assembled as `onset`.

A table without an `onset` or equivalent column is a **descriptor table**: each row describes the properties of an entity, such as a participant, session, or sample. An example of a descriptor table in BIDS is the table contained in the `participants.tsv` file.

- In an event table, each assembled annotation SHOULD include an `Event` tag (see [3.3.2.2. Event structure](#3322-event-structure)). The temporal tags `Onset`, `Offset`, `Inset`, `Duration`, and `Delay` MAY be used.
- In a descriptor table, annotations describe characteristics of the entity; the tags it MUST NOT use are given by the Event table only column of [3.2.8](#328-reserved-tags), and the units of `Duration` by [3.2.8.4](#3284-duration-and-delay).
