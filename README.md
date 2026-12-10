# Met.RAW: Metabolomic Real-time Automatised Workflow
[![Documentation Status](https://readthedocs.org/projects/rtmet/badge/?version=latest)](https://rtmet.readthedocs.io/en/latest/?badge=latest) ![GitHub last commit (branch)](https://img.shields.io/github/last-commit/MetaboHUB-MetaToul-FluxoMet/RTMet/main)


🏗 **[WORK IN PROGRESS]** 🏗

## What is Met.RAW ?

Met.RAW is a scientific software which aims to facilitate real-time monitoring of metabolites and reaction rates in a bioreactor.

At its core, it is a data pipeline for targeted metabolomics that automatically processes raw data coming from a mass spectrometer, find metabolites, estimate fluxes, and send a feedback command to the bioreactor.

The main goals are:
- Allowing researchers to monitor in real time what is happening in the bioreactor, at the chemical level.
- Better control over the growth of micro-organisms and the bioprocesses at play, by automatically changing the bioreactor parameters.

It is developped at the [MetaToul platform](https://mth-metatoul.com/) with the continuous support of [MetaboHUB](https://www.metabohub.fr/).

The code is open-source, and available under a GPLv3 license.

![Workflow Diagram](/workflow.png?raw=true "Met.RAW Workflow")

## Key features

- **Raw data conversion**: Automatically convert mass spectrometry .raw files into a .mzML.
- **Real-time data pre-processing**: Automatically extract features 
- **Metabolite identification**: Identify metabolites 
- **Relative quantification**: Perform relative quantification of identified metabolites to monitor their evolution over time.
- **Interactive graphical interface**: Provide a user-friendly interface to configure workflow parameters, monitor the processing pipeline, and visualize metabolic kinetics in real time.

## Installation

Met.RAW runs on Unix-like systems including Linux and MacOS. You can find instructions on [how to install it](https://rtmet.readthedocs.io/en/latest/getting_started/installation.html) in the docs.



## How to use

Met.RAW uses [Cylc](https://github.com/cylc/cylc-flow) as a workflow manager. So launching a run of the workflow (e.g. for a fed-batch run of your bioreactor) is simply launching a run of the `bioreactor-workflow` with Cylc.

```bash
# Validate, install, and run the workflow
cylc vip bioreactor-workflow
```

It will copy most of the files contained in `~/cylc-src/bioreactor-workflow/` (source directory) to `~/cylc-run/bioreactor-workflow/run1/` (run directory).

You can monitor the workflow using the Cylc GUI (web interface) or TUI (terminal user interface).
```bash
# Launch Jupyter Server and open the GUI in your browser
cylc gui bioreactor-workflow

# Or use the TUI
cylc tui bioreactor-workflow
```

The workflow is awaiting for `.raw` files. Right now, it simply looks for them in the `raws/` folder of the run directory.
The raws files you provide should be numbered that way: 

|          |
| -------- |
| yourexperimentname_1.raw  |
| yourexperimentname_2.raw  |
| ...                       |
| yourexperimentname_14.raw |
| ...                       |


The workflow will automatically detect the files and process them. Results (metabolites, concentrations, etc) are in `share/cycle/N/` of the run directory. 

For a more detailed guide, see the [Tutorial](https://rtmet.readthedocs.io/en/latest/getting_started/basic_tutorial.html) in the docs.

## 🪲 Bugs and feature requests

If you have an idea on how we could improve RTMet please submit a new issue
to [our GitHub issue tracker](https://github.com/MetaboHUB-MetaToul-FluxoMet/RTMet/issues).

## 📧 Contact

Rochelle KOUAKOU, kouakou@insa-toulouse.fr
