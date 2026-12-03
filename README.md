[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.7869149.svg)](https://doi.org/10.5281/zenodo.7869149) [![Documentation](https://img.shields.io/badge/docs-hedtags.org-blue.svg)](https://www.hedtags.org/hed-specification)

# HED specification

HED (Hierarchical Event Descriptors) is an evolving framework for the description and formal annotation of events and other information in data. The HED ecosystem includes a structured vocabulary (HED schema) together with tools for validation and for using HED annotations in data search, extraction, and analysis.

While HED can be used to annotate any type of data, the current HED community focuses on annotation of events in human neuroimaging and behavioral data such as EEG, MEG, iEEG, fMRI, eye-tracking, motion-capture, EKG, and audiovisual recording.

**Note** This repository is primarily for managing the HED ecosystem specification, including information on the format and rules for HED vocabularies (schemas) as well as rules for how tools should treat HED-annotated data.

## HED specification vs schema

The HED schema represents the allowed vocabulary for use in annotation. The HED specification document specifies how tools should implement and validate various features of HED.

| Specification<br>Version | Release date | Standard schema<br>versions | Description                                                                                                                                                              |
| ------------------------ | ------------ | --------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 3.0.0                    | Oct 27, 2022 | >= 8.0.0                    | - First official release                                                                                                                                                 |
| 3.1.0                    | Apr 5, 2023  | >= 8.0.0                    | - Cleanup and clarification<br>- JSON unit tests keyed to errors.                                                                                                        |
| 3.2.0                    | May 12, 2023 | >= 8.2.0                    | - Inset tag<br>- Curly braces                                                                                                                                            |
| 3.3.0                    | Jul 5, 2024  | >= 8.2.0                    | - Lazy partnering of libraries<br>- Specification of ontology format.                                                                                                    |
| 4.0.0                    | Unreleased   | >= 8.5.0                    | - Reserved tags, character sets and unit plurals as machine-readable files<br>- Rules for schema loading, sidecars and tabular files<br>- Appendix B error codes revised |

The first official release of the HED specification, HED specification 3.0.0, marked the separation of the versioning of the specification and the schema.

As new features are added to the HED infrastructure, the specification is updated, but the vocabulary represented by the HED schema is usually not affected.

In a similar fashion, many modifications of the HED schema and corresponding vocabulary do not require an update of the HED tools or the HED specification.

Several other aspects of HED annotation are being planned, but their specification has not been fully determined. These aspects are not contained in this specification document, but rather are contained in ancillary working documents which are open for discussion. These ancillary specifications include the HED working document on [spatial annotation](https://docs.google.com/document/u/0/d/1jpSASpWQwOKtan15iQeiYHVewvEeefcBUn1xipNH5-8/edit) and the HED working document on [task annotation](https://docs.google.com/document/u/0/d/1eGRI_gkYutmwmAl524ezwkX7VwikrLTQa9t8PocQMlU/edit).

## HED white papers

The following white papers give an overview of HED and how it is used.

> Makeig, S. and K. Robbins (2024).\
> Events in context—The HED framework for the study of brain, experience and behavior.\
> Front. Neuroinform. Vol. 18 Research Topic 15 Years of impact, open neuroscience.\
> [https://doi.org/10.3389/fninf.2024.1292667](https://doi.org/10.3389/fninf.2024.1292667).

> Robbins, K., Truong, D., Jones, A., Callanan, I., & Makeig, S. (2022).\
> Building FAIR functionality: Annotating event-related imaging data using Hierarchical Event Descriptors (HED).\
> Neuroinformatics Special Issue Building the NeuroCommons. Neuroinformatics 20, pages463–481. [https://link.springer.com/article/10.1007/s12021-021-09537-4](https://link.springer.com/article/10.1007/s12021-021-09537-4).

> Robbins, K., Truong, D., Appelhoff, S., Delorme, A., & Makeig, S. (2021).\
> Capturing the nature of events and event context using Hierarchical Event Descriptors (HED).\
> NeuroImage Special Issue Practice in MEEG. NeuroImage 245 (2021) 118766.\
> [https://www.sciencedirect.com/science/article/pii/S1053811921010387](https://www.sciencedirect.com/science/article/pii/S1053811921010387).

## Other resources

The JSON tests now have their own GitHub repository [hed-tests](https://github.com/hed-standard/hed-tests) and are no longer housed in this repository.

If you want to annotate your data or want general information about HED, please visit the [**HED resources**](https://www.hedtags.org/hed-resources/) documentation website. If you are a developer of a new HED vocabulary (schema) please see the [Schema developer's guide](https://www.hedtags.org/hed-schemas/developer_guide.html).

The latest version of the HED specification is available at the [**HED specification**](https://www.hedtags.org/hed-specification). The PDF of the latest release is [**hed-specification-latest.pdf**](https://www.hedtags.org/hed-specification/releases/hed-specification-latest.pdf); every released PDF is in [`releases/`](releases/), and the unreleased state of `main` is at [**/prerelease/**](https://www.hedtags.org/hed-specification/prerelease/). Maintainers release a version as described in [RELEASE_GUIDE.md](RELEASE_GUIDE.md).

The official library schemas are now housed on the [**hed-schemas**](https://github.com/hed-standard/hed-schemas) GitHub repository.

## Stable links for HED validation

> [**Stable directory link for software requiring a HED schema for validation**](https://github.com/hed-standard/hed-schemas/tree/main/standard_schema/hedxml)

> [**Stable link for the latest version of the HED**](https://raw.githubusercontent.com/hed-standard/hed-schemas/main/standard_schema/hedxml/HEDLatest.xml)

> [**Machine-readable character sets**](https://www.hedtags.org/hed-specification/_static/character_sets.json)

The character sets of section 2.2 of the specification (the names that `allowedCharacter` may use, each as a regular expression usable from Python and JavaScript, plus the default character sets of the standard value classes and the structural characters of HED strings) are published as `docs/source/_static/character_sets.json`. Validators read that file rather than copying the table; Appendix A.7 of the specification defines its fields, including `specification_version` and `file_version`. The table in `docs/source/02_Terminology.md` is generated from it: edit the JSON, then run `python scripts/generate_character_table.py`; `python scripts/generate_character_table.py --check` (run by CI) fails when the table or the file is off.

> [**Machine-readable reserved tags**](https://github.com/hed-standard/hed-specification/blob/main/docs/source/_static/reserved_tags.json)

The group rules of the structural reserved tags of section 3.2.8 (`Definition`, `Onset`, `Offset`, `Inset`, `Delay`, `Duration`, `Event-context`: their anchor, inner groups, allowed companion tags, timeline restriction, and error code), plus the two-part values of `Definition`, `Def`, and `Def-expand`, are published as `docs/source/_static/reserved_tags.json`. Validators read that file rather than copying the tables; Appendix A.6 of the specification defines its fields, including `specificationVersion` and `fileVersion`. The tables in `docs/source/03_HED_formats.md` are generated from it: edit the JSON, then run `python scripts/generate_reserved_table.py`; `python scripts/generate_reserved_table.py --check` (run by CI) fails when the tables or the file are off.

> [**Machine-readable unit plurals**](https://github.com/hed-standard/hed-specification/blob/main/docs/source/_static/unit_plurals.json)

The plurals of the unit names of section 3.1.4.4 (`feet` for `foot`, `degrees-Celsius` for `degree-Celsius`; a unit name that is not listed has no plural) are published as `docs/source/_static/unit_plurals.json`. Validators read that file rather than deriving plurals with a rule or a pluralize function; Appendix A.8 of the specification defines its fields, including `specification_version` and `file_version`. The table of plurals in `docs/source/Appendix_A.md` is generated from it: edit the JSON, then run `python scripts/generate_unit_plural_table.py`; `python scripts/generate_unit_plural_table.py --check` (run by CI) fails when the table or the file is off.
