# 4. Basic event annotation

This chapter demonstrates the basic use of HED tags to annotate the structure and organization of experiment events using a [**point-event model**](02_Terminology.md#point-event-model). Each point event is associated with a marker on the experimental timeline and is considered to have "happened" at that point in time. [Chapter 5: Advanced annotation](05_Advanced_annotation.md#5-advanced-annotation) introduces more advanced HED annotation constructs that support other event models and annotation applications. Unless otherwise indicated, the tags used in the examples are drawn from HED standard schema version `8.5.0`. The annotations are split over multiple lines for readability, but actual HED annotations MUST NOT contain line breaks.

A typical example of an experiment using point-event annotation is a simple target detection task in which geometric shapes of different colors are presented on a computer screen at two-second intervals (`Sensory-event`). The green triangle appears in about 10 percent of the presentations. After every visual shape presentation, the participant is asked to press the left mouse button if the shape is a green triangle or the right mouse button otherwise (`Agent-action`). After a block of 30 such presentation-response sequences (trials), the control software sounds a buzzer to indicate that the participant can rest for 2 minutes before continuing to the next block of trials (a `Sensory-event` that gives an instruction). After the experiment is completed, the experimenter runs an eyeblink-detection tool on the EEG data and inserts an event marker at the amplitude maximum of each detected blink artifact (`Data-feature`).

Events can be annotated at different levels of detail. When not needed, fine details can generally be ignored, but once annotated, they can provide valuable information for later, possibly unanticipated, analysis purposes. In a series of examples, we will annotate successively more details about the experiment events. [4.7. A complete example](#47-a-complete-example) puts the annotations of these events together.

## 4.1. Sensory presentations

The target detection experiment described above is an example of a stimulus-response paradigm: perceptually distinct sensory stimuli are presented at precisely recorded times (typically with abrupt onsets). Stimulus onsets are typically annotated with the `Sensory-event` tag. Additional tags indicate task role. The separation of what an event is (as designated by a tag from the `Event` subtree) from its task role (as designated by other descriptive tags) enables effective annotation in more complex situations.

The following example illustrates a very basic annotation of a stimulus event, indicating the stimulus is a green triangle presented visually. The annotation states that this is a visual sensory event intended to be an experiment stimulus. `Sensory-event` is in the `Event` rooted tree and indicates the general class that this event falls into.

```{admonition} **Example:** A simple visual stimulus annotation.

> `Sensory-event, Experimental-stimulus, Visual-presentation, (Green, Triangle)`
```

Whether a particular sensory event is an experiment stimulus depends on the particular task; hence `Experimental-stimulus` is a `Task-property`, not a type of event. Sensory events that are extraneous to the task can also occur. Because every sensory event impacts the participant, it is important to distinguish those that are related to the intent of the task. A sensory event that is unrelated to the task, such as a phone beeping in the room, is annotated with `Incidental` instead of `Experimental-stimulus`.

The remaining portion of the annotation describes what the sensory presentation is. The `Green` and `Triangle` tags are grouped to indicate specifically that a green triangle is presented. `Visual-presentation` is a `Sensory-property` tag from the `Property` rooted tree. The senses that are impacted by the `Sensory-event` should always be indicated, even if obvious. The goal is to facilitate machine-actionable analysis.

**The order of the tags does not matter.** HED strings are unordered lists of HED tags and tag groups. Where the grouping of associated tags needs to be indicated, most commonly in the case of tags with modifiers, the related tags should be put in a tag group enclosed by parentheses (as above).

## 4.2. Task role

In deciding what additional information should be included, the annotator should consider how to convey the nature and intent of the experiment and the responses that are likely to be elicited. The following annotation of the green triangle presentation includes information about the role this stimulus has in the task.

```{admonition} **Example:** A visual stimulus annotation with task information.

> `Sensory-event, Experimental-stimulus, Visual-presentation, (Green, Triangle), Target, Oddball`
```

The `Target` and `Oddball` tags are examples of `Task-property` tags. `Target` indicates that the participant is looking for what is being presented, and `Oddball` indicates that it appears infrequently.

## 4.3. Agent actions

Many tasks are of the form: observe something (a sensory event) then do something (an action in response to the sensory event). Response events, as well as participant actions not related to the task, are annotated as `Agent-action` events as illustrated in the following example.

```{admonition} **Example:** Participant button press annotation.

> `Agent-action, Participant-response, (Press, Mouse-button)`
```

The `Agent-action` tag is the primary event type indicator, and the remaining tags describe the nature of the action and the role in the task, if any. The `Participant-response` tag indicates that this event represents a task-related response to a stimulus.

The `Press` tag is from the `Action` subtree and is grouped with `Mouse-button` to indicate the pressing of a button. In general, `Action` elements can be considered verbs, while `Item` and `Agent` elements can be considered nouns. `Property` elements are the adjectives, adverbs, and prepositions that modify and connect these elements. An `Agent-task-role` tag such as `Experiment-participant` is a `Property` tag, but it can be used as a noun because it identifies an agent by its role in the task.

```{admonition} Use sentence structure for Action tags.
---
class: tip
---
When a tag from the *Action* subtree appears in an annotation, it SHOULD appear in sentence structure either as:

1. *(subject, (verb, direct-object))* as in:

> `(Experiment-participant, (Press, Mouse-button))`

or

2. *(verb, direct-object)* as in:

> `(Press, Mouse-button)`

If the action has no direct object, the verb is in parentheses by itself, as in:

> `(Experiment-participant, (Rest))`

```

Form 2 leaves out the subject, which is understood to be the experiment participant. It is for experiments with a single human participant, when that participant performs the action. If there is more than one participant or the subject is not a human participant, form 1 is used. This is rule 2 of [3.2.9. Annotation semantics](./03_HED_formats.md#329-annotation-semantics).

The following example illustrates a response event annotation from an experiment with two participants (labeled Participant-1 and Participant-2).

```{admonition} **Example:** Agent response in an experiment with two participants.

> `Agent-action, Participant-response, ((Experiment-participant, ID/Participant-1), (Press, (Left, Mouse-button)))`
```

The group `(Left, Mouse-button)` identifies the left mouse button. The group `(Experiment-participant, ID/Participant-1)` indicates that Participant-1 performed the action.

## 4.4. Experiment control

Experiments may have experiment control events written into the event record, often automatically by the presentation or control software. These events are indicated as `Experiment-control` events.

```{admonition} **Example:** The control software writes a timeout marker.

> `Experiment-control, Time-out`
```

The marker indicates that the participant did not press a button within the time allowed. It is an `Experiment-control` event because the participant is not shown or told that the time has run out, and such a presentation would be a `Sensory-event`.

The `Experiment-control` tag SHOULD NOT be used in annotations describing sensory events that the participant perceives. While it is true that the control software is doing the action of making the sound or showing an image, the "who" doing the presenting is not visible to the participant. **HED annotations should reflect the experiment participant's viewpoint when possible.**

## 4.5. Data features

Another type of tagging annotates computed data features and expert annotations that have been inserted post hoc into the experimental record as events. The `Computed-feature` and `Observation` tags designate whether the event came from a computation or from manual evaluation. The following example illustrates a HED annotation of a feature computed by a program.

```{admonition} **Example:** Annotation of an inserted computed feature.

> `Data-feature, (Computed-feature, ID/Blinker_BlinkMax)`
```

As shown by this example, the `Computed-feature` tag is grouped with an ID of the form `toolName_featureName`, in this case the Blinker tool for detecting eyeblinks in EEG. If a value was computed at this point, an additional tag from the `Data-value` subtree, such as `Data-maximum/#`, would be included in the annotation to give the value.

Clinical evaluations are observational features, and many fields have standardized names for these features. Although the HED standard itself does not specify these names, HED library schemas such as SCORE, which contains terminology for clinical applications, may provide a mechanism for adding field-specific vocabulary. [Chapter 7: Library schemas](./07_Library_schemas.md) presents some rules for schema developers.

The following example illustrates how an annotation from a human expert can be represented in HED.

```{admonition} **Example:** Annotator AJM identifies a K-complex in a sleep record.

> `Data-feature, (Observation, ID/AnnotatorAJM_K-complex)`
```

## 4.6. Multiple events

Sometimes more than one thing happens at the same time. For example, an image might be displayed at the same moment that a beep sounds. If the image and the beep are considered to be a single event, they can be annotated as one event. The annotation has a single `Sensory-event` tag, and each presentation is grouped with the tags that describe it.

```{admonition} **Example:** A green triangle and a beep annotated as a single event.

> `Sensory-event, Experimental-stimulus,`\
> `(Visual-presentation, (Green, Triangle)), (Auditory-presentation, Beep)`
```

However, annotating the image and the beep as separate events is usually preferred. Each event has its own `Event` tag, and all of the tags for that event are enclosed in parentheses.

```{admonition} **Example:** A green triangle and a beep annotated as separate events.

> `(Sensory-event, Experimental-stimulus, Visual-presentation, (Green, Triangle)),`\
> `(Sensory-event, Experimental-stimulus, Auditory-presentation, Beep)`
```

With separate events, tools can find and count each event on its own, and each event can have its own task role and duration. For example, `Target` could be added to the group for the triangle without also applying to the beep. The rules for grouping are stated in [3.2.9. Annotation semantics](./03_HED_formats.md#329-annotation-semantics); rule 4 is the one for separate events.

The parentheses are also needed when the events are in separate rows of an event table that have the same time, because the annotations of those rows are joined into a single annotation (see [6.4.4. Table-level processing](./06_Infrastructure_and_tools.md#644-table-level-processing)).

## 4.7. A complete example

This section puts together the annotations of the previous sections for the target detection experiment. In a BIDS dataset, the events are recorded in the rows of an [event table](02_Terminology.md#event-table), which is stored in an `events.tsv` file. The following excerpt shows two trials and the buzzer at the end of the block.

```{admonition} **Example:** Excerpt from the event table of the target detection experiment.

| onset | duration | event_type |
| -- | -- | -- |
| 2.00 | n/a | red_square |
| 2.61 | n/a | right_press |
| 3.27 | n/a | blink |
| 4.00 | n/a | green_triangle |
| 4.55 | n/a | left_press |
| 62.00 | n/a | buzzer |

```

Each row describes one or more events, and its `onset` is the time in seconds from the start of the recording. The `event_type` column gives the kind of event. The `duration` is `n/a` because the durations of the events are not given; BIDS uses a `duration` of `0` for an event known to be instantaneous. The `duration` column does not by itself affect the HED annotation: each event is modeled here as a point event.

The meanings of the codes in an event table are typically stored in an accompanying JSON file, which is called a *sidecar* in BIDS. Other formats, such as NWB, have equivalent representations. The separation of the metadata from the event table allows annotations to be given once for each type of event rather than repeated for every event. A `HED` column may also be added to the event table for annotations that differ from row to row.

The following sidecar annotates the events in the table.

````{admonition} **Example:** Sidecar for the target detection experiment.

```json
{
    "event_type": {
        "Description": "The kind of event that the marker represents.",
        "Levels": {
            "green_triangle": "A green triangle, the target, is displayed.",
            "red_square": "A red square, which is not a target, is displayed.",
            "left_press": "The participant presses the left mouse button to report a target.",
            "right_press": "The participant presses the right mouse button to report a non-target.",
            "buzzer": "A buzzer sounds to indicate a rest period.",
            "blink": "The Blinker tool detected the maximum amplitude of an eyeblink."
        },
        "HED": {
            "green_triangle": "Sensory-event, Experimental-stimulus, Visual-presentation, (Green, Triangle), Target, Oddball",
            "red_square": "Sensory-event, Experimental-stimulus, Visual-presentation, (Red, Square), Non-target, Expected",
            "left_press": "Agent-action, Participant-response, (Press, (Left, Mouse-button))",
            "right_press": "Agent-action, Participant-response, (Press, (Right, Mouse-button))",
            "buzzer": "Sensory-event, Instructional, Auditory-presentation, Buzz",
            "blink": "Data-feature, (Computed-feature, ID/Blinker_BlinkMax)"
        }
    }
}
```
````

The keys under `"Levels"` and `"HED"` are the values in the `event_type` column. The `"Levels"` entries describe the events in words, and the `"HED"` entries annotate them. One annotation serves every row that has the same `event_type`, however many rows the event table has. The form of a sidecar is stated in [6.3. Sidecars](./06_Infrastructure_and_tools.md#63-sidecars).

The `green_triangle` and `blink` annotations are the ones given in the previous sections. The others follow the same pattern:

- **`red_square`**: `Non-target` indicates that the participant is not looking for this shape, and `Expected` indicates that non-targets appear frequently.
- **`left_press`** and **`right_press`**: The group with `Mouse-button` indicates which button was pressed. The experiment has a single participant, so the participant is not named.
- **`buzzer`**: The event is a `Sensory-event`, not an `Experiment-control` event, because the participant hears the buzzer. `Instructional` indicates that the sound tells the participant what to do.

To find the annotation of an event marker, a tool looks up the value of `event_type` in the sidecar. The marker at 4.00 has the value `green_triangle`, so its annotation is:

> `Sensory-event, Experimental-stimulus, Visual-presentation,`\
> `(Green, Triangle), Target, Oddball`

## 4.8. What else?

Most event annotation focuses on basic identification and description of stimuli and the participant's direct response to those stimuli. However, for accurate comparisons across studies, much more information is required and should be documented with HED tags rather than just with text descriptions. This is particularly true if this information is relevant to the experimental intent, varied during the experiment, or likely to evoke a neural response.

The example of [4.7. A complete example](#47-a-complete-example) models the sensory presentation of the stimulus images as happening at a single point in time. More realistically, the green triangle might be displayed for an extended period (during which other events might occur). Further, the disappearance of the triangle is likely to elicit a neural response. Exactly how this information should be represented is discussed in [Chapter 5.3: Temporal scope](05_Advanced_annotation.md#53-temporal-scope).

Even for a standard setup, aspects such as the screen size, the distance and position of the participant relative to the screen and the stimulus, as well as other details of the environment, should be documented as part of the overall experiment context. These details allow analysis tools to compare and contrast studies or to translate visual stimuli into visual field information.

HED also allows the embedding of annotations for the design of the experiment, documenting how and when condition variables and other aspects of an experiment are changed. [Chapter 5.5.3: Experimental design](05_Advanced_annotation.md#553-experimental-design) describes HED mechanisms for annotating this information.
