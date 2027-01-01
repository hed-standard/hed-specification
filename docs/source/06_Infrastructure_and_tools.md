# 6. Infrastructure and tools

This chapter describes how HED annotations are attached to tables, how tools assemble and validate these annotations, and how HED is used in other systems such as [BIDS](https://bids.neuroimaging.io/) and [NWB](https://www.nwb.org/).

The chapter begins with a small example in [6.1. Annotating a table](#61-annotating-a-table). The next sections give the rules for tables ([6.2. Tables and tabular files](#62-tables-and-tabular-files)), for sidecars ([6.3. Sidecars](#63-sidecars)), and for putting the annotations of a table together ([6.4. Processing a table](#64-processing-a-table)). These rules hold for any table, wherever it is stored. What is particular to BIDS and to NWB is in [6.5. HED in BIDS](#65-hed-in-bids) and [6.6. HED in NWB](#66-hed-in-nwb). The chapter ends with [6.7. Tool requirements](#67-tool-requirements).

The rules of this chapter are in numbered boxes. The text outside the boxes explains the rules and gives examples.

The HED infrastructure includes libraries written in Python, Matlab, and JavaScript that support the use of HED in validation and/or applications. A TypeScript version of the validator is under development.

The rules for the annotations themselves are stated in [3.2. Annotation rules](./03_HED_formats.md#32-annotation-rules). See [4. Basic event annotation](./04_Basic_annotation.md) and [5. Advanced annotation](./05_Advanced_annotation.md) for how to write them.

## 6.1. Annotating a table

HED annotations for a [**table**](02_Terminology.md#table) can be given in two places:

- **A sidecar.** An associated [**sidecar**](02_Terminology.md#sidecar) (or its equivalent) gives the annotations for the columns of the table. An annotation is written once and applies to many rows.
- **The `HED` column.** A column of the table named `HED` gives annotations that are written for individual rows.

A table can have either or both. Using sidecars is preferred over the `HED` column unless annotations are written for individual rows rather than for all rows with the same column value.

The following event table is from an experiment in which the participant presses a button when a green circle appears but not when a red circle appears. This go/no-go experiment is the example for the whole chapter.

```{admonition} **Example:** Excerpt from an event table of the go/no-go experiment.

| onset | duration | trial_type | response_time | HED |
| -- | -- | -- | -- | -- |
| 1.2 | 0.6 | go | 1.435 | `(Sensory-event, Incidental, Auditory-presentation, Beep)` |
| 5.6 | 0.6 | stop | n/a | n/a |

```

Each row represents the appearance of a circle at the time given in the `onset` column. The `response_time` is the time from the appearance of the circle to the button press. It is `n/a` in the second row, because the participant did not press the button.

In this example, a phone beeped during the first trial, and the `HED` column of the first row annotates the beep as a separate event.

The following sidecar annotates the `trial_type` and `response_time` columns.

````{admonition} **Example:** Sidecar for the event tables of the go/no-go experiment.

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

HED tools assemble the annotation of each row from its `HED` column and from the sidecar entries for its other columns. A value of `n/a` in any of these columns contributes nothing. The two rows of the example have the following [**assembled annotations**](02_Terminology.md#assembled-annotation).

```{admonition} **Example:** Assembled annotations for the event table of the go/no-go experiment.

> [onset 1.2]\
> `Sensory-event, Experimental-stimulus, Visual-presentation, (Green, Circle), Go-signal,`\
> `(Delay/1.435 s, (Agent-action, Participant-response, (Press, Mouse-button))),`\
> `(Sensory-event, Incidental, Auditory-presentation, Beep)`

> [onset 5.6]\
> `Sensory-event, Experimental-stimulus, Visual-presentation, (Red, Circle), No-go-signal`
```

Validation and other processing of a table generally has three stages:

1. Process the individual HED tags and HED strings (tag-level and string-level processing).
2. Assemble the annotations for each row (see [6.4.1. Table row processing](#641-table-row-processing)).
3. Check the consistency and relationships of the annotations of different rows (see [6.4.4. Table-level processing](#644-table-level-processing)).

```{admonition} Rules for which tables are validated.
---
class: tip
---
1. A validator MUST apply the rules for tables in this chapter to every table that carries HED annotations, whether the table and its sidecar are stored in files or held in memory.
2. A table carries HED annotations if it has a column named `HED` or if its associated sidecar contains HED annotations.
3. A validator MAY skip a table that carries no HED annotations, whatever its structure.
```

## 6.2. Tables and tabular files

A **table** is an array of cells arranged in rows and columns, in which each column has a name. Each row represents an item, such as an event marker or a participant. Each column represents a property of the items, such as the time of an event marker or the age of a participant. The cell in a given row and column holds the value of that property for that item.

A table may be stored in a tabular (`.tsv`) file, in a spreadsheet, or in a container such as an NWB `.nwb` file, or in a data structure in memory.

```{admonition} Terms used in the rules for tables and sidecars.
---
class: tip
---
1. **Whitespace** means the blank (ASCII code 32), tab (9), line feed (10), and carriage return (13) characters. No other character, such as a no-break space, counts as whitespace.
2. A **missing value** is a cell that is empty or that contains exactly `n/a`.
```

### 6.2.1. Event and descriptor tables

HED distinguishes two kinds of table:

| Table type | A row represents | Example |
| -- | -- | -- |
| Event table | An event marker on the experimental timeline. | The table in a BIDS `events.tsv` file. |
| Descriptor table | An entity, such as a participant. | The table in a BIDS `participants.tsv` file. |

A table with an `onset` (or equivalent) column is an [**event table**](02_Terminology.md#event-table): each row describes what happened at the time in its `onset` column. Event tables can represent both point events and event processes. The equivalent of the `onset` column in an NWB table is described in [6.6. HED in NWB](#66-hed-in-nwb).

A table without an `onset` or equivalent column is a [**descriptor table**](02_Terminology.md#descriptor-table): each row describes the properties of an entity, such as a participant, session, or sample.

```{admonition} Rules for the annotations of event and descriptor tables.
---
class: tip
---
1. In an event table, the temporal tags `Onset`, `Offset`, `Inset`, `Duration`, and `Delay` MAY be used.
2. In a descriptor table, annotations describe characteristics of the entity. The tags it MUST NOT use are given by the Event table only column of [3.2.8. Reserved tags](./03_HED_formats.md#328-reserved-tags), and the units of `Duration` by [3.2.8.4. `Duration` and `Delay`](./03_HED_formats.md#3284-duration-and-delay).
```

The `Event` tag and the other tags that are recommended for the annotations of an event table are given under "Event structure" in [3.2.9. Annotation semantics](./03_HED_formats.md#329-annotation-semantics).

### 6.2.2. Table structure

Tools find the annotations of a column by the name of the column, so the names have to be unambiguous.

```{admonition} Rules for column names.
---
class: tip
---
1. A column name MUST NOT appear more than once in a table.
2. A column name MUST NOT begin or end with whitespace.
3. A column name MUST NOT be blank, that is, the empty string.
4. Column names are compared exactly as written.

**Note:** These rules apply to every table that carries HED annotations and whose columns have names, however the table is stored. They apply whether a tool refers to the columns by name or by column number.
```

The following table shows how the rules apply in some special cases.

| Case | Result |
| -- | -- |
| Two names that differ only in leading or trailing whitespace, such as `trial` and `trial ` (with a trailing blank) | This is not a repeated name. The name with the whitespace breaks rule 2. |
| A name made only of whitespace | The name is not blank. It breaks rule 2. |
| A first line of a `.tsv` file that ends with a tab | The last column name is blank and breaks rule 3. |
| An empty first line of a `.tsv` file | The file has a single column name, which is blank and breaks rule 3. |

A spreadsheet with no header row has no column names, so these rules do not apply to it.

### 6.2.3. Tabular files

A tabular file is a text file with the extension `.tsv` in which each line represents a row of a table and the cells of a row are separated by tabs. This description conforms to that used by [BIDS](https://bids.neuroimaging.io/).

```{admonition} Rules for the lines of a tabular file.
---
class: tip
---
1. The first line MUST contain a tab-separated list of the column names.
2. A line other than the first MUST NOT be empty, that is, have no characters before its line terminator.
3. A line other than the first MUST have as many tab-separated cells as the first line.
4. The file is encoded in UTF-8.
5. A byte-order mark at the start of the file is not part of the first column name, and the line terminator of the first line (LF or CRLF) is not part of the last column name.

**Note:** These rules do not apply to spreadsheets or to NWB tables.
```

BIDS also has the requirements of rules 1 to 3, and it also requires that a column name not be blank. The following table shows how the rules apply in some special cases.

| Case | Result |
| -- | -- |
| A single line ending at the end of the file | This is allowed. It does not make an empty last line. |
| Two line endings at the end of the file | The last line is empty and breaks rule 2. |
| A line made only of tabs, with as many cells as the first line | This is allowed. It is a row of missing values. |
| A line made only of blanks, in a table with more than one column | The line has one cell and breaks rule 3. |
| A line made only of blanks, in a table with one column | The cell is a value made only of whitespace. This is an error if the column has categorical or value HED annotations (see [6.3.5. Values in annotated columns](#635-values-in-annotated-columns)). |

An error in one line can affect how the rest of the file is read. The following rules say how a validator continues.

```{admonition} Rules for reporting errors in the lines of a tabular file.
---
class: tip
---
1. When a file has an empty line or a line with the wrong number of cells, every such line is reported, and the rows of the file are not validated.
2. An error in the first line of a tabular file must not hide the `HED` column. A tabular file therefore also counts as having a `HED` column when a cell of its first non-empty line is `HED` after leading and trailing whitespace is removed. The file is then validated, and the error in its first line is reported under the rules for column names.
```

### 6.2.4. The `HED` column

A cell of the `HED` column holds the annotation that is written for its row. A row that needs no annotation of its own has `n/a` in this column, as the second row of the go/no-go example does.

```{admonition} Rules for the HED column.
---
class: tip
---
1. The HED strings in a `HED` column MUST be valid HED strings. They may have blanks around their tags.
2. A cell that is a missing value or is made only of blanks gives no annotation.
```

Three things that can be used in a sidecar are not allowed in the `HED` column:

- a `#` placeholder (see [3.2.4. Tags that take values](./03_HED_formats.md#324-tags-that-take-values));
- a definition (see [3.2.8.1. The `Definition` tag](./03_HED_formats.md#3281-the-definition-tag));
- curly braces (see rule 6 of [6.4.2. Curly braces](#642-curly-braces)).

## 6.3. Sidecars

A sidecar contains metadata associated with another data structure. The sidecars that are relevant to HED are associated with tables. They are dictionaries in JSON format, and their top-level keys are of two types:

1. Keys corresponding to the column names of table columns to be annotated.
2. Keys corresponding to other information.

A top-level key together with its value is called an *entry* of the sidecar. In an entry that holds HED information, the value is a dictionary that has the word `"HED"` as a key. There are three kinds of these entries:

| Entry | Used for | Value associated with the `"HED"` key |
| -- | -- | -- |
| Categorical | A column with a small number of distinct values. | A dictionary that gives an annotation for each column value. |
| Value | A column where all rows have the same annotation form. | One annotation with a `#`, which is replaced by the column value of the row. |
| Dummy | Definitions. The key of the entry is not the name of a column. | The definitions used in the annotations. |

A sidecar may also have entries that do not concern HED. These include entries for columns with no `"HED"` key, as well as arbitrary entries whose keys do not correspond to column names in an associated table.

### 6.3.1. Sidecar structure

The following rules apply to all kinds of entries.

```{admonition} Rules for the structure of a sidecar.
---
class: tip
---
1. HED validators assume that a sidecar is in JSON format and that it complies with the [BIDS sidecar](https://bids-specification.readthedocs.io/en/stable/appendices/hed.html) format. A sidecar that is stored in a file is encoded in UTF-8, as BIDS requires of a JSON file.
2. All HED-related entries in a sidecar MUST have `"HED"` as a key in a second-level dictionary. `"HED"` MUST NOT appear as a sidecar key at any other level.
3. The value of a `"HED"` key MUST be a string or a dictionary whose values are strings. The dictionary MAY be empty: such an entry annotates nothing.
4. A top-level sidecar key MUST NOT begin or end with whitespace. The rule applies to every top-level key, whether or not its entry has a `"HED"` key.
5. A top-level sidecar key corresponds to a column name only when the two strings are identical: no trimming, change of case, or other normalization is applied.
6. The sidecar does not have to provide a HED-relevant entry for every table column. Columns with no corresponding sidecar entry, and entries with no `"HED"` key, are skipped when the annotation of a row is assembled.
```

In the go/no-go example, the top-level keys are `"trial_type"` and `"response_time"`. The keys `"Description"`, `"Levels"`, `"Units"`, and `"HED"` are at the second level. The sidecar has no entry for the `onset` and `duration` columns, so these columns contribute nothing to the annotation of a row.

An example of an empty dictionary (rule 3) is `{"trial_type": {"HED": {}}}`.

### 6.3.2. Categorical entries

A categorical entry gives a separate annotation for each of the values in a column. In the go/no-go example, the entry for the `trial_type` column is categorical.

````{admonition} **Example:** The HED annotations of a categorical entry.

```json
{
    "trial_type": {
        "HED": {
            "go": "Sensory-event, Experimental-stimulus, Visual-presentation, (Green, Circle), Go-signal",
            "stop": "Sensory-event, Experimental-stimulus, Visual-presentation, (Red, Circle), No-go-signal"
        }
    }
}
```
````

The complete entry in [6.1. Annotating a table](#61-annotating-a-table) also has a `"Levels"` key. Its dictionary has the same keys, `go` and `stop`, and describes the values in words.

```{admonition} Rules for categorical entries.
---
class: tip
---
1. The top-level key corresponds to a column name in the table.
2. The value associated with the `"HED"` key is a dictionary of HED annotations. The keys of this dictionary are the unique column values.
3. A column value matches a key of the annotation dictionary only when the two strings are identical.
4. A key of the annotation dictionary MUST NOT begin or end with whitespace. Only these keys are checked; the keys of other dictionaries in the entry, such as a BIDS `Levels` dictionary, are not.
5. The annotation dictionary MUST NOT have `n/a` as a key.
6. An annotation is a HED string or `n/a`. It MUST NOT be empty or consist only of blanks.
7. A column value that has no HED annotation is given the annotation `n/a`, which contributes nothing when the annotation of a row is assembled.
8. The entry is not required to have annotations for every possible column value. If a value in the column of the table has no annotation in the entry, a validator reports a warning, not an error.
9. The annotation dictionary may include annotations for values that do not appear in a particular table.
```

Rule 4 finds keys that could never annotate a row. Since values are matched exactly, a key such as `"go "` could only match a column value that ends with a blank, and such a value is itself an error (see [6.3.5. Values in annotated columns](#635-values-in-annotated-columns)).

Rule 7 is the way to say that a value has no annotation on purpose. In `{"trial_type": {"HED": {"go": "Sensory-event", "rest": "n/a"}}}`, the value `rest` has an entry, so the warning of rule 8 is not reported for it.

### 6.3.3. Value entries

A value entry gives one annotation that applies to all of the values in a column. The annotation has a `#` placeholder that stands for the value. In the go/no-go example, the entry for the `response_time` column is a value entry.

````{admonition} **Example:** The HED annotation of a value entry.

```json
{
    "response_time": {
        "HED": "(Delay/# s, (Agent-action, Participant-response, (Press, Mouse-button)))"
    }
}
```
````

For a row in which the `response_time` is `1.435`, the tag `Delay/# s` becomes `Delay/1.435 s`.

```{admonition} Rules for value entries.
---
class: tip
---
1. The top-level key corresponds to a column name in the table.
2. The value associated with the `"HED"` key is a HED string. It is applicable to all values in the table column.
3. The HED string MUST contain exactly one `#` placeholder.
4. The `#` placeholder MUST correspond to a `#` in the HED schema, indicating that the parent tag (also included in the annotation) expects a value.
5. The `#` of a `Def-expand` tag and the `#` in the inner group of the same `Def-expand` group are one placeholder.
6. The placeholder may be followed by a unit. The validator then checks that the unit is consistent with the unit class of the corresponding `#` in the schema. The unit is not mandatory.
7. When the annotation of a row is assembled, the column value of the row is substituted for the `#` exactly as written.
```

Because of rule 3, the annotation of a value entry is never `n/a`. A value column that has no annotation has no `"HED"` key.

An example of rule 5 is `(Def-expand/Acc/#, (Acceleration/# m-per-s^2, Red))`, which contains exactly one placeholder.

### 6.3.4. Dummy entries

A dummy entry does not annotate a column. It is a place for the [definitions](02_Terminology.md#definition-) that are used in the annotations of the sidecar and of the table. The following dummy entry defines the beep of the go/no-go example.

````{admonition} **Example:** A dummy entry with a dictionary of definitions.

```json
{
    "definitions": {
        "HED": {
            "beep_def": "(Definition/PhoneBeep, (Sensory-event, Incidental, Auditory-presentation, Beep))"
        }
    }
}
```
````

If this entry is added to the sidecar, the `HED` column of the first row can have `Def/PhoneBeep` instead of the full annotation of the beep.

The names `definitions` and `beep_def` are chosen by the annotator. The definitions can also be given as a single HED string.

````{admonition} **Example:** A dummy entry with a single HED string.

```json
{
    "definitions": {
        "HED": "(Definition/PhoneBeep, (Sensory-event, Incidental, Auditory-presentation, Beep))"
    }
}
```
````

```{admonition} Rules for dummy entries.
---
class: tip
---
1. The top-level key MUST NOT correspond to a column name in the table.
2. The value associated with the `"HED"` key is a dictionary of HED annotations or a single HED string.
3. The keys of the annotation dictionary are arbitrary labels, not column values.
4. Each annotation holds only definition groups.
5. A dummy entry that is a single HED string is not a value entry: the placeholder requirement of value entries does not apply to it.
```

Where definitions may appear in a sidecar is stated in [3.2.8.1. The `Definition` tag](./03_HED_formats.md#3281-the-definition-tag). The name of a definition may also be the name of a tag in the schema: `(Definition/Beep, (Auditory-presentation, Beep))` is permitted.

See [5.4. A complete example](05_Advanced_annotation.md#54-a-complete-example) for a sidecar whose definitions are used with `Onset` and `Offset`.

### 6.3.5. Values in annotated columns

A sidecar also has consequences for the table. A value in an annotated column is either looked up in an annotation dictionary or substituted for a `#`, and both require that the value be written correctly.

```{admonition} Rules for the values in columns with annotations.
---
class: tip
---
1. In a column with categorical or value annotations, a value MUST NOT begin or end with whitespace. This includes a value made only of whitespace and an `n/a` with whitespace before or after it.
2. In a column with a value annotation, the string obtained by substituting the value for the `#` in the annotation MUST be a valid HED string.
3. Each rule is checked column by column before the annotations of the rows are assembled, and rule 1 is checked before rule 2.
4. Rule 2 applies to every row, whether or not the assembled annotation of the row uses the column.
5. Missing values are not checked.

**Note:** A column with categorical or value annotations is a column whose sidecar entry has a `"HED"` key. These rules do not apply to columns that have no HED annotations.
```

Values are used exactly as written, so a value with extra whitespace would match no annotation key or would be substituted with its whitespace.

An example of rule 4 is a column that appears only in the curly braces of an annotation that the row does not select. The value of the column in that row is still checked.

## 6.4. Processing a table

After the individual HED tags and HED strings have been processed, the annotations of a table are put together in two steps: first within each row, and then across the rows.

### 6.4.1. Table row processing

In **table row processing**, the HED strings associated with a row are assembled into an overall annotation for the row.

```{admonition} Rules for table row processing.
---
class: tip
---
1. After the individual HED tags and HED strings of a table and its sidecar have been processed, the HED strings associated with each row MUST be assembled into an overall annotation for the row.
2. The definitions from every source allowed by [3.2.8.1. The `Definition` tag](./03_HED_formats.md#3281-the-definition-tag) MUST be gathered before the rows are assembled, so that every `Def` tag and `Def-expand` group is checked against all of them.
```

The annotation of a row is assembled by the following procedure.

```{admonition} Procedure for assembling the annotation of a row.
---
class: tip
---
1. Start with an empty result list.
2. List the columns that have HED annotations in the sidecar and whose names do not appear in the curly braces of other annotations.
3. For each column in this list, look up the annotation for the row in the sidecar. Replace a `#` with the value in the column. Replace each column name in curly braces, including the braces, with the annotation of that column for the row (see [6.4.2. Curly braces](#642-curly-braces)). Add the annotation to the result list.
4. If the row has an annotation in the `HED` column, and `HED` does not appear in curly braces in the sidecar, add that annotation to the result list.
5. Join the entries of the result list with commas.

**Note:** Missing values are skipped in every step.
```

For the first row of the go/no-go example, the result list has three entries:

| Column | Value | Annotation added to the result list |
| -- | -- | -- |
| `trial_type` | `go` | `Sensory-event, Experimental-stimulus, Visual-presentation, (Green, Circle), Go-signal` |
| `response_time` | `1.435` | `(Delay/1.435 s, (Agent-action, Participant-response, (Press, Mouse-button)))` |
| `HED` | the annotation itself | `(Sensory-event, Incidental, Auditory-presentation, Beep)` |

Joined with commas, these entries are the assembled annotation shown in [6.1. Annotating a table](#61-annotating-a-table). In the second row, only the `trial_type` column has an annotation to add.

The annotations of the different columns are at the top level of the assembled annotation. What it means for tags and groups to be at the same level is described in [3.2.7.1. Parentheses and order](./03_HED_formats.md#3271-parentheses-and-order).

Some tags may appear only once in an assembled annotation.

```{admonition} Rules for unique tags.
---
class: tip
---
1. If a tag in the HED schema has the `unique` attribute, an assembled annotation MUST NOT contain more than one occurrence of that tag and its descendants, taken together.
2. The `unique` attribute is inherited, so a descendant of a unique tag is itself unique.
3. In an event table, rule 1 applies to the joined annotation of each event marker (see [6.4.4. Table-level processing](#644-table-level-processing)), and in a descriptor table to the annotation of each row.
```

For example, if `A` has the `unique` attribute, `A, A` and `A, A/B` are errors. Currently, only `Event-context` has the `unique` attribute.

### 6.4.2. Curly braces

Joining annotations with commas is not always enough. Suppose that the go/no-go experiment has two buttons, and that the event table has a `button` column with the button that was pressed.

```{admonition} **Example:** Excerpt from an event table with a button column.

| onset | duration | trial_type | response_time | button | HED |
| -- | -- | -- | -- | -- | -- |
| 1.2 | 0.6 | go | 1.435 | left | `(Sensory-event, Incidental, Auditory-presentation, Beep)` |
| 5.6 | 0.6 | stop | n/a | n/a | n/a |

```

If the sidecar annotates `left` as `(Left, Mouse-button)`, this group is added to the annotation of the row as a separate item. Nothing then connects the left button with the press, and the group is not even at the time of the press, because it is outside the `Delay` group.

Curly braces solve this problem. A column name in curly braces in the annotation of one column marks the place where the annotation of another column goes.

````{admonition} **Example:** Sidecar entries that use curly braces.

```json
{
    "response_time": {
        "HED": "(Delay/# s, (Agent-action, Participant-response, (Press, {button})))"
    },
    "button": {
        "HED": {
            "left": "(Left, Mouse-button)",
            "right": "(Right, Mouse-button)"
        }
    }
}
```
````

When the annotation of the first row is assembled, `{button}` is replaced by `(Left, Mouse-button)`. The `trial_type` entry is the same as before.

```{admonition} **Example:** Assembled annotation for the first row of the table with a button column.

> `Sensory-event, Experimental-stimulus, Visual-presentation, (Green, Circle), Go-signal,`\
> `(Delay/1.435 s, (Agent-action, Participant-response, (Press, (Left, Mouse-button)))),`\
> `(Sensory-event, Incidental, Auditory-presentation, Beep)`
```

```{admonition} Rules for curly braces notation in sidecars.
---
class: tip
---
1. The item within the curly braces MUST either be the word `HED` or the name of another HED-annotated column within the sidecar.
2. The HED annotation for the column in curly braces directly replaces the curly braces and their contents in the target annotation.
3. During assembly of a HED annotation for an event, if an `n/a` or blank value appears in a curly brace column, the curly brace expression including the curly braces as well as any extra parentheses or commas are removed. Values in a curly brace column are validated as stated in [6.3.5. Values in annotated columns](#635-values-in-annotated-columns).
4. A sidecar column name MUST NOT both appear in curly braces and have an annotation that uses curly braces (to prevent circular references).
5. Curly braces MUST NOT appear in a `Definition` or an `Event-context` group, and MUST NOT name an entry that holds a definition.
6. Curly braces MUST NOT appear in the `HED` column of a table.
7. Curly braces MUST NOT be nested.
8. A pair of curly braces MUST appear syntactically as a tag. Curly braces MUST NOT appear as part of another tag, such as the value that replaces the placeholder of a tag (`Label/{b}`).
9. The group rules of a structural reserved tag (its anchor, the number of inner groups, and the tags allowed beside it, see [3.2.8. Reserved tags](./03_HED_formats.md#328-reserved-tags)) are checked on the assembled annotation. A sidecar entry such as `(Duration/#, {stim_desc})` is valid when each annotation of `stim_desc` supplies the required inner group.
10. A sidecar annotation with curly braces is valid only if it is valid when the annotations of each referenced column are substituted, one referenced column at a time, whether or not a table uses the substituted values.
11. If a column referenced in curly braces in the sidecar is not a column of the associated table, a validator reports a warning, not an error.

**Note:** The notation is defined here for BIDS sidecars, but it applies to any tabular container whose per-row annotation is assembled from named columns in the same way: a column-level annotation (a value template or a categorical mapping) may reference another HED-annotated column of the same table, or `HED` for the table's per-row HED column. The same rules apply.
```

In the example, `button` appears in curly braces, so by rule 4 its own annotations cannot use curly braces. If a row has a `response_time` but its `button` is `n/a`, rule 3 removes `{button}` and leaves `(Press)`.

### 6.4.3. Checking curly braces in a sidecar

Rule 10 of [6.4.2. Curly braces](#642-curly-braces) is checked on the sidecar alone, without a table. A validator tries out what each annotation with curly braces can become.

```{admonition} Rules for checking curly braces in a sidecar.
---
class: tip
---
1. For each annotation with curly braces, a validator MUST check these substitutions:
   - **One referenced column at a time.** Each annotation of that column is substituted for its reference, and every other reference is removed as in rule 3 of [6.4.2. Curly braces](#642-curly-braces).
   - **No column.** All references are removed.
2. A substitution with no reference removed gets every check. This happens only when the annotation references a single column.
3. Every other substitution is checked only for repeated expressions.
4. A value column's template is substituted with its `#` unfilled, and a `{HED}` reference is always removed.
5. The number of `#` placeholders is checked on each sidecar entry as written, not on a substitution, and a tag with an unfilled `#` is never counted as repeating another tag.
6. A column referenced more than once counts as one column.
7. Errors that this check does not find are reported when a row is assembled.
8. A validator MAY also check combinations of referenced columns in the sidecar.
```

The reason for rule 3 is that the annotation may rely on the removed columns being filled. The reason for rule 5 is that the values are not known.

The following examples show the result of the check:

- `(Red, {color})` is invalid if any annotation of `color` is `Red`, since it gives `(Red, Red)`, even when no file uses that value.
- `(Red, {color}), (Red)` and `(Red, {HED}), (Red)` are invalid, since removing the reference leaves `(Red), (Red)`.
- `(Label/#, {b})`, where the value column `b` is annotated `Label/#`, is valid: the substitution `(Label/#, Label/#)` has two placeholders and two equal tags, but a row with `left` and `right` gives `(Label/left, Label/right)`. A row whose two values are equal fails when it is assembled.
- `(Duration/#, {stim_desc})` is valid if every annotation of `stim_desc` supplies the inner group. A row whose `stim_desc` is `n/a` fails when it is assembled because `Duration` requires an inner group.

The errors of rule 7 are those that need two or more referenced columns filled (the repeat in `({color}, {shade})` when both give `Red`), those that depend on a row's values, and those that need the whole row, such as `unique` tags or reserved tags.

### 6.4.4. Table-level processing

HED allows annotations that relate the rows of a table to each other. For example, an `Onset` in one row and an `Offset` in a later row mark the start and the end of the same event process. It is therefore not enough to validate the annotation of each row by itself. Processing generally requires that the annotations of all the rows be assembled, so that their consistency can be checked.

The rows of an event table are related by their times, not by their positions in the table.

```{admonition} Rules for the times of the rows in an event table.
---
class: tip
---
1. **Time of a row.** The time of a row is the value in its `onset` column, or in the equivalent column (see [6.2.1. Event and descriptor tables](#621-event-and-descriptor-tables)). A negative number is a time like any other.
2. **Numbers.** An `onset` value is a number when, with any spaces before and after it removed, it is a valid `numericClass` value (see [A.1.3. Value classes](./Appendix_A.md#a13-value-classes)).
3. **Rows without a time.** A row whose `onset` value is not a number (`n/a`, an empty cell, or any other text) has no time and takes no part in the order of the rows. Its annotation MUST NOT contain `Onset`, `Offset`, `Inset`, or `Delay`, but it MAY contain `Duration`. The rest of its annotation is validated as in any other row.
4. **Order of the rows.** The rows need not be in time order. If the time of a row is earlier than the time of a row above it, the table is valid, but a validator reports a warning, once for the table.
5. **Rows with equal times.** Rows whose times are equal as numbers form one event marker. Two times are equal when they differ by no more than `1e-9` seconds. Rows are grouped in increasing order of time: a row belongs to an event marker when its time equals the earliest time of that marker. A row without a time is never joined with another row.
```

The numbers of rule 2 are those of the BIDS number format: `1.5`, `-2`, and `1e-3` are numbers, but `0x10`, `Infinity`, and `1_000` are not. By rule 5, `1.0` and `1.00` are the same time.

```{admonition} Rules for checking an event table.
---
class: tip
---
1. A validator MUST check the rules of [3.2.8.3. `Onset`, `Offset`, and `Inset`](./03_HED_formats.md#3283-onset-offset-and-inset) over the whole table. `Onset`, `Offset`, and `Inset` groups are matched by their times.
2. The rules apply to one table at a time: an event process that starts in one table cannot end in another.
3. The assembled annotations of the rows of an event marker are joined, in row order, with commas. The joined annotation is checked as one assembled annotation, so the rules for repeated expressions ([3.2.7.4. Repeated expressions](./03_HED_formats.md#3274-repeated-expressions)) and for unique tags ([6.4.1. Table row processing](#641-table-row-processing)) apply to it.
```

In the following version of the go/no-go event table, the beep has a row of its own, at the same time as the circle.

```{admonition} **Example:** Two rows of an event table with the same time.

| onset | duration | trial_type | response_time | HED |
| -- | -- | -- | -- | -- |
| 1.2 | 0.6 | go | 1.435 | n/a |
| 1.2 | n/a | n/a | n/a | `(Sensory-event, Incidental, Auditory-presentation, Beep)` |

```

The two rows form one event marker. Their joined annotation is the same as the assembled annotation of the first row in [6.1. Annotating a table](#61-annotating-a-table).

The parentheses around the annotation of the beep are needed here. Without them, the joined annotation would have `Sensory-event` twice at the top level, which is a repeated expression.

## 6.5. HED in BIDS

[BIDS](https://bids.neuroimaging.io/) (Brain Imaging Data Structure) is a widely adopted standard, with supporting tools, for organizing and describing brain imaging and behavioral data. HED has been incorporated into the BIDS standard as the mechanism for annotating BIDS tabular files. HED information appears in three places in a BIDS dataset: the dataset description gives the HED version, the sidecars give annotations that apply to many rows of a table, and the `HED` column of a table gives annotations that are written for individual rows.

The [BIDS validator](https://github.com/bids-standard/bids-validator) validates the HED annotations in a dataset by calling the [hed-validator](https://www.npmjs.com/package/hed-validator) package, which is developed in the [hed-javascript](https://github.com/hed-standard/hed-javascript) repository. The [hedtools](https://pypi.org/project/hedtools/) Python package can also validate the HED annotations in a BIDS dataset and assemble the annotations of its tables for analysis.

For more examples, see the [How HED works in BIDS](https://www.hedtags.org/hed-resources/BidsAnnotationQuickstart.html#how-hed-works-in-bids) tutorial.

### 6.5.1. HED version in BIDS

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

### 6.5.2. HED in BIDS tables

A BIDS table is a tabular structure with column names. BIDS tables are stored on disk as tab-separated value files with extension `.tsv`. HED's rules for tables are stated in [6.2. Tables and tabular files](#62-tables-and-tabular-files).

BIDS specifies which tables (tabular files) can have a `HED` column in the [tabular data](https://github.com/bids-standard/bids-specification/tree/master/src/schema/rules/tabular_data) section of the BIDS schema. BIDS `1.11.2` allows a `HED` column in the following table types:

| File | Table type | A row represents |
| -- | -- | -- |
| `events.tsv` | Event table | An event marker on the timeline of a data recording. |
| `participants.tsv` | Descriptor table | Metadata about one participant. |
| `sessions.tsv` | Descriptor table | Metadata about one session. |
| `scans.tsv` | Descriptor table | Metadata about one recording file. |
| `beh.tsv` | Descriptor table | A measurement not associated with an `onset`. |
| `phenotype/xxx.tsv` | Descriptor table | A measurement from a particular participant. |

**Event tables.** Currently the only event tables in BIDS are in `*_events.tsv` files. BIDS requires the first two columns of an event table be `onset` and `duration`, respectively. The `onset` is the time in seconds of an event marker relative to the start of its corresponding data recording, while the `duration` represents the duration in seconds of some aspect of the event. The remaining columns are optional.

The `duration` column has no HED meaning of its own: it is not a `Duration` tag and does not end an event process. It contributes to a row's annotation only through a sidecar entry that annotates it, for example `"duration": {"HED": "(Duration/# s, (Sensory-event))"}`.

**Descriptor tables.** The following example is a descriptor table with a `HED` column.

```{admonition} **Example:** A BIDS participants.tsv table with a HED column.

| participant_id | age | sex | handedness | HED |
| -- | -- | -- | -- | -- |
| sub-01 | 34 | M | right | `Age/34 years, Male, Right-handed, Experimental-note/Wears glasses` |
| sub-02 | 28 | F | right | `Age/28 years, Female, Right-handed` |
| sub-03 | 33 | F | left | `Age/33 years, Female, Left-handed` |

```

The BIDS `participants.tsv` holds a descriptor table. It does not convey information about events, but rather items -- in this case participants in the experiment. BIDS requires the first column of a `participants.tsv` file to be `participant_id` and the file to have exactly one row for each participant.

In this example, the `HED` column annotates each participant with the information in the `age`, `sex`, and `handedness` columns of the row. The annotation in the first row ends with a note that the participant wears glasses, which is not in any other column. If the `age`, `sex`, and `handedness` columns were annotated in a sidecar, as described in [6.3. Sidecars](#63-sidecars), only the note would need to be in the `HED` column.

**Files without column headers.** BIDS also has tabular files that hold continuous timeseries data, such as the motion capture `_motion.tsv` files and the compressed `_physio.tsv.gz` and `_stim.tsv.gz` files. These files may not have column headers, but rather use other files to define the column names. The BIDS specification does not currently list a `HED` column for these files.

### 6.5.3. HED in BIDS sidecars

JSON sidecars are an integral part of BIDS and are used to associate metadata with data files. HED's rules for sidecars are stated in [6.3. Sidecars](#63-sidecars).

A single sidecar can apply to many files: as stated in the BIDS [inheritance principle](https://bids-specification.readthedocs.io/en/stable/common-principles.html#the-inheritance-principle), a sidecar placed higher in the dataset applies to the files below it that have matching names. For example, a single `task-gonogo_events.json` file at the top level of a dataset can annotate the event tables of all the participants who performed that task.

## 6.6. HED in NWB

[NWB](https://www.nwb.org/) (Neurodata Without Borders) is a data standard for neurophysiology data that stores the data of one recording session in a single file. The [ndx-hed](https://github.com/hed-standard/ndx-hed) extension for NWB allows HED annotations to be used with NWB. See [HED integration for NWB](https://www.hedtags.org/ndx-hed) for tutorials and documentation details.

An NWB table is a `DynamicTable`. It may have columns of type `TimestampVectorData`, and an NWB `EventsTable` requires such a column with the name `timestamp`.

```{admonition} Rules for NWB tables.
---
class: tip
---
1. In NWB the equivalent of the `onset` column is a `TimestampVectorData` column named `timestamp`. A `DynamicTable` that has such a column is an event table, and the column is assembled as an `onset` column.
2. A `TimestampVectorData` column with any other name is an ordinary column, which does not make the table an event table and is not assembled as `onset`.
3. The rules for column names in [6.2.2. Table structure](#622-table-structure) apply to an NWB `DynamicTable`. They apply to the names under which the columns are assembled, which may differ from the names in the file.
```

An example of rule 2 is a column with the offset time of a stimulus.

An example of rule 3 is an NWB table that has a `TimestampVectorData` column named `timestamp` and also a separate column named `onset`. The table has two columns assembled as `onset`, which HED treats as a repeated name.

NWB requires column names to be unique, but it accepts some names that HED does not:

- NWB accepts an empty column name, which HED treats as a blank name.
- NWB accepts names that differ only in leading or trailing whitespace, such as `onset` and ` onset` (with a leading blank). HED treats the name with the whitespace as an error.

## 6.7. Tool requirements

The following requirements apply to tools that use HED annotations.

```{admonition} Tool requirement for validation.
---
class: tip
---
1. In general, tools SHOULD either explicitly call HED validation to assure that HED annotations are valid or SHOULD make explicit that they assume the HED has already been validated.
```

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

Definitions and temporal scope make the validation and processing of tables more complex.

```{admonition} Tool requirements for tables.
---
class: tip
---
1. HED validators MUST check the rules of [6.4.4. Table-level processing](#644-table-level-processing) across all rows of a table.
2. Tools SHOULD make explicit whether they support event tables with temporal scope or only descriptor tables.
3. Tools that support temporal scope SHOULD make explicit whether they insert rows in an event table at the times given by `Delay` tags and at the ends of the event processes given by `Duration` tags. If a tool does not, analysts can first use another HED tool to add these rows.
```
