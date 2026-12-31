# 5. Advanced annotation

This chapter describes HED annotations that go beyond the point-event model of [Chapter 4: Basic event annotation](04_Basic_annotation.md). It covers definitions, events that extend over time, event streams, and the annotation of the experimental design.

## 5.1. Creating definitions

Often researchers have a standard setup using the same event codes with particular meanings for their experiments. The `Definition` tag allows researchers to create a name to represent a group of tags and then use the name in place of these tags when annotating data. These shortcuts enable reuse, making annotation easier and reducing the chance of errors.

Another important role of definitions is to provide the structure for implementing temporal scope as introduced in [5.3. Temporal scope](#53-temporal-scope).

A **HED definition** is a tag group that includes one `Definition` tag whose required child value is the definition's name. Its form is stated in [3.2.8.1. The `Definition` tag](./03_HED_formats.md#3281-the-definition-tag). The following summarizes the syntax of HED definitions, where *xxx* is the name of the definition and *(definition-content)* is a tag group holding the definition's contents.

```{admonition} Syntax summary for HED definitions.
---
class: tip
---
**Forms:**
 ~ *(Definition/xxx)*
 ~ *(Definition/xxx, (definition-content))*
 ~ *(Definition/xxx/#, (definition-content))*

**Notes:**
- A definition without a *(definition-content)* group is sometimes used as a general purpose definition for anchoring `Onset` groups with varying content.
- When a definition has a `#` placeholder, its content MUST have exactly one HED tag that has a `#` child.
```

The following example defines the *PlayMovie* term.

```{admonition} **Example:** *PlayMovie* defines the playing of a movie on a computer screen.

> *(Definition/PlayMovie, (Sensory-event, Experimental-stimulus, Visual-presentation, Movie, Computer-screen))*
```

The next example gives a definition that uses a placeholder representing a presentation rate to annotate events in which a presentation rate is varied at random. Usually the specific value substituted for the `#` will come from one of the columns in an event table.

```{admonition} **Example:** Use definition with placeholder to annotate a variable presentation rate.

> *(Definition/PresentationRate/#, (Visual-presentation, Experimental-stimulus, Temporal-rate/#))*
```

The rules for where definitions may appear and how they are used in annotations are stated in [3.2.8. Reserved tags](./03_HED_formats.md#328-reserved-tags) and [3.2.8.1. The `Definition` tag](./03_HED_formats.md#3281-the-definition-tag).

Tools gather the definitions before HED annotations are assembled, as stated in [3.2.10.3. Event-level processing](./03_HED_formats.md#32103-event-level-processing). These definitions may be given in JSON sidecars or provided externally.

The validation checks made by HED validators when assembling and processing definitions are summarized in [Appendix B: HED errors](Appendix_B.md#b-hed-errors). In addition to syntax checks, which occur in early processing passes, HED validators check that a definition name is not defined twice with different contents.

## 5.2. Using definitions

This section describes how to use definitions to assist in annotation.

### 5.2.1. The `Def` tag

When a definition name such as `PlayMovie` or `PresentationRate` is used in an annotation, the name is prefixed by the `Def` tag to indicate that the name represents a defined name. In other words, `Def/PlayMovie` stands for the tags `(Sensory-event, Experimental-stimulus, Visual-presentation, Movie, Computer-screen)`.

```{admonition} Syntax summary for the <code>Def</code> tag.
---
class: tip
---
**Forms:**
 ~ *Def/xxx*
 ~ *Def/xxx/yyy*

 **Note:** Here *xxx* is the name of the definition and *yyy* is the value substituted for the definition's placeholder (`#`), if it has one.

```

The following example shows how `Def` is used in annotation.

```{admonition} **Example:** Use <code>Def/PresentationRate</code> to annotate a presentation rate of 1.5 Hz.

> *Def/PresentationRate/1.5 Hz*
```

### 5.2.2. The `Def-expand` tag

The `Def-expand` tag gives the expanded form of a `Def` tag.

```{admonition} Syntax summary for the <code>Def-expand</code> tag.
---
class: tip
---
**Forms:**
 ~ *(Def-expand/xxx)*
 ~ *(Def-expand/xxx, (definition-content))*
 ~ *(Def-expand/xxx/yyy, (definition-content))*

 **Note:** The *(definition-content)* holds the definition's contents with *yyy* substituted for the placeholder.
```

The following example shows how the `Def-expand` group appears in an annotation after a tool expands its `Def`.

```{admonition} **Example:** The expanded tag string for <code>Def/PresentationRate/1.5 Hz</code>.

> *(Def-expand/PresentationRate/1.5 Hz, (Visual-presentation, Experimental-stimulus, Temporal-rate/1.5 Hz))*
```

**Annotators should not use `Def-expand` directly.** During analysis, tools may replace a `Def` with its equivalent `Def-expand` group. The group keeps the definition's name together with its contents to facilitate searching and other types of analysis. Tools may also offer the option of direct substitution of the definition contents without retaining the association with the definition's name.

Unlike the `Def` tag, a `Def-expand` tag is written in a group with the definition's contents; the rules are stated in [3.2.8.2. `Def` and `Def-expand` tags](./03_HED_formats.md#3282-def-and-def-expand-tags).

## 5.3. Temporal scope

Events are often modeled as instantaneous occurrences that occur at single points in time (i.e., point events). In reality, many events unfold over extended time periods. Such an event is called an [**event process**](02_Terminology.md#event-process), and the interval between its start and its end is called its [**temporal scope**](02_Terminology.md#temporal-scope). HED events are assumed to be point events unless they are given an explicit temporal scope. HED annotations are used in two types of tables. An [**event table**](02_Terminology.md#event-table) has an `onset` column or its equivalent, and each row describes what happened in the recording at the time given in that column. A [**descriptor table**](02_Terminology.md#descriptor-table) has no such column: each row describes the properties of an entity, such as a participant or a sample. Temporal scope applies only to an event table, because the start and the end of an event process are times in the recording, and the rows of a descriptor table are not associated with times in the recording. A `Duration` tag may also appear in a descriptor table, where it describes the entity and does not define an event process.

Some events, such as the setup and initiation of the environmental controls for an experiment, may have a temporal scope that spans the entire data recording. Other events, such as the playing of a movie clip or a participant performing an action in response to a sensory presentation, may last for seconds or minutes. Temporal scope captures the effects of these event processes in a machine-actionable manner.

HED has two distinct mechanisms for expressing temporal scope: `Onset`/`Offset` and `Duration`. The `Delay` tag can be used with either mechanism to move an event initiation to a later time than the time marker at which it appears. Tools can transform between one representation and the other. However, transforming from the `Duration` representation to the `Onset`/`Offset` representation may require adding rows (time markers) in the event table.

The mechanisms for temporal scope are summarized in the following table and discussed in more detail in the following sections.

| Tag | Meaning | Usage |
| -- | -- | -- |
| `Onset` | Start of an event process. | Used with a `Def` tag anchor. The event process starts at the current event marker unless `Delay` is included. The corresponding end is marked using `Onset` or `Offset` with same anchor. |
| `Offset` | End of an event process. | Used with a `Def` tag anchor. Marks the end of the process started by an `Onset` with the same anchor. |
| `Inset` | An intermediate point of an event process. | Used with a `Def` tag anchor. Marks a point of the process started by an `Onset` with the same anchor. |
| `Duration` | Duration of an event process. | Doesn't use a definition anchor. The event process starts at the current event marker unless `Delay` is included. If `Delay` is included, start = current marker + delay. The offset = start + duration. |
| `Delay` | Delayed time of a time marker. | Doesn't need a definition anchor of its own. May be used with `Onset`, `Inset`, `Offset` or `Duration`. If not grouped with other temporal tags, it moves a point event by the delay amount. Commonly used to express response time relative to the stimulus time marker. |

The rules for these tags are stated in [3.2.8. Reserved tags](./03_HED_formats.md#328-reserved-tags).

### 5.3.1. Using `Onset` and `Offset`

The most direct HED method of specifying event processes combines `Onset` and `Offset` tags with defined names. Using this method, each event process is marked by a time marker at its start and another at its end. An event process that is still ongoing at the end of the event table has no end marker.

The starting time marker of an event process is tagged by a `(Def/xxx, Onset)` or `(Def/xxx/yyy, Onset)` where *xxx* is the definition name and *yyy* is the value substituted for the placeholder. The value is required when the definition has a placeholder and is not allowed otherwise. The `Def/xxx` is said to **anchor** the `Onset` (and similarly for `Offset`). By anchor, we mean that tools use the anchors to determine where each event process begins and ends. If the definition has a placeholder, different substitutions of the placeholder anchor distinct event processes.

The `Onset` tag group may contain an additional internal tag group in addition to the anchor `Def` tag. This internal tag group usually contains annotations specific to this instance of the event process.

The end of the event process is marked either by an `Offset` group or by another `Onset` group with the same anchor, including the same placeholder value. Such an `Onset` also starts a new event process. A `Delay` tag can be included in an `Onset` or `Offset` group to move the start or end of the event process to a later time, as discussed in [5.3.4. Using `Delay`](#534-using-delay).

```{admonition} Syntax summary for <code>Onset</code> and <code>Offset</code>.
---
class: tip
---
**Forms:**
 ~ *(Def/xxx, Onset, (tag-group))*
 ~ *(Def/xxx/yyy, Onset, (tag-group))*
 ~ *(Def/xxx, Offset)*
 ~ *(Def/xxx/yyy, Offset)*

**Notes:**
- The *(tag-group)* is the optional internal tag group.
- In a sidecar template, *yyy* may be `#`, which is replaced by the column value when a row is assembled.
- A `Def-expand` tag group can also anchor the `Onset` and `Offset` groups, but this should only be used by tools needing the actual definition content during processing.
```

A definition such as the `PlayMovie` definition of [5.1. Creating definitions](#51-creating-definitions) just defines the playing of a movie clip on the screen. It does not become an event process until it is used to anchor an `Onset` group. The optional tag group might include tags identifying which clip is playing in this instance. This syntax allows one definition name to be used to represent the playing of different clips. However, because the clips have the same anchor, they cannot overlap.

```{admonition} **Example:** The playing of a Star Wars clip using *PlayMovie* with an internal tag group.

> [event 1]\
> *(Def/PlayMovie, Onset, (Media-clip, ID/StarWars_3284))*

>         .... [intervening events while the Star Wars movie clip is playing] ....

> [event n]\
> *(Def/PlayMovie, Offset)*
```

Here the `Def/PlayMovie` "anchors" the temporal scope, and an `Offset` or another `Onset` with the anchor `Def/PlayMovie` indicates that the previous movie has ended. The `ID` tag identifies the particular movie but does not affect the `Onset`/`Offset` determination.

If movies can play at the same time, each movie needs its own anchor. The following example defines the *PlayConcurrentMovie* term, which has a placeholder for the ID of the movie, thereby defining a separate type of event process for each movie.

```{admonition} **Example:** *PlayConcurrentMovie* defines the playing of a movie that may overlap with other movies.

> *(Definition/PlayConcurrentMovie/#, (Sensory-event, Experimental-stimulus, Visual-presentation, (Movie, ID/#), Computer-screen))*
```

The value substituted for the `#` is the ID of the movie and is part of the anchor, so `Def/PlayConcurrentMovie/StarWars_3284` and `Def/PlayConcurrentMovie/ForrestGump_5291` anchor different event process types. An internal tag group is not needed to identify the movie. The `Sensory-event` tag is in the definition rather than beside the `Onset` or `Offset` group, so that one movie can end at the same time as another starts without repeating the tag.

```{admonition} **Example:** The overlapping playing of Star Wars and Forrest Gump using *PlayConcurrentMovie*.

> [event 1]\
> *(Def/PlayConcurrentMovie/StarWars_3284, Onset)*

>         .... [The Star Wars movie clip is playing] ....

> [event n1]\
> *(Def/PlayConcurrentMovie/ForrestGump_5291, Onset)*

>         .... [Both Star Wars and Forrest Gump are playing] ....

> [event n2]\
> *(Def/PlayConcurrentMovie/StarWars_3284, Offset)*

>         .... [Just Forrest Gump is playing] ....

> [event n3]\
> *(Def/PlayConcurrentMovie/ForrestGump_5291, Offset)*
```

### 5.3.2. Using `Inset`

The `Inset` tag group marks an intermediate point of an ongoing event process started by an `Onset` (see [3.2.8.3. `Onset`, `Offset`, and `Inset`](./03_HED_formats.md#3283-onset-offset-and-inset)). Like the `Offset`, the `Inset` tag is anchored by a `Def` tag or `Def-expand` tag group that is the anchor of an ongoing `Onset`.

The `Inset` tag group may contain an additional internal tag group in addition to the anchor `Def` tag. This internal tag group usually contains annotations specific to that point of the event process.

```{admonition} Syntax summary for <code>Inset</code>.
---
class: tip
---
**Forms:**
 ~ *(Def/xxx, Inset, (tag-group))*
 ~ *(Def/xxx/yyy, Inset, (tag-group))*

**Note:** The *(tag-group)* is the optional internal tag group.
```

In the following example, an `Inset` marks the point at which the second scene of a movie clip starts. The `Inset` does not end the event process: the movie is playing until the `Offset`.

```{admonition} **Example:** Marking the start of a scene while a Star Wars clip is playing.

> [event 1]\
> *(Def/PlayMovie, Onset, (Media-clip, ID/StarWars_3284))*

>         .... [The Star Wars movie clip is playing] ....

> [event n1]\
> *(Def/PlayMovie, Inset, (ID/Scene_2))*

>         .... [The Star Wars movie clip is still playing] ....

> [event n2]\
> *(Def/PlayMovie, Offset)*
```

### 5.3.3. Using `Duration`

The `Duration` tag is an alternative method for specifying an event process. The event process starts at the time of the event marker in whose annotation the `Duration` tag appears, or later if the group also contains `Delay`. The end of the temporal scope is implicit and may not coincide with an actual event appearing in the recording. Instead, tools calculate when the scope ends (i.e., the event offset) by adding the value of the duration to the start time of the event process.

```{admonition} Syntax summary for <code>Duration</code>.
---
class: tip
---
**Forms:**
 ~ *(Duration/xxx, (tag-group))*
 ~ *(Duration/xxx, Delay/yyy, (tag-group))*

**Note:** Here *xxx* is the duration, *yyy* is the delay, and *(tag-group)* describes the event process.
```

`Duration` tags do not use a definition anchor. The rules for `Duration` groups are stated in [3.2.8. Reserved tags](./03_HED_formats.md#328-reserved-tags).

If the group also contains `Delay`, the event process ends at the time of the event marker plus the delay plus the duration.

Several event processes defined by `Duration` tag groups may appear in the annotations associated with the same event marker.

```{admonition} **Example:** Use the <code>Duration</code> tag to annotate the playing of a 2-s movie clip of Star Wars.

> *(Duration/2 s, (Sensory-event, Experimental-stimulus, Visual-presentation, (Movie, ID/StarWars)))*
```

The units that a `Duration` value may use in an event table and in a descriptor table are stated in [3.2.8.4. `Duration` and `Delay`](./03_HED_formats.md#3284-duration-and-delay).

The `Duration` tag is convenient because its use does not require a definition. However, the end of an event process defined with `Duration` is not marked by an explicit event in the data recording. This has distinct disadvantages for analysis if the offset is expected to elicit a neural response, which is the case for many events involving visual or auditory presentations.

### 5.3.4. Using `Delay`

The `Delay` tag indicates that the event or marker described by its tag group occurs at a later time than the current event marker. `Delay` itself does not need a definition anchor, but an `Onset`, `Offset`, or `Inset` in the same group does.

If the tag group containing the `Delay` also contains a `Duration` tag, then the tag group represents an event process. If it contains an `Onset`, `Offset`, or `Inset` tag, the delay moves that marker. Otherwise, it represents a point event.

```{admonition} Syntax summary for <code>Delay</code>.
---
class: tip
---
**Forms:**
 ~ *(Delay/xxx, (tag-group))*
 ~ *(Delay/xxx, Duration/yyy, (tag-group))*
 ~ *(Delay/xxx, Def/zzz, Onset, (tag-group))*
 ~ *(Delay/xxx, Def/zzz, Offset)*
 ~ *(Delay/xxx, Def/zzz, Inset, (tag-group))*

**Notes:**
- Here *xxx* is the delay, *yyy* is the duration, `Def/zzz` is the anchor, and *(tag-group)* describes the delayed event.
- The *(tag-group)* is optional in the `Onset` and `Inset` forms.
```

`Delay` is only meaningful on a timeline; the tables in which it may appear and the units its value may use are stated in [3.2.8. Reserved tags](./03_HED_formats.md#328-reserved-tags) and [3.2.8.4. `Duration` and `Delay`](./03_HED_formats.md#3284-duration-and-delay).

A typical use case for `Delay` is when a secondary stimulus appears at a given time after the first. Another typical use case is the encoding of a participant response, where the reaction time is measured relative to the stimulus. `Delay` can be combined with `Duration` when the delayed event also extends over time.

In the following example, a trial consists of the presentation of a cross in the center of the screen. The participant responds with a button press upon seeing the cross. The response time of the button press is recorded relative to the stimulus presentation as part of the stimulus event.

```{admonition} **Example:** Use the delay mechanism for a participant response.

> *(Sensory-event, Experimental-stimulus, Visual-presentation, Cross),*\
> *(Delay/2.83 s, (Agent-action, Participant-response, (Press, Mouse-button)))*
```

Notice that the `Agent-action` tag from the `Event` subtree is included in the `Delay` tag group. This allows tools to identify this tag group as a distinct event. In a BIDS dataset, such response delays are recorded in a column of the event table. The annotation of that column in the JSON sidecar contains a `#`, which tools replace with the column value when they assemble the annotation of a row.

The following sidecar annotates the example for an event table that has an `event_type` column and a `response_time` column.

````{admonition} **Example:** Sidecar for a participant response given as a delay.

```json
{
    "event_type": {
        "HED": {
            "cross": "(Sensory-event, Experimental-stimulus, Visual-presentation, Cross)"
        }
    },
    "response_time": {
        "HED": "(Delay/# s, (Agent-action, Participant-response, (Press, Mouse-button)))"
    }
}
```
````

A row with the values `cross` and `2.83` in these columns has the annotation of the previous example. If the participant did not respond, the `response_time` is `n/a`, and the annotation of the row has only the group for the cross.

## 5.4. Event streams

An event stream is a sequence of events in a data recording. The most obvious event stream is the sequence consisting of all the events in the recording, but there are many other possible streams such as the stream consisting of all sensory events or the stream consisting of all participant response events.

Event streams can be identified and tagged using the `Event-stream` tag, allowing annotators to more easily identify subsets of events and interrelationships of events within those event sequences.

An event having the tag `Event-stream/xxx` indicates that the event is part of event stream *xxx*.

```{admonition} **Example:** Tag a face event as part of the *Face-stream* event stream.

> *Sensory-event, Experimental-stimulus, Event-stream/Face-stream,*\
> *Visual-presentation, (Image, Face)*
```

## 5.5. Specialized annotation

### 5.5.1. Event context

Event annotations generally focus on describing what happened at the instant an event was initiated. However, the setting in which the event occurs also influences neural responses. For the `PlayMovie` example of [5.3.1. Using `Onset` and `Offset`](#531-using-onset-and-offset), the `Onset` and `Offset` pair for `PlayMovie` says that a particular movie is playing at every event marker between them. HED provides the `Event-context` group mechanism to allow tools to map that context information into the HED annotation of each event marker. Annotators do not write this group: a tool creates it when an analysis needs the context. The rules for the `Event-context` group are stated in [3.2.8.5. The `Event-context` tag](./03_HED_formats.md#3285-the-event-context-tag).

### 5.5.2. Experimental design

Most experiments are conducted by varying certain aspects of the experiment and measuring the resulting responses while carefully controlling other aspects. The intention of the experiment is annotated using the HED `Condition-variable`, `Control-variable`, and `Indicator-variable` tags.

The `Condition-variable` tag is used to mark the independent variables of the experiment - those aspects of an experiment that are explicitly varied in order to observe an effect or to control bias. Factors in experimental designs are examples of experimental conditions.

The `Indicator-variable` tag is used to mark quantities that are explicitly measured or calculated to evaluate the effect of varying the experimental conditions. Indicator variables often fall into the `Data-feature` category. Sometimes the values of these data features are explicitly annotated as events. Researchers should provide a sufficiently detailed description of how to compute these data features so that they can be reproduced.

The `Control-variable` tag represents an aspect of the experiment that is held constant throughout the experiment, often to remove variability.

Researchers should use `Condition-variable`, `Control-variable`, and `Indicator-variable` tags to capture the experiment intent and organization in as much detail as possible. Consistent and detailed description allows tools to extract the experiment design from the data in a machine-actionable form. Good tagging processes suggest creating definitions with understandable names to define these aspects of the dataset. This promotes easy searching and extraction for analyses such as regression or other modeling of the experimental design.

To illustrate the use of condition variables to document experiment design, consider an experiment that compares the responses to images presented at a slow rate and at a fast rate. The presentation rate is 1 Hz in the slow condition and 5 Hz in the fast condition. Each condition has its own definition. Both definitions contain `Condition-variable/Presentation`, because the presentation rate is the aspect that is varied, and they differ in the value of `Temporal-rate`.

```{admonition} **Example:** Condition variables for slow and fast visual presentation rates.

> *(Definition/SlowPresentation,*\
> *(Condition-variable/Presentation, Visual-presentation, Computer-screen, Temporal-rate/1 Hz))*
>
> *(Definition/FastPresentation,*\
> *(Condition-variable/Presentation, Visual-presentation, Computer-screen, Temporal-rate/5 Hz))*
```

`Organizational-property` tags such as `Condition-variable` are often used in the tag groups of event processes. The `Onset` of such an event process represents the start of the condition. The corresponding `Offset` marks the end of the period during which this condition is in effect. This type of annotation makes it straightforward to extract the experimental design from the events.

```{admonition} **Example:** A slow condition followed by a fast condition.

> [event 1]\
> *Experiment-structure, (Def/SlowPresentation, Onset)*

>         .... [Images are presented at 1 Hz] ....

> [event n1]\
> *Experiment-structure, (Def/SlowPresentation, Offset), (Def/FastPresentation, Onset)*

>         .... [Images are presented at 5 Hz] ....

> [event n2]\
> *Experiment-structure, (Def/FastPresentation, Offset)*
```

`Def/SlowPresentation` and `Def/FastPresentation` are different anchors, so the start of the fast condition does not end the slow condition, which has its own `Offset`.

Properly annotated condition variables and indicator variables can allow researchers to understand the details of the experiment design and perform analyses such as analysis of variance (ANOVA) or regression to extract the dependence of responses on the condition variables.

The time-organization of an experiment can be annotated with the tags `Time-block` and `Experimental-trial` and used for visualizations of experimental layout. A typical experiment consists of a sequence of task-related participant activities interspersed with rest periods and/or off-line activities such as filling in a survey. The `Time-block` tag is used to mark a contiguous portion of the data recording during which some aspect of the experiment conditions is fixed. `Time-block` tags can be used to represent temporal organization in a manner similar to the way `Condition-variable` tags are used to represent factors in an experiment design. The `Experimental-trial` tag is used to mark a data period that is repeated many times during the experiment, such as a stimulus followed by a response.

In the following example, a time block contains two trials. The example uses the definitions `(Definition/Block/#, (Time-block/#))` and `(Definition/Trial/#, (Experimental-trial/#))`.

```{admonition} **Example:** The time organization of a block with two trials.

> [event 1]\
> *Experiment-structure, (Def/Block/1, Onset), (Def/Trial/1, Onset)*

>         .... [The events of trial 1] ....

> [event n1]\
> *Experiment-structure, (Def/Trial/1, Offset), (Def/Trial/2, Onset)*

>         .... [The events of trial 2] ....

> [event n2]\
> *Experiment-structure, (Def/Trial/2, Offset), (Def/Block/1, Offset)*
```

`Def/Trial/1` and `Def/Trial/2` are different anchors, so the start of trial 2 does not end trial 1, and each trial has its own `Offset`.

### 5.5.3. Parameter tags

The `Parameter` tag and its children `Parameter-label` and `Parameter-value` are general-purpose tags for data types that have no tag of their own in the schema. They let annotators record experiment-specific values in a form that tools can read, without adding a new term to the schema for every experiment. For example, consider the problem of how to annotate repetition lag between successive presentations of a particular face image. There are several ways to annotate this, but annotating with `Parameter` is a good compromise between clarity and machine-actionability.

```{admonition} **Example:** Annotate face repetition and interval using *Parameter-value*.

> *(Parameter-label/Count-of-this-face, Parameter-value/2),*\
> *(Parameter-label/Face-count-since-this-face-last-shown, Parameter-value/15)*
```

The same information can be annotated with more specific tags in place of `Parameter-value`:

```{admonition} **Example:** Annotate face repetition and interval using *Item-count* and *Item-interval*.

> *(Parameter-label/Count-of-this-face, Item-count/2),*\
> *(Parameter-label/Face-count-since-this-face-last-shown, Item-interval/15)*
```

Using more specific tags as in the second version allows downstream tools to treat the values as numbers, facilitating automated processing. The use of `Parameter` alerts downstream tools that this entity represents something that annotators regard as important to compute or record for analysis. Summary tools can extract the experimental parameters and their values, while statistical tools can look for dependencies on these variables. The parameter names are designed to be self-documenting. Parameters are often used for derived values that serve as indicator variables in the experiment. They are also sometimes used as part of control variable definitions.

## 5.6. A complete example

The example of [4.7. A complete example](04_Basic_annotation.md#47-a-complete-example) models the display of each shape as a point event. In this section, each shape is displayed for one second, and its display is annotated as an event process. The following excerpt from the event table shows the same two trials, with a row for the appearance of each shape and a row for its disappearance.

```{admonition} **Example:** Excerpt from the event table with the start and end of each display.

| onset | duration | event_type |
| -- | -- | -- |
| 2.00 | n/a | red_square_on |
| 2.61 | n/a | right_press |
| 3.00 | n/a | red_square_off |
| 3.27 | n/a | blink |
| 4.00 | n/a | green_triangle_on |
| 4.55 | n/a | left_press |
| 5.00 | n/a | green_triangle_off |
| 62.00 | n/a | buzzer |

```

The following sidecar annotates the events in the table. The `"Description"` and `"Levels"` entries are omitted here.

````{admonition} **Example:** Sidecar with definitions for the displayed shapes.

```json
{
    "event_type": {
        "HED": {
            "green_triangle_on": "(Def/GreenTriangle, Onset)",
            "green_triangle_off": "(Def/GreenTriangle, Offset)",
            "red_square_on": "(Def/RedSquare, Onset)",
            "red_square_off": "(Def/RedSquare, Offset)",
            "left_press": "Agent-action, Participant-response, (Press, (Left, Mouse-button))",
            "right_press": "Agent-action, Participant-response, (Press, (Right, Mouse-button))",
            "buzzer": "Sensory-event, Instructional, Auditory-presentation, Buzz",
            "blink": "Data-feature, (Computed-feature, ID/Blinker_BlinkMax)"
        }
    },
    "definitions": {
        "HED": {
            "green_triangle_def": "(Definition/GreenTriangle, (Sensory-event, Experimental-stimulus, Visual-presentation, (Green, Triangle), Target, Oddball))",
            "red_square_def": "(Definition/RedSquare, (Sensory-event, Experimental-stimulus, Visual-presentation, (Red, Square), Non-target, Expected))"
        }
    }
}
```
````

The `definitions` entry holds the definitions. Its name is arbitrary, but it is not the name of a column in the event table (see [3.2.9.1. Sidecar entries](./03_HED_formats.md#3291-sidecar-entries)). The annotations of the button presses, the buzzer, and the blink are the same as in [4.7. A complete example](04_Basic_annotation.md#47-a-complete-example), because these are still point events.

The markers at 4.00 and 5.00 have the same anchor, `Def/GreenTriangle`, so a tool can determine that the green triangle is displayed from 4.00 to 5.00. This gives information that the point-event annotation does not:

- The disappearance of the triangle is an event with its own marker, so the neural response to it can be analyzed.
- The button press at 4.55 occurs while the triangle is still displayed. When an analysis needs this information, a tool can add it to the annotation of the button press as described in [5.5.1. Event context](#551-event-context).
