# 6. Infrastructure and tools

The HED infrastructure includes libraries written in Python, Matlab, and JavaScript that support the use of HED in validation and/or applications. This chapter describes the expected behavior of the HED infrastructure and its integration into other systems such as [BIDS](https://bids.neuroimaging.io/) and [NWB](https://www.nwb.org/). A TypeScript version of the validator is under development.

In general, tools SHOULD either explicitly call HED validation to assure that HED annotations are valid or SHOULD make explicit that they assume the HED has already been validated.

See [3.2. Annotation rules](./03_HED_formats.md#32-annotation-rules) for more detailed specifications of HED formats.

See [4. Basic event annotation](./04_Basic_annotation.md) and [5. Advanced annotation](./05_Advanced_annotation.md) for examples and usage.

## 6.1. Basic tool requirements

Tools may assume that a validated HED string satisfies the rules of [3.2. Annotation rules](./03_HED_formats.md#32-annotation-rules): its tags are well formed and, apart from any extension or value, are in the schema, its values and units are valid, and it has no empty tags, empty groups, mismatched parentheses, or repeated expressions.

```{admonition} Tool requirements for tags and strings.
---
class: tip
---
1. Tools MUST be able to handle tags in **long form**, **short form**, or any valid **intermediate form**.
2. Tools MUST be able to handle arbitrary correctly **nested parentheses** and correctly distinguish differences in grouping.
3. Tools SHOULD NOT rely on the order that HED tags appear within a string or group during processing.
4. Tools MUST be able to handle multiple schemas and namespaces.
```

The rules behind these requirements are stated in [3.2.2. Tag forms](./03_HED_formats.md#322-tag-forms), [3.2.3. Tag case-sensitivity](./03_HED_formats.md#323-tag-case-sensitivity), [3.2.4. Tags that take values](./03_HED_formats.md#324-tags-that-take-values), and [3.2.7. Strings and groups](./03_HED_formats.md#327-strings-and-groups).

Dataset formats such as BIDS allow users to provide HED tags in multiple places. For example, BIDS event tables often use local codes to identify event markers and then provide dictionaries called JSON sidecars to map local codes to annotations.

Definitions and temporal scope make validation and processing more complex. It is not enough to validate the annotation of each row by itself.

```{admonition} Tool requirements for tables.
---
class: tip
---
1. HED validators MUST check the rules of [3.2.10.5. Table-level processing](./03_HED_formats.md#32105-table-level-processing) across all rows of a table.
2. Tools SHOULD make explicit whether they support event tables with temporal scope or only descriptor tables.
3. Tools that support temporal scope SHOULD make explicit whether they insert rows in an event table at the times given by `Delay` tags and at the ends of the event processes given by `Duration` tags. If a tool does not, analysts can first use another HED tool to add these rows.
```

## 6.2. HED support of BIDS

[BIDS](https://bids.neuroimaging.io/) (Brain Imaging Data Structure) is a widely adopted standard, with supporting tools, for organizing and describing brain imaging and behavioral data. HED has been incorporated into the BIDS standard as the mechanism for annotating BIDS tabular files. HED information appears in three places in a BIDS dataset: the dataset description gives the HED version, the sidecars give annotations that apply to many rows of a table, and the `HED` column of a table gives annotations that are written for individual rows.

The [BIDS validator](https://github.com/bids-standard/bids-validator) validates the HED annotations in a dataset by calling the [hed-validator](https://www.npmjs.com/package/hed-validator) package, which is developed in the [hed-javascript](https://github.com/hed-standard/hed-javascript) repository. The [hedtools](https://pypi.org/project/hedtools/) Python package can also validate the HED annotations in a BIDS dataset and assemble the annotations of its tables for analysis.

### 6.2.1. HED version in BIDS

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

````{admonition} **Example:** BIDS dataset description using multiple HED library schemas.
```json
{
  "Name": "A great experiment",
  "BIDSVersion": "1.11.2",
  "HEDVersion": ["score_2.2.0", "lang_1.2.0"]
}
```

**Note:** SCORE 2.2.0 and LANG 1.2.0 have no conflicts and both partner with HED standard schema 8.5.0.
````

If multiple incompatible HED schemas are used together, they must be in separate namespaces as designated by distinct prefixes.

````{admonition} **Example:** Using a prefix for incompatible versions.

```json
{
  "Name": "A great experiment",
  "BIDSVersion": "1.11.2",
  "HEDVersion": ["8.5.0", "sc:score_1.2.0"]
}
```
````

SCORE 1.2.0 partners with standard schema 8.2.0. A dataset that used annotations from this early version of SCORE, but needed the latest standard schema mechanisms could put SCORE 1.2.0 in a different namespace. The `sc:` designates a namespace distinct from the default namespace. In annotations using this version specification, tags drawn for SCORE are prefixed with `sc:`. The rules are stated in [3.1.1.1. Namespaces](./03_HED_formats.md#3111-namespaces).

Annotators are strongly encouraged to use the latest versions of both standard and library schemas. Library schemas are checked for conflicts with other library schemas before release, so in most cases prefixed annotations can be avoided.

### 6.2.2. HED in BIDS tables

A BIDS table is a tabular structure with column names. BIDS tables are stored on disk as tab-separated value files with extension `.tsv`. HED's rules for tables are stated in [3.2.10. Tables and tabular files](./03_HED_formats.md#3210-tables-and-tabular-files).

BIDS specifies which tables (tabular files) can have a `HED` column in the [tabular data](https://github.com/bids-standard/bids-specification/tree/master/src/schema/rules/tabular_data) section of the BIDS schema. BIDS `1.11.2` allows a `HED` column in the following table types:

| File | Table type | A row represents |
| -- | -- | -- |
| `events.tsv` | Event table | An event marker on the timeline of a data recording. |
| `participants.tsv` | Descriptor table | Metadata about one participant. |
| `sessions.tsv` | Descriptor table | Metadata about one session. |
| `scans.tsv` | Descriptor table | Metadata about one recording file. |
| `beh.tsv` | Descriptor table | A measurement not associated with an `onset`. |
| `phenotype/xxx.tsv` | Descriptor table | A measurement from a particular participant. |

```{admonition} **Example:** A BIDS participants.tsv table with a HED column.

| participant_id | age | sex | handedness | HED |
| -- | -- | -- | -- | -- |
| sub-01 | 34 | M | right | `Age/34 years, Male, Right-handed, Experimental-note/Wears glasses` |
| sub-02 | 28 | F | right | `Age/28 years, Female, Right-handed` |
| sub-03 | 33 | F | left | `Age/33 years, Female, Left-handed` |

```

The BIDS `participants.tsv` holds a descriptor table. It does not convey information about events, but rather items -- in this case participants in the experiment. BIDS requires the first column of a `participants.tsv` file to be `participant_id` and the file to have exactly one row for each participant.

In this example, the `HED` column annotates each participant with the information in the `age`, `sex`, and `handedness` columns of the row. The annotation in the first row ends with a note that the participant wears glasses, which is not in any other column. If the `age`, `sex`, and `handedness` columns were annotated in a sidecar, as described in [6.2.3. BIDS tables with sidecars](#623-bids-tables-with-sidecars), only the note would need to be in the `HED` column. Using sidecars is preferred over the `HED` column unless annotations are written for individual rows rather than for all rows with the same column value.

BIDS also has tabular files that hold continuous timeseries data, such as the motion capture `_motion.tsv` files and the compressed `_physio.tsv.gz` and `_stim.tsv.gz` files. These files may not have column headers, but rather use other files to define the column names. The BIDS specification does not currently list a `HED` column for these files.

In contrast to descriptor tables, an [**event table**](02_Terminology.md#event-table) has an `onset` (or equivalent) column and its rows represent points on a timeline. Event tables can represent both point events and event processes. They undergo additional [table-level processing](./03_HED_formats.md#32105-table-level-processing) to assure that `Onset`, `Offset`, and `Inset` tags are properly matched.

### 6.2.3. BIDS tables with sidecars

A [**sidecar**](02_Terminology.md#sidecar) contains metadata associated with another data structure such as a table. In BIDS sidecars are stored as dictionaries in JSON format. A single sidecar can apply to many files: as stated in the BIDS [inheritance principle](https://bids-specification.readthedocs.io/en/stable/common-principles.html#the-inheritance-principle), a sidecar placed higher in the dataset applies to the files below it that have matching names. For example, a single `task-gonogo_events.json` file at the top level of a dataset can annotate the event tables of all the participants who performed that task.

Three kinds of entries hold HED information in BIDS sidecars associated with tables. In all cases, the top-level sidecar dictionary has two types of keys:

1. Keys corresponding to the column names of table columns to be annotated.
2. Keys corresponding to other information.

In all cases related to HED, the values associated with the top-level keys are dictionaries that themselves have the word `"HED"` as a key.

| Entry | Used for | Value associated with the `"HED"` key |
| -- | -- | -- |
| Categorical | A column with a small number of distinct values. | A dictionary that gives an annotation for each column value. |
| Value | A column where all rows have the same annotation form. | One annotation with a `#`, which is replaced by the column value of the row. |
| Dummy | Definitions. The key of the entry is not the name of a column. | The definitions used in the annotations. |

The following sidecar has a categorical entry (`"trial_type"`) and a value entry (`"response_time"`). It annotates the event tables of an experiment in which the participant presses a button when a green circle appears but not when a red circle appears.

````{admonition} **Example:** Sidecar for the event tables of a go/no-go experiment.

```json
{
    "trial_type": {
        "Description": "The type of trial.",
        "Levels": {
            "go": "A green circle indicates that the participant should press the button.",
            "stop": "A red circle indicates that the participant should not press the button."
        },
        "HED": {
            "go": "Sensory-event, Experimental-stimulus, Visual-presentation, (Green, Circle), Go-signal",
            "stop": "Sensory-event, Experimental-stimulus, Visual-presentation, (Red, Circle), No-go-signal"
        }
    },
    "response_time": {
        "Description": "Time from the appearance of the circle to the button press.",
        "Units": "s",
        "HED": "(Delay/# s, (Agent-action, Participant-response, (Press, Mouse-button)))"
    }
}
```
````

The `trial_type` entry annotates each of the two codes in the `trial_type` column. The `response_time` entry annotates the button press as an event that occurs later than the event marker of the row, by the time given in the `response_time` column.

The rules for sidecars are stated in [3.2.9. Sidecars](./03_HED_formats.md#329-sidecars). An annotation in a sidecar can also refer to another column by giving its name in curly braces, which controls how the annotations of the two columns are grouped (see [3.2.9.3. Sidecar curly braces](./03_HED_formats.md#3293-sidecar-curly-braces)). [5.4. A complete example](05_Advanced_annotation.md#54-a-complete-example) has a sidecar with a dummy entry for definitions.

The following event table is from the go/no-go experiment and is annotated by the sidecar in the previous example.

```{admonition} **Example:** Excerpt from an event table of the go/no-go experiment.

| onset | duration | trial_type | response_time | HED |
| -- | -- | -- | -- | -- |
| 1.2 | 0.6 | go | 1.435 | `(Sensory-event, Incidental, Auditory-presentation, Beep)` |
| 5.6 | 0.6 | stop | n/a | n/a |

```

BIDS requires the first two columns of an event table be `onset` and `duration`, respectively. The `onset` is the time in seconds of an event marker relative to the start of its corresponding data recording, while the `duration` represents the duration in seconds of some aspect of the event. The `duration` column has no HED meaning of its own: it is not a `Duration` tag and does not end an event process. It contributes to a row's annotation only through a sidecar entry that annotates it, for example `"duration": {"HED": "(Duration/# s, (Sensory-event))"}`. The remaining columns are optional.

In this example, a phone beeped during the first trial, and the `HED` column of the first row annotates the beep as a separate event.

HED tools assemble the annotation of each row from its `HED` column and from the sidecar entries for its other columns. A value of `n/a` in any of these columns contributes nothing. The two rows of the example have the following annotations.

```{admonition} **Example:** Assembled annotations for the event table of the go/no-go experiment.

> [onset 1.2]\
> `Sensory-event, Experimental-stimulus, Visual-presentation, (Green, Circle), Go-signal,`\
> `(Delay/1.435 s, (Agent-action, Participant-response, (Press, Mouse-button))),`\
> `(Sensory-event, Incidental, Auditory-presentation, Beep)`

> [onset 5.6]\
> `Sensory-event, Experimental-stimulus, Visual-presentation, (Red, Circle), No-go-signal`
```

The assembly procedure is stated in [3.2.10.4. Table row processing](./03_HED_formats.md#32104-table-row-processing).

## 6.3. HED support of NWB

[NWB](https://www.nwb.org/) (Neurodata Without Borders) is a data standard for neurophysiology data that stores the data of one recording session in a single file. The [ndx-hed](https://github.com/hed-standard/ndx-hed) extension for NWB allows HED annotations to be used with NWB. See [HED integration for NWB](https://www.hedtags.org/ndx-hed) for tutorials and documentation details.
