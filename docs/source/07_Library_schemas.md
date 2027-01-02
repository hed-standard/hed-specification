# 7. Library schemas

A HED library schema contains the vocabulary terms needed for annotation in a specialized area. An example of such a library is the [HED SCORE schema](https://github.com/hed-standard/hed-schemas/blob/main/library_schemas/score/README.md) for annotation of EEG by clinical neurologists. All officially released HED schemas, whether standard or library, are hosted on the [hed-standard/hed-schemas](https://github.com/hed-standard/hed-schemas) GitHub repository and can be viewed using the [hed-schema-browser](https://www.hedtags.org/hed-schema-browser).

## 7.1. Why library schemas?

The variety and complexity of events in electrophysiological experiments make full documentation challenging. As more experiments move out of controlled laboratory environments and into less controlled virtual and real-world settings, the terminology required to adequately describe events and other experimental metadata has the potential to grow exponentially.

In addition, experiments in any given subfield can create pressures to add overly-specific terms and jargon to the schema hierarchy - for example, adding musical terms to tag events in music-based experiments, video markup terms for experiments involving movie viewing, traffic terms for experiments involving virtual driving, and so forth.

Clinical fields using neuroimaging also have their own specific vocabularies for describing data features of clinical interest (e.g., seizure, sleep stage IV). Including these discipline-specific terms quickly makes the standard HED schema unwieldy and less usable by the broader user community.

HED addresses the problem of vocabulary bloat with **HED library schemas**, which organize discipline-specific terminology. To use a programming analogy, when programmers write a Python module, the resulting code does not become part of the Python language or core libraries. Instead, the module becomes part of a library used in conjunction with core modules of the programming language.

## 7.2. Unpartnered library schemas

HED library schemas were originally designed as standalone vocabularies. These **unpartnered library schemas** were self-contained schemas with all the needed schema attributes and properties. In practice however, these "standalone" schemas almost always required tags from the standard schema, and library schemas either had to duplicate items from the standard schema or use namespaces so that each schema could be used independently in an annotation without conflicts. See [3.1.1.1. Namespaces](./03_HED_formats.md#3111-namespaces) and [3.1.1.4. Namespace groups](./03_HED_formats.md#3114-namespace-groups) for more detailed explanations of namespaces and namespace groups.

Using tags from schemas in different namespaces for annotation proved to be inconvenient, because the tags of each namespace carry its prefix. In the following example `8.4.0` is in the default namespace and `score_1.0.0` is in the `sc:` namespace:

```{admonition} **Example:** A version specification of the score library version 1.0.0 with standard schema version 8.4.0.

**Version specification:** `['8.4.0', 'sc:score_1.0.0']`
```

Annotations using this version specification prefix every tag from the SCORE library with `sc:` (e.g., `sc:Wicket-spikes`). Partnered library schemas were introduced to avoid the namespace complication for annotators in most practical use cases.

## 7.3. Partnered library schemas

A **partnered library schema** is tied to a specific version of the HED standard schema and designed to be used with its partner as a unified vocabulary in a single namespace.

A given library schema version is either **partnered** or **unpartnered** depending on whether its header has the `withStandard="x.y.z"` attribute, where `x.y.z` is the version of its standard schema partner.

```{admonition} Rule for the partner of a library schema.
---
class: tip
---
1. A new version of a partnered library schema MUST be partnered with the latest released standard schema at the time the library version is released.
```

While a new version is in development it may be partnered with a prerelease of the standard schema. The versions a partner may have are stated in [3.1.1.2. Partnering](./03_HED_formats.md#3112-partnering).

### 7.3.1. File formats

HED schema files (including library schema files) can be represented in one of 4 equivalent formats: MediaWiki, TSV, XML, and JSON. The hed-python tools read each of these formats into a common object format and can then convert to any other equivalent formats.

**MediaWiki** format has one line per tag, is relatively easy to read, and clearly displays the hierarchy structure for human readers. Many developers work in this format after the tag vocabulary has been established.

**TSV** is a multi-file format (13 TSV files) that stores the sections of a schema in separate spreadsheets. Developers often use TSV format in the initial development of a library vocabulary, because they only need to focus on the `_Tag.tsv` spreadsheet which contains the library tags. Most of the other TSV files will be empty or fixed after the initial setup.

**XML** is hard to read, so humans almost never use this format directly, but instead, convert XML to MediaWiki or TSV. XML is easily parsed by tools and is the standard format for tools in the HED ecosystem.

**JSON** is a flattened format that is useful for AI agents, as its tags are in a top-level dictionary.

### 7.3.2. Schema filenames

The canonical filenames for the standard schemas are `HEDx.y.z.mediawiki`, `HEDx.y.z.xml`, and `HEDx.y.z.json` for the MediaWiki, XML, and JSON formats, respectively. The `x.y.z` represents the semantic version (e.g., `8.5.0`). The filenames for TSV format are of the form `HEDx.y.z_www.tsv`, where `www` designates the spreadsheet type (e.g., `HED8.5.0_Tag.tsv`).

Library schema filenames have the form `HED_libname_x.y.z.mediawiki`, `HED_libname_x.y.z.xml`, and `HED_libname_x.y.z.json` for the MediaWiki, XML, and JSON formats, respectively. The `x.y.z` represents the semantic version (e.g., `1.2.0`) and `libname` is the name of the library in lowercase (e.g., `HED_lang_1.2.0.mediawiki` is version `1.2.0` of the language library schema `lang`). The TSV format for library schemas follows the `HED_libname_x.y.z_www.tsv` pattern.

**Library schema filenames don't show partnership.** Whether a schema file represents a partnered or unpartnered schema can ONLY be determined by the schema header, not by the filename. If the `withStandard` attribute is present in the schema header, it is partnered. If the attribute is absent, it is unpartnered.

**Library schema filenames don't show merge status.** Whether a library schema file has been stored in merged or unmerged form can ONLY be determined by the schema header. If the `unmerged="true"` attribute is present in the schema header, it is unmerged. If the attribute is absent or false, it is merged.

### 7.3.3. Merged vs unmerged

Merged and unmerged partnered library schemas differ in the following ways.

```{admonition} Rules for merged and unmerged partnered library schemas.
---
class: tip
---
1. **The `unmerged` attribute.** An unmerged schema has the `unmerged="true"` attribute in its header line. In the merged version the `unmerged` attribute SHOULD be omitted. If it is present, its value is "false".
2. **Prologue and epilogue.** The contents of the prologue and epilogue sections of an unmerged schema become the prologue and epilogue, respectively, in the merged schema. The prologue and epilogue of the standard schema are omitted in the merged schema.
3. **The `inLibrary` attribute.** With the exception of the prologue and epilogue sections, the merged form of library schema `xxx` has the `inLibrary=xxx` attribute on every schema element and schema attribute that is in the library and on every row that the library contributes to the extra sections. Here `xxx` is the name of the library. The unmerged form has none (see [3.1.1.3. Unmerged loading](./03_HED_formats.md#3113-unmerged-loading)).
4. **Schema properties section.** The schema properties section of an unmerged library schema MUST always be empty except for its section header. The schema properties section of a merged schema will have only the standard schema properties.
5. **Other auxiliary sections and extra sections.** In the extra sections and auxiliary sections other than the schema properties section, an unmerged library schema MUST hold only the items that the library adds plus the standard partner's unit class of any units that the library adds to that unit class. An auxiliary or extra section that it does not extend is written empty (see [3.1.2. Schema layout](./03_HED_formats.md#312-schema-layout)). The merged version will have all of the section values from both the library schema and its partner.
6. **Rooted nodes.** In an unmerged schema, a node with the `rooted=XXX` schema attribute MUST be a top node of the library schema: it is not the child of another node of that file. `XXX` MUST correspond to a node in the standard schema. In the merged schema, nodes with the `rooted=XXX` schema attribute are placed directly under the standard schema node `XXX`. The JSON and TSV formats have a field for the parent of a tag, and in an unmerged schema that field of a rooted node holds `XXX` (see [A.4.4. JSON tags section](./Appendix_A.md#a44-json-tags-section) and [A.5.4. TSV tag file](./Appendix_A.md#a54-tsv-tag-file)).
```

[A.2.4. MediaWiki schema section](./Appendix_A.md#a24-mediawiki-schema-section) shows a rooted node of the MOUSE library schema in unmerged and in merged form.

### 7.3.4. Partnered attributes

The following attributes were introduced to support partnered library schemas:

| Name | Type | Role |
| -- | -- | -- |
| `withStandard` | Header attribute | Indicates that this is a partnered library schema. Its value is the version of its standard schema partner. |
| `unmerged` | Header attribute | A value of "true" indicates that this schema contains only library information. Its value is either "true" or "false" (case-insensitive). When it is omitted is stated in [7.3.3. Merged vs unmerged](#733-merged-vs-unmerged). |
| `inLibrary` | Element attribute | Indicates that this schema element, schema attribute, or extra section item is in the library schema. Its value is the library name in lowercase. Its treatment when schemas are combined is stated in [3.1.1.5. Combining schemas](./03_HED_formats.md#3115-combining-schemas). |
| `rooted=XXX` | Node attribute | Indicates that this library schema node is to appear directly under standard schema node `XXX` in the merged schema. Its rules are stated in [7.3.3. Merged vs unmerged](#733-merged-vs-unmerged). |

### 7.3.5. Motivation for partners

Partnered library schemas are the strongly preferred format for HED libraries for consistency and elimination of redundancy. This section explains why partnered library schemas are preferred.

#### 7.3.5.1. Auxiliary consistency

An unpartnered library schema has to repeat what it needs from the [auxiliary schema sections](./Appendix_A.md#a1-auxiliary-and-extra-schema-sections) appearing in standard schemas, introducing the possibility of inconsistency in usage or definition between the library schema and standard schemas. A partnered library schema automatically inherits its standard partner's auxiliary sections, assuring consistent handling by tools and preventing the introduction of inconsistently handled attributes.

Although unpartnered library schemas may add additional items to the auxiliary sections, HED tools only guarantee support of standard schema auxiliary items requiring special handling. The advice on adding such items is in [7.4.3. Partnered design rules](#743-partnered-design-rules).

#### 7.3.5.2. Reserved tags handling

Several tags in the standard schema have the `reserved` attribute: each has a specified meaning in the HED ecosystem that individual schemas, library schemas included, cannot redefine. The nine structural reserved tags (`Definition`, `Def`, `Def-expand`, `Onset`, `Offset`, `Inset`, `Delay`, `Duration`, and `Event-context`) implement definitions and events of temporal extent; see [3.2.8. Reserved tags](./03_HED_formats.md#328-reserved-tags) for their rules. By partnering with a standard schema, a library schema is assured of having HED support for key features such as events of temporal extent and definitions.

#### 7.3.5.3. Annotation conciseness

The most common use case for library schemas in annotation requires tags from both a standard schema and a library schema, thus requiring a namespace prefix (e.g., `xx:`) on the tags from one of the schemas when unpartnered library schemas are used.

Because a partnered library schema is merged with a standard schema to form a single, unified schema, users can annotate data without the `xx:` namespace prefix. The `xx:` is still needed when multiple incompatible library schemas are used together. See [7.3.6. Lazy partnering](#736-lazy-partnering) for more information on compatibility.

#### 7.3.5.4. Library searches

The subtrees appearing in the library schemas are often elaborations of a particular term in the standard schema. However, if the library schema terms are not in the appropriate standard schema hierarchy, HED search cannot be leveraged to find these elaborations by searching for a more general standard schema term.

#### 7.3.5.5. Suggested tags

Unpartnered library schemas cannot use the `suggestedTag` or `relatedTag` attributes to suggest using particular tags from the standard schema, because the value of these attributes has to be an existing tag of the schema. However, partnered library schemas can refer to tags in the standard schema using the `suggestedTag` or `relatedTag` attributes.

### 7.3.6. Lazy partnering

HED allows the partnered schemas of a namespace group to be combined into one unified vocabulary tree, provided that the schemas are compatible. We refer to this process as **lazy partnering**.

The full set of rules governing namespace groups and partnered combination is given in [3.1.1.4. Namespace groups](./03_HED_formats.md#3114-namespace-groups) and [3.1.1.5. Combining schemas](./03_HED_formats.md#3115-combining-schemas). An incompatible list of schemas cannot be loaded.

See [7.6. Examples of combining schemas](#76-examples-of-combining-schemas) for version specifications that load and version specifications that fail.

## 7.4. Library schema design

Most library schema developers work with unmerged MediaWiki or unmerged TSV format. The [online HEDtools](https://hedtools.org/hed/schemas) provide easy access to tools for schema validation, conversion, and comparison. More information about the development process is contained in the HED [Schema developers guide](https://www.hedtags.org/hed-schemas/developer_guide.html).

```{admonition} Rules for validating library schemas.
---
class: tip
---
1. Developers SHOULD always validate the schema before converting to XML.
2. Only validated versions of the schema SHOULD be uploaded to the GitHub [hed-schemas](https://github.com/hed-standard/hed-schemas) repository.
```

Because of the partnering rule of [7.3. Partnered library schemas](#73-partnered-library-schemas), developers release new versions whenever HED updates its standard schema. This ensures that the partnered library schema benefits from the latest updates to HED features and tools.

### 7.4.1. General design rules

This section summarizes the general design rules for all library schemas.

```{admonition} General design rules for HED library schemas.
---
class: tip
---
1. **Follow naming conventions.** A library schema MUST be given a name containing only lowercase ASCII letters (`a`-`z`). This name MUST appear in the schema header line in the required format.
2. **Use semantic versioning.** A library schema MUST use semantic versioning and follow the versioning update rules used by the HED standard schema as specified in [3.1.1.6. Version updates](./03_HED_formats.md#3116-version-updates).
3. **Tag uniqueness.** The terms of a library schema follow the rules for nodes in [3.1.2.3. The schema section](./03_HED_formats.md#3123-the-schema-section), uniqueness included.
4. **Have a meaningful prologue.** The schema SHOULD have a non-empty prologue giving an overview, purpose and scope of the library schema.
5. **Have a meaningful epilogue.** The schema SHOULD have a non-empty epilogue containing reference, citation, and license information.
6. **Be understandable.** Schema terms SHOULD be readily understood by most users. The terms SHOULD NOT be ambiguous and SHOULD be meaningful in themselves without reference to their position in the schema hierarchy.
7. **Be well-organized.** If possible, no schema sub-tree SHOULD have more than 7 direct subordinate sub-trees.
8. **Maintain subtree orthogonality.** Terms that are used independently of one another SHOULD be in different sub-trees (orthogonality).
9. **Enforce is-a relationship between child nodes and their parents.** Every node in a HED hierarchy is a subclass of its parent node, as [3.1. Schema rules](./03_HED_formats.md#31-schema-rules) requires. This is what makes HED search generalizable.
10. **Avoid duplicate terms.** Library schema developers SHOULD avoid adding schema terms that duplicate those found in the latest HED standard schema at the time of release. They SHOULD also try to avoid overlap of terms found in other schema libraries.
```

Schema compliance checking reports violations of rules 1 and 3. A schema whose version is not a semantic version does not load. The version update rules of rule 2, the content of the prologue and epilogue (rules 4 and 5), and rules 6 through 10 are the responsibility of the schema designers and review committees.

### 7.4.2. Unpartnered design rules

A new library schema is partnered with the latest released standard schema ([7.3. Partnered library schemas](#73-partnered-library-schemas)). Current tools do not fully support the development of unpartnered library schemas (see [3.1.1.2. Partnering](./03_HED_formats.md#3112-partnering)); [B.3. Differences for earlier schema versions](./Appendix_B.md#b3-differences-for-earlier-schema-versions) states how the released unpartnered library, SCORE `1.0.0`, is validated. The rules of [3.2.8. Reserved tags](./03_HED_formats.md#328-reserved-tags) for library schemas apply to it; definitions and temporal scope come from a standard schema that is listed separately in the version specification (see [7.5. Library schemas in BIDS](#75-library-schemas-in-bids)).

### 7.4.3. Partnered design rules

Partnered library schemas are now the recommended format for the reasons listed in [7.3.5. Motivation for partners](#735-motivation-for-partners). The following design rules are specifically meant for partnered library schemas. Developers usually work on their library schemas in either unmerged MediaWiki or unmerged TSV format because these formats are concise and easy to edit. The [HED online tools](https://hedtools.org/hed) convert a schema from one format to all the others, in merged or unmerged form.

```{admonition} Design rules specific to partnered HED library schemas.
---
class: tip
---
1. **Check for overlap.** Which names of its standard schema partner a library schema must not repeat is stated in rule 2 of [3.1.1.3. Unmerged loading](./03_HED_formats.md#3113-unmerged-loading). No term may be rooted under a reserved tag (see [3.2.8. Reserved tags](./03_HED_formats.md#328-reserved-tags)).
2. **Use the latest released version of the standard schema.** A partnered library schema follows the partnering rule of [7.3. Partnered library schemas](#73-partnered-library-schemas).
3. **Avoid new items in the auxiliary sections.** A library schema SHOULD NOT add items to the auxiliary sections, with the possible (and rare) exception of unit classes and units. The auxiliary sections of an unmerged partnered library schema hold only the items it adds (see [7.3.3. Merged vs unmerged](#733-merged-vs-unmerged)).
4. **Seek reviews early in the process.** Any additions to the auxiliary sections MUST be reviewed by the HED Working Group to determine what requirements the additions would impose on downstream tools.
```

The auxiliary sections have information for HED tools, and new items may require modification of schema validation and analysis tools. New value classes and schema attributes are allowed, but they are strongly discouraged. If a new item is needed, contact the HED Working Group (hed.maintainers@gmail.com) to see if it might be added to the standard schema instead. The auxiliary sections of a partnered library schema are therefore usually empty, but they are still written (see [3.1.2. Schema layout](./03_HED_formats.md#312-schema-layout)).

It is recognized that HED standard and library schemas will both evolve and that additions or tag reorganizations may cause conflicts. These conflicts are resolved as they occur. In general the standard schema takes precedence over any library schema in resolving these conflicts.

## 7.5. Library schemas in BIDS

The [standard schemas](https://github.com/hed-standard/hed-schemas/tree/main/standard_schema) and the [official library schemas](https://github.com/hed-standard/hed-schemas/tree/main/library_schemas) are available in the [hed-schemas](https://github.com/hed-standard/hed-schemas) GitHub repository.

A BIDS dataset gives the versions of its HED schemas in the `HEDVersion` field of its `dataset_description.json` file, as described in [6.5.1. HED version in BIDS](./06_Infrastructure_and_tools.md#651-hed-version-in-bids). A standard schema is referenced by its version number (e.g., `8.5.0`), and a library schema by a combination of library name and version number (e.g., `score_2.2.0`).

The following examples use two early versions of SCORE to illustrate the difference partnering makes for annotators. SCORE `1.0.0` is unpartnered. A dataset that uses its tags together with tags from a standard schema has to list both schemas, with one of them in its own namespace.

```{admonition} **Example:** Using an unpartnered library schema with a standard schema.

**Version specification:** `['8.1.0', 'sc:score_1.0.0']`

**Annotation:** `Data-feature, sc:Photomyogenic-response, sc:Wicket-spikes`

The tags drawn from SCORE are prefixed with `sc:`, where `sc` is the namespace name chosen for SCORE.
```

SCORE `1.1.0` is partnered with standard schema `8.2.0`, so the standard schema does not have to be listed and no namespace prefixes are needed.

```{admonition} **Example:** Using a partnered library schema.

**Version specification:** `['score_1.1.0']`

**Annotation:** `Data-feature, Photomyogenic-response, Wicket-spikes`
```

## 7.6. Examples of combining schemas

The subsections below give worked examples of version specifications that load and version specifications that fail, organized by the kind of rule. There is no example for the rules about the Sources, Prefixes, and External annotations sections or for the rule about loading an unmerged partnered library schema.

### 7.6.1. Test schema examples

The worked examples in the following subsections use four test-only library schemas: **testconflict**, **testclash**, **testminimal**, and **testaux**. These schemas are maintained in the [hed-tests](https://github.com/hed-standard/hed-tests) repository (under `json_test_data/test_schemas/`) and are not released HED schemas. Their contents are fully controlled, so each example exercises exactly one rule of [3.1.1.4. Namespace groups](./03_HED_formats.md#3114-namespace-groups) or [3.1.1.5. Combining schemas](./03_HED_formats.md#3115-combining-schemas). Each example mirrors a test case in that repository's `json_test_data/validation_test_data/SCHEMA_LOAD_FAILED.json`, keeping the specification and the validator test suites in sync.

| Schema versions | Standard schema partner (`withStandard`) |
| -- | -- |
| `testconflict_1.0.0`, `testconflict_1.1.0`, `testconflict_1.1.2` | None (unpartnered) |
| `testconflict_2.0.0`, `testconflict_2.1.0`, `testconflict_2.1.1` | `8.5.0` |
| `testclash_1.0.0` through `testclash_21.0.0` | `8.5.0` |
| `testminimal_1.0.0` | None (unpartnered) |
| `testminimal_2.0.0` | `8.4.0` |
| `testminimal_2.1.0` | `8.5.0` |
| `testaux_1.0.0` | `8.5.0` |

The examples rely on the following facts about these libraries:

- `testconflict_2.1.0` is `testconflict_2.0.0` plus one added tag. `testconflict_2.1.1` differs from `testconflict_2.1.0` only in one revised tag description (a patch-level change).
- `testconflict_2.0.0` declares the top-level tags `Shared-item`, `Attribute-item` (with `suggestedTag=Object-one`), `Description-item`, `Anchor-item` (with child `Nested-item`), `Placeholder-item` (with a `#` child), and `Rooted-tag` (with `rooted=Event`), whose children are `Rooted-one` (with child `Deep-one`) and `Rooted-two`.
- Each `testclash` version declares its own `Clash-tag` subtree plus the probe elements that it shares with another test library, which are identical except for at most one controlled difference. Versions `1.0.0` through `12.0.0` and version `21.0.0` probe tag elements declared by `testconflict_2.0.0`; the differences are tabulated in [7.6.5. Element compatibility examples](#765-element-compatibility-examples). Versions `13.0.0` through `20.0.0` probe auxiliary elements and a schema attribute declared by `testaux_1.0.0`; the differences are tabulated in [7.6.6. Auxiliary element examples](#766-auxiliary-element-examples).
- `testminimal` declares only its own `Mini-tag` subtree, which is disjoint from the vocabularies of the other libraries.
- `testaux_1.0.0` declares one auxiliary element of each kind - the unit class `auxUnits` (with units `auxunit` and `bigauxunit`), the unit modifier `auxMod`, and the value class `auxClass` - and the schema attribute `auxAttribute`, plus the tags `Aux-measure` (which takes a value with `auxUnits` units) and `Aux-value` (which takes a value of the `auxClass` value class). Its vocabulary is disjoint from the other libraries and from the standard schema.

### 7.6.2. Namespace group examples

| Version specification | Loads | Explanation |
| -- | -- | -- |
| `['testconflict_2.1.0', 'testclash_1.0.0', 'testminimal_2.1.0']` | Yes | All three libraries are partnered with `8.5.0`, and their elements are either disjoint or identical, so they combine into a single unprefixed vocabulary. |
| `['8.4.0', 'sc:testconflict_2.1.0', 'ts:testminimal_1.0.0']` | Yes | Three namespace groups (unprefixed, `sc:`, `ts:`) resolve independently; the standard schema partners of different groups do not have to agree. |
| `['8.5.0', 'sc:8.4.0']` | Yes | A standard schema in its own namespace forms its own namespace group, so the two standard versions do not conflict. |
| `['testconflict_2.0.0', 'testconflict_2.0.0']` | No | Duplicate schemas (the same name, whatever the version) cannot appear in the same namespace group; an exact duplicate fails like two different versions. |
| `['testconflict_2.0.0', 'testconflict_2.1.0']` | No | Different versions of the same schema cannot appear in the same namespace group, even though these two share the `8.5.0` partner and have no conflicts. |
| `['8.5.0', 'sc:testconflict_2.0.0', 'sc:testminimal_2.0.0']` | No | The rules apply inside each namespace: the `sc` namespace has conflicting partners (`8.5.0` versus `8.4.0`), even though the default namespace is fine. |

### 7.6.3. Standard partner examples

| Version specification | Loads | Explanation |
| -- | -- | -- |
| `['testconflict_2.0.0']` | Yes | A partnered library schema automatically includes its standard schema partner (`8.5.0`), so standard schema tags such as `Red` validate without the standard schema being listed. |
| `['8.5.0', 'testconflict_2.0.0']` | Yes | A standard schema matching the group partner is allowed and adds nothing to the combined result. |
| `['8.4.0', 'testconflict_2.0.0']` | No | A standard schema in a namespace group must match the group partner; `testconflict_2.0.0` is partnered with `8.5.0`, not `8.4.0`. |
| `['testconflict_2.0.0', 'testminimal_2.0.0']` | No | Partnered library schemas in a namespace group must have the same partner; here the partners are `8.5.0` and `8.4.0`. |
| `['8.4.0', '8.5.0']` | No | Two standard schemas cannot be listed in the same namespace group, whatever their versions; `['8.5.0', '8.5.0']` fails as well. |

### 7.6.4. Unpartnered examples

| Version specification | Loads | Explanation |
| -- | -- | -- |
| `['8.4.0', 'sc:testconflict_2.1.0', 'ts:testminimal_1.0.0']` | Yes | The unpartnered `testminimal_1.0.0` is alone in its own `ts` namespace, which is where an unpartnered schema must be. |
| `['8.5.0', 'testconflict_1.1.0']` | No | The unpartnered `testconflict_1.1.0` cannot share the unprefixed namespace group with another schema. |
| `['ts:testconflict_1.1.2', 'ts:testminimal_1.0.0']` | No | Two unpartnered library schemas cannot share a namespace; each needs its own. |

### 7.6.5. Element compatibility examples

Each example in this subsection loads `testconflict_2.0.0` together with one of the `testclash` versions `1.0.0` through `12.0.0` or `21.0.0`, so each pair isolates a single element compatibility rule:

| Version specification | Probe element | Difference from `testconflict_2.0.0` | Loads |
| -- | -- | -- | -- |
| `['testconflict_2.0.0', 'testclash_1.0.0']` | `Shared-item` | None: an identical copy. Identical shared elements are compatible, and the combined vocabulary keeps a single copy. | Yes |
| `['testconflict_2.0.0', 'testclash_2.0.0']` | `Attribute-item` | The `suggestedTag` value is `Clash-one` instead of `Object-one`: the attribute values differ. | No |
| `['testconflict_2.0.0', 'testclash_3.0.0']` | `Description-item` | The description text differs. | No |
| `['testconflict_2.0.0', 'testclash_4.0.0']` | `Nested-item` | Declared at the top level instead of as a child of `Anchor-item`: the ancestor paths differ. | No |
| `['testconflict_2.0.0', 'testclash_5.0.0']` | `Placeholder-item` | Has no `#` child, while `testconflict`'s has one. | No |
| `['testconflict_2.0.0', 'testclash_6.0.0']` | `Rooted-tag` | Declared as an ordinary top-level tag instead of with `rooted=Event`: the ancestor paths in the combined vocabulary differ (`Rooted-tag` versus `Event/Rooted-tag`). | No |
| `['testconflict_2.0.0', 'testclash_7.0.0']` | `Rooted-tag` | Declared with `rooted=Item` instead of `rooted=Event`: the same tag is anchored at different standard schema nodes. | No |
| `['testconflict_2.0.0', 'testclash_8.0.0']` | `Rooted-tag` subtree | `Rooted-tag` and its child `Rooted-one` are identical; `testclash` adds its own child `Rooted-three`. A shared element may have different non-`#` children, so the combined `Rooted-tag` has children `Rooted-one` (with `Deep-one`), `Rooted-two`, and `Rooted-three`. | Yes |
| `['testconflict_2.0.0', 'testclash_9.0.0']` | `Rooted-tag` subtree | The shared child `Rooted-one` carries a different description. The compatibility rules apply to shared children, so the changed shared child makes the combination fail even though the non-shared sibling `Rooted-three` would be allowed. | No |
| `['testconflict_2.0.0', 'testclash_10.0.0']` | `Rooted-tag` | Identical, but its only child is `testclash`'s own `Rooted-four`: a shared element's children may be entirely disjoint. | Yes |
| `['testconflict_2.0.0', 'testclash_11.0.0']` | `Rooted-tag` subtree | The chain `Rooted-tag`/`Rooted-one` is identical; below it `testclash` declares `Deep-two` where `testconflict` declares `Deep-one`. The differing grandchildren are not shared, so the combined `Rooted-one` carries both. | Yes |
| `['testconflict_2.0.0', 'testclash_12.0.0']` | `Rooted-tag` subtree | The shared grandchild `Deep-one` carries a different description. Compatibility applies at every depth of a shared hierarchy. | No |
| `['testconflict_2.0.0', 'testclash_21.0.0']` | `Shared-item` | Has a `hedId`, while `testconflict`'s has none. The `hedId` attribute is excluded from the comparison of attribute values. | Yes |

Two versions of one library are never compared element by element, because different versions of the same schema cannot appear in the same namespace group: `['testconflict_2.1.0', 'testconflict_2.1.1']` fails to load on that rule alone. To use two versions together, give one its own namespace, for example `['testconflict_2.1.0', 'alt:testconflict_2.1.1']` (a name such as `v2` is not a namespace name; see [3.1.1.1. Namespaces](./03_HED_formats.md#3111-namespaces)).

Any failing pair in this subsection can still be used together by giving one schema its own namespace. For example, `['testconflict_2.0.0', 'cl:testclash_2.0.0']` loads because the two `Attribute-item` declarations are in different namespace groups and are never compared.

### 7.6.6. Auxiliary element examples

The element compatibility rules apply to the auxiliary elements (unit classes, units, unit modifiers, and value classes) and to schema attributes exactly as they do to tags. The first example pairs `testconflict_2.0.0`, which declares neither, with `testaux_1.0.0` to show direct combination; each remaining example loads `testaux_1.0.0` together with one of the `testclash` versions `13.0.0` through `20.0.0`, so each pair isolates a single rule:

| Version specification | Probe element | Difference from `testaux_1.0.0` | Loads |
| -- | -- | -- | -- |
| `['testconflict_2.0.0', 'testaux_1.0.0']` | all auxiliary elements | None shared: every `testaux` auxiliary element and its schema attribute are new to the namespace group. New unit classes with their units, unit modifiers, value classes, and schema attributes are combined directly. | Yes |
| `['testaux_1.0.0', 'testclash_13.0.0']` | all auxiliary elements | None: identical copies. Identical shared auxiliary elements and schema attributes are compatible, and the combined vocabulary keeps a single copy of each. | Yes |
| `['testaux_1.0.0', 'testclash_14.0.0']` | unit `auxunit` | The `conversionFactor` value differs: the attribute values of a shared unit differ. | No |
| `['testaux_1.0.0', 'testclash_15.0.0']` | unit class `auxUnits` | The shared units are identical; `testclash` adds its own unit `smallauxunit`. New units under an existing unit class are combined if there are no conflicts. | Yes |
| `['testaux_1.0.0', 'testclash_16.0.0']` | value class `auxClass` | The `allowedCharacter` value is `digits` instead of `letters`: the attribute values of a shared value class differ. | No |
| `['testaux_1.0.0', 'testclash_17.0.0']` | schema attribute `auxAttribute` | Declared without `boolRange`: for a schema attribute the schema properties are the attribute values that are compared. | No |
| `['testaux_1.0.0', 'testclash_18.0.0']` | schema attribute `auxAttribute` | The description text differs. | No |
| `['testaux_1.0.0', 'testclash_19.0.0']` | unit modifier `auxMod` | The `conversionFactor` value differs: the attribute values of a shared unit modifier differ. | No |
| `['testaux_1.0.0', 'testclash_20.0.0']` | unit `bigauxunit` | Listed in the unit class `auxOtherUnits` instead of `auxUnits`: the ancestor path of a unit is its unit class. | No |
