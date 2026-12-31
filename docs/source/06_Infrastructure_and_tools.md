# 6. Infrastructure and tools

The HED infrastructure includes libraries written in Python, Matlab, and JavaScript that support the use of HED in validation and/or applications. This chapter describes the expected behavior of the HED infrastructure and its integration into other systems such as [BIDS](https://bids.neuroimaging.io/) and [NWB](https://www.nwb.org/).

In addition, a TypeScript version of the validator is under development. This validator will replace the JavaScript version used in the BIDS validator and other tools when it is released.

In general, tools SHOULD either explicitly call HED validation to assure that the input tag strings are valid or SHOULD make explicit that they assume the HED has already been validated.

See [3.2. Annotation rules](./03_HED_formats.md#32-annotation-rules) for more detailed specifications of HED formats.

See [4. Basic event annotation](./04_Basic_annotation.md) and [5. Advanced annotation](./05_Advanced_annotation.md) for examples and usage.

## 6.1. Basic tag handling

Tools may assume that a validated HED string satisfies the rules of [3.2. Annotation rules](./03_HED_formats.md#32-annotation-rules): its tags are well formed and, apart from any extension or value, are in the schema, its values and units are valid, and it has no empty tags, empty groups, mismatched parentheses, or repeated expressions.

```{admonition} Requirements for HED-compliant tools.
---
class: tip
---
1. Tools MUST be able to handle tags in **long form**, **short form**, or any valid **intermediate form**.
2. Tools SHOULD be able to handle arbitrary correctly **nested parentheses** and correctly distinguish differences in grouping. Grouping with parentheses in HED indicates that the tags are associated. Where possible, parentheses SHOULD be preserved.
3. Tools SHOULD NOT rely on the order that HED tags appear within a string or group during processing.
```

The rules behind these requirements are stated in [3.2.2. Tag forms](./03_HED_formats.md#322-tag-forms), [3.2.3. Tag case-sensitivity](./03_HED_formats.md#323-tag-case-sensitivity), [3.2.4. Tags that take values](./03_HED_formats.md#324-tags-that-take-values), and [3.2.7. Strings and groups](./03_HED_formats.md#327-strings-and-groups).

## 6.2. Table-level handling

Dataset formats such as BIDS allow users to provide HED tags in multiple places. For example, BIDS event tables often use local codes to identify event markers and then provide dictionaries called JSON sidecars to map local codes to annotations.

Definitions and temporal scope make validation and processing more complex. It is not enough to validate the annotation of each row by itself: HED validators MUST also check the rules of [3.2.10.4. Table-level processing](./03_HED_formats.md#32104-table-level-processing) across all rows of a table.

Tools SHOULD make explicit whether they support temporal scope.

Tools SHOULD make explicit whether they insert rows in an event table at the times given by `Delay` tags and at the ends of the event processes given by `Duration` tags. If a tool does not, analysts can first use another HED tool to add these rows.

## 6.3. HED support of BIDS

[BIDS](https://bids.neuroimaging.io/) (Brain Imaging Data Structure) is a widely adopted standard, with supporting tools, for organizing and describing brain imaging and behavioral data.

### 6.3.1. BIDS tabular files

A BIDS tabular file is a tab-separated value file with extension `.tsv`. HED's rules for such a file are stated in [3.2.10. Tabular files and structures](./03_HED_formats.md#3210-tabular-files-and-structures). HED has been incorporated into the BIDS standard as the mechanism for annotating BIDS tabular files. A BIDS tabular file can be optionally accompanied by one or more similarly named `.json` files (i.e., sidecars) containing metadata for the file.

The BIDS specification determines which tabular files can have a `HED` column. The files for which the [tabular data section of the BIDS schema](https://github.com/bids-standard/bids-specification/tree/master/src/schema/rules/tabular_data) currently (BIDS `1.11.2`) defines a `HED` column are shown in the following table.

| File | Table type | A row represents |
| -- | -- | -- |
| `events.tsv` | Event table | An event marker on the timeline of a data recording. |
| `participants.tsv` | Descriptor table | Metadata about one participant. |
| `sessions.tsv` | Descriptor table | Metadata about one session. |
| `scans.tsv` | Descriptor table | Metadata about one recording file. |
| `beh.tsv` | Descriptor table | A measurement not associated with an `onset`. |
| `phenotype/xxx.tsv` | Descriptor table | A measurement from a particular participant. |

HED treats the `onset` column of an event table, such as the table in an `events.tsv` file, as expressing markers on a timeline. An event table receives additional [table-level processing](./03_HED_formats.md#32104-table-level-processing) to assure that `Onset`, `Offset`, and `Inset` groups are properly matched.

The tags allowed only in an event table are given by the Event table only column of [3.2.8. Reserved tags](./03_HED_formats.md#328-reserved-tags).

The following shows an excerpt from a BIDS event table:

```{admonition} **Example:** Excerpt from a BIDS event table.

| onset | duration | trial_type | response_time | HED |
| -- | -- | -- | -- | -- |
| 1.2 | 0.6 | go | 1.435 | (Sensory-event, Incidental, Auditory-presentation, Beep) |
| 5.6 | 0.6 | stop | 1.739 | n/a |

```

The first two columns in a BIDS `events.tsv` file are required to be `onset` and `duration`, respectively. The `onset` is the time in seconds of an event marker relative to the start of its corresponding data recording, while the `duration` represents the duration in seconds of some aspect of the event. The `duration` column has no HED meaning of its own: it is not a `Duration` tag and does not end an event process. It contributes to a row's annotation only through a sidecar entry that annotates it, for example `"duration": {"HED": "(Duration/# s, (Sensory-event))"}`. The remaining columns in this file are optional.

BIDS reserves an optional column named `HED` for HED strings that are written for individual rows rather than for all rows with the same column value. In the above example, a phone beeped during the first trial. The `HED` column of the first row annotates the beep as a separate event, in addition to any annotations that a sidecar gives for the other columns of the row. The `HED` column of the second row contains `n/a`, so only the annotations from a sidecar apply to that row.

HED annotations can also be associated with entries in other columns of the file through an associated JSON sidecar as described in [6.3.3. BIDS sidecars](#633-bids-sidecars).

### 6.3.2. BIDS timeseries

BIDS also includes tabular files that hold continuous timeseries data. For example, the motion capture `_motion.tsv` files give samples from the channels of a motion capture apparatus, while the compressed files `_physio.tsv.gz` and `_stim.tsv.gz` hold continuous physiological recordings, such as cardiac and respiratory signals, and continuously recorded stimulus signals. These tabular files do not have column headers, but rather use other files to define the column names. The BIDS specification does not currently list a `HED` column for these files (see [6.3.1. BIDS tabular files](#631-bids-tabular-files)).

### 6.3.3. BIDS sidecars

BIDS also recommends data dictionaries in the form of JSON sidecars to document the meaning of the data in an event table. HED tools support the BIDS dataset format, where event metadata is contained in compatibly named sidecars. See the [example sidecar](./03_HED_formats.md#3294-a-sidecar-example) in Chapter 3 for an explanation of the different sidecar entries.

### 6.3.4. Annotation assembly

HED tools assemble the annotation for each row of a table from its `HED` column and from the sidecar entries for its other columns. The procedure and a worked example (an excerpt from an event table, its sidecar, and the assembled annotation) are in [3.2.10.3. Event-level processing](./03_HED_formats.md#32103-event-level-processing).

### 6.3.5. HED version in BIDS

The HED version is included as the value of the `"HEDVersion"` key in the `dataset_description.json` metadata file located at the top level in a BIDS dataset. HED tools retrieve the appropriate HED schema directly from GitHub or from locally cached versions when needed.

The following example `dataset_description.json` specifies that HED version `8.5.0` is used for a dataset called "A wonderful experiment".

````{admonition} **Example:** BIDS dataset description using HED version 8.5.0.

```json
{
   "Name": "A wonderful experiment",
   "BIDSVersion": "1.11.2",
   "HEDVersion": "8.5.0"
}
```
````

It is possible to include library schemas in the HED version specification of the `dataset_description.json` file as shown by the following example:

````{admonition} **Example:** BIDS dataset description using HED version 8.5.0 and score library 2.2.0.
```json
{
  "Name": "A great experiment",
  "BIDSVersion": "1.11.2",
  "HEDVersion": ["8.5.0", "sc:score_2.2.0"]
}
```
````

The version specification indicates that tags from the `score` library are prefixed with `sc:` in dataset HED annotations, placing them in the `sc` namespace.

A standard schema may also be given a prefix, as the following example illustrates.

````{admonition} **Example:** Prefixed standard schema in BIDS dataset description version specification.

```json
{
  "Name": "A great experiment",
  "BIDSVersion": "1.11.2",
  "HEDVersion": ["st:8.5.0", "sc:score_2.2.0"]
}
```
````

Every schema in this version specification has a prefix, so every tag carries one: `st:` for the standard schema and `sc:` for the `score` library. The rules are stated in [3.1.1.1. Namespaces](./03_HED_formats.md#3111-namespaces).

HED-compliant tools MUST be able to handle multiple schemas and prefixed tags.

### 6.3.6. HED in the BIDS validator

HED provides a JavaScript validator in the [hed-javascript](https://github.com/hed-standard/hed-javascript) repository, which is available as the [hed-validator](https://www.npmjs.com/package/hed-validator) package on npm. The [BIDS validator](https://github.com/bids-standard/bids-validator) incorporates calls to this package to validate HED tags in BIDS datasets.

### 6.3.7. HED Python tools

The [hedtools](https://pypi.org/project/hedtools/) package includes input functions that use [Pandas](https://pandas.pydata.org/) data frames to construct internal representations of HED-annotated tables.

## 6.4. HED support of NWB

[NWB](https://www.nwb.org/) (Neurodata Without Borders) is a data standard for neurophysiology data that stores the data of one recording session in a single file. HED annotations are stored in an NWB file with the [ndx-hed](https://github.com/hed-standard/ndx-hed) extension, which is documented in [HED integration for NWB](https://www.hedtags.org/ndx-hed). This section describes ndx-hed `0.3.0`.

### 6.4.1. NWB tables

A table in an NWB file is a `DynamicTable`: a set of named columns that have the same number of rows. HED treats a `DynamicTable` as a table in the same way that it treats the contents of a BIDS `.tsv` file, and the column-name rules of [3.2.10. Tabular files and structures](./03_HED_formats.md#3210-tabular-files-and-structures) apply to it.

An `EventsTable` is a `DynamicTable` for events. Its `TimestampVectorData` column named `timestamp` is the equivalent of the `onset` column of a BIDS event table, and its optional `DurationVectorData` column named `duration` is the equivalent of the `duration` column. Which NWB tables are event tables is stated in [3.3.4. Event tables and descriptor tables](./03_HED_formats.md#334-event-tables-and-descriptor-tables).

### 6.4.2. HED types in NWB

The ndx-hed extension defines four types.

| Type | Extends | Holds |
| -- | -- | -- |
| `HedLabMetaData` | `LabMetaData` | The HED version of the file and, optionally, HED definitions. |
| `HedTags` | `VectorData` | A column named `HED` that has one HED string for each row. NWB allows at most one per table; NWB checks this, not HED validation. |
| `HedValueVector` | `VectorData` | A column of values with one HED annotation, containing a `#` placeholder, that applies to every value of the column. |
| `HedDurationVector` | `DurationVectorData` | The `duration` column of an `EventsTable` with such an annotation. |

A column of categorical values has no HED type of its own. It is a `VectorData` column that is annotated by a `MeaningsTable`, which lists the values of the column, and a `HedTags` column in that `MeaningsTable` gives the HED annotation of each value.

The following table shows where a BIDS dataset and an NWB file hold the same information.

| Information | BIDS | NWB with ndx-hed |
| -- | -- | -- |
| HED annotation of a row | `HED` column of a `.tsv` file | `HedTags` column of a `DynamicTable` |
| HED annotation of a value column | sidecar entry with a `#` placeholder | `hed` attribute of a `HedValueVector` or `HedDurationVector` |
| HED annotation of categorical values | sidecar entry with one annotation for each value | `HedTags` column of the `MeaningsTable` that annotates the column |
| HED version | `HEDVersion` in `dataset_description.json` | `hed_schema_version` attribute of the `HedLabMetaData` |
| HED definitions | sidecar entries | `definitions` attribute of the `HedLabMetaData` |

### 6.4.3. Annotation assembly in NWB

How HED tools assemble the annotation of each row of an NWB `DynamicTable` and validate it is not yet finalized. This includes how the `HedTags` column, the `MeaningsTable` annotations of categorical columns, and the `HedValueVector` and `HedDurationVector` columns are combined, and how column references in NWB annotations are resolved.

### 6.4.4. HED version in NWB

The `hed_schema_version` attribute of the `HedLabMetaData` gives the HED schemas used in the file. An NWB file has at most one `HedLabMetaData`, which NWB checks, not HED validation. The value is text in one of three forms: one version, several versions of one namespace joined by commas, or a JSON array of versions.

````{admonition} **Example:** The three forms of the HED version in an NWB file.

```
8.5.0
8.5.0,score_2.2.0
["8.5.0", "sc:score_2.2.0"]
```
````

See [3.1.1. Version specification](./03_HED_formats.md#311-version-specification) for the schemas that may be combined.

### 6.4.5. HED tools for NWB

The [ndx-hed](https://pypi.org/project/ndx-hed/) Python package provides the four types for [PyNWB](https://github.com/NeurodataWithoutBorders/pynwb) and a validator, `HedNWBValidator`, which assembles the annotations of a table or of every table in a file and validates them with [hedtools](https://pypi.org/project/hedtools/).
