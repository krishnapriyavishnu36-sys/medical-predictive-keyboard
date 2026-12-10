# Medical Predictive Keyboard

An NLP-powered medical predictive keyboard built using Python, N-gram language models, and PySide6.

## Overview

The Medical Predictive Keyboard is a floating desktop application designed to assist healthcare professionals with entering medical terms, abbreviations, and annotation phrases.

It combines traditional N-gram language modeling with department-specific medical vocabulary to provide relevant text suggestions while typing.

The project is intended as a text-entry assistance tool, not a medical diagnostic system.

## Features

- **N-gram prediction:** Uses unigram, bigram, and trigram language models to predict words.
- **Medical vocabulary:** Includes department-specific medical terms and abbreviations.
- **Smart phrase suggestions:** Suggests relevant medical annotation phrases.
- **Department selection:** Supports Ultrasound, X-ray, CT Scan, and MRI.
- **Floating desktop interface:** Built using PySide6.
- **Interactive suggestions:** Select suggestions using buttons or keyboard navigation.
- **Spell correction:** Helps correct typing errors.
- **Automatic capitalization:** Applies capitalization rules to entered text.
- **Learning from input:** Supports saving newly entered text to the dataset.

## Technologies Used

- Python 3.11
- C++
- PySide6
- Natural Language Processing (NLP)
- N-gram Language Models
- spaCy
- JSON

## Project Structure

```text
NGram-Predictive-Keyboard/
│
├── cpp/
│   ├── nlohmann/
│   ├── read_model.cpp
│   └── predict.cpp
│
├── dataset/
│   ├── training_corpus.txt
│   └── training_data.json
│
├── desktop/
│   ├── main.py
│   └── predictor.py
│
├── models/
│   └── ngram_model.json
│
├── python/
│   ├── preprocess.py
│   ├── calculate_probabilities.py
│   ├── export_model.py
│   ├── spell_corrector.py
│   ├── spell_service.py
│   └── capitalization.py
│
├── tests/
│
├── .gitignore
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/krishnapriyavishnu36-sys/medical-predictive-keyboard.git
```

### 2. Open the project

```bash
cd medical-predictive-keyboard
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the environment

Windows:

```bash
.venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install PySide6 spacy
```

Download the English spaCy model:

```bash
python -m spacy download en_core_web_sm
```

## Running the Application

Run the desktop application from the project root:

```bash
python desktop/main.py
```

## How It Works

1. The N-gram model uses previously observed word sequences to predict likely next words.
2. The medical vocabulary component retrieves relevant terms and phrases for the selected department.
3. The prediction engine combines these suggestions.
4. The PySide6 interface displays suggestions in a floating keyboard window.
5. The user selects a suitable suggestion to insert into the text.

## Medical Safety

This project provides text suggestions only. It does not interpret medical images, diagnose diseases, or determine clinical findings.

All medical terms and suggested annotations must be reviewed and verified by qualified healthcare professionals before use in clinical documentation.

Do not enter real patient-identifiable information into public datasets or repositories.

## Project Status

This project is under active development. Future improvements may include enhanced medical language prediction, additional department-specific vocabularies, and integration with medical imaging software.

## Author

**Krishna Priya Babu**

GitHub: [krishnapriyavishnu36-sys](https://github.com/krishnapriyavishnu36-sys)