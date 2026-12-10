# Medical Predictive Keyboard

**An NLP-powered predictive text keyboard designed to assist medical professionals with faster and more efficient clinical text entry.**

## Project Overview

The Medical Predictive Keyboard is a desktop-based intelligent text prediction system developed using Natural Language Processing (NLP), N-gram language models, Python, and C++.

The project aims to simplify medical text entry by suggesting relevant words, medical terminology, and phrases while a user types.

It is designed as a foundation for a floating keyboard that can support clinical documentation and medical image annotation workflows involving ultrasound, X-ray, CT, and MRI.

**Important:** This project provides text-entry assistance. It does not interpret medical images, diagnose diseases, or replace clinical decision-making.

## Key Features

- **N-gram prediction:** Uses unigram, bigram, and trigram models to predict upcoming words.
- **Medical terminology suggestions:** Provides medical terms based on the selected department.
- **Smart phrase suggestions:** Suggests commonly used medical phrases.
- **Department-based vocabulary:** Supports multiple hospital departments and imaging specialties.
- **Spell correction:** Helps correct misspelled words.
- **Automatic capitalization:** Supports sentence capitalization and proper-name capitalization.
- **Interactive suggestions:** Allows users to select and insert suggestions using clickable buttons.
- **Keyboard navigation:** Supports keyboard-based suggestion selection and insertion.
- **Floating desktop interface:** Built using PySide6 for a desktop keyboard experience.
- **Learning from entered text:** Supports saving newly entered words and text into the dataset.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main application and NLP processing |
| C++ | N-gram prediction implementation |
| PySide6 | Desktop graphical user interface |
| spaCy | Natural language processing and capitalization |
| N-gram Language Models | Word prediction |
| JSON | Dataset and model storage |
| Git and GitHub | Version control and project hosting |

## Project Architecture

The project combines a Python-based desktop interface with NLP processing and a C++ prediction implementation.

```text
                 User Input
                     |
                     v
          PySide6 Desktop Interface
                     |
                     v
             Text Processing
                     |
          +----------+----------+
          |          |          |
          v          v          v
       Spell     Capitalization  Medical
      Correction   Processing   Vocabulary
          |          |          |
          +----------+----------+
                     |
                     v
              N-gram Prediction
                     |
          +----------+----------+
          |          |          |
          v          v          v
        Unigram    Bigram     Trigram
          |          |          |
          +----------+----------+
                     |
                     v
            Suggested Words
             and Phrases
                     |
                     v
              User Selection
```

The C++ implementation is also included as a separate prediction component.

## Supported Medical Departments

The vocabulary dataset includes terminology and phrases across multiple specialties, including:

- General Medicine
- Cardiology
- Neurology
- Orthopedics
- Radiology
- Ultrasound
- Echocardiography
- X-ray
- CT Imaging
- MRI
- Obstetrics and Gynecology
- Pediatrics
- Oncology
- Emergency Medicine
- Gastroenterology
- Nephrology
- Dermatology
- Ophthalmology
- And other hospital departments

## Project Structure

```text
NGram-Predictive-Keyboard/
│
├── cpp/
│   ├── json_test.cpp
│   ├── predict.cpp
│   ├── read_model.cpp
│   └── nlohmann/
│       └── json.hpp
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
│   ├── app.py
│   ├── capitalization.py
│   ├── preprocess.py
│   ├── train_model.py
│   ├── export_model.py
│   ├── calculate_probabilities.py
│   ├── spell_corrector.py
│   ├── spell_service.py
│   └── keyboard_component/
│
├── .gitignore
├── README.md
└── requirements.txt
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/krishnapriyavishnu36-sys/medical-predictive-keyboard.git
```

### 2. Navigate to the project directory

```bash
cd medical-predictive-keyboard
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the desktop application

```bash
python desktop/main.py
```

**Requirements:**
- Windows
- Python 3.11 or compatible version
- C++ compiler (for building and running the C++ component)

## How N-gram Prediction Works

The system uses three types of N-gram language models:

**Unigram:** Predicts words based on individual word frequency.

**Bigram:** Predicts the next word using the previous word.

**Trigram:** Predicts the next word using the previous two words.

The prediction system prioritizes longer context when available, using trigram predictions first, followed by bigram and unigram fallback.

This approach helps generate context-aware word suggestions.

## Future Enhancements

- Integration with medical imaging software.
- Floating keyboard support for ultrasound, X-ray, CT, and MRI annotation workflows.
- Expanded medical vocabulary and specialty-specific language models.
- Improved context-aware medical phrase prediction.
- Advanced NLP models and transformer-based prediction.
- More efficient C++ and Python integration.
- Customizable medical dictionaries.

## Project Status

**Development stage:** Prototype / Active Development

The current implementation includes a desktop predictive keyboard, N-gram-based suggestions, medical terminology support, spelling correction, and capitalization functionality.

Medical imaging workflow integration is a future development goal.

## Author

**Krishna Priya Babu**

GitHub: [@krishnapriyavishnu36-sys](https://github.com/krishnapriyavishnu36-sys)

## License

This project is currently available for educational and research purposes. A formal open-source license can be added when selected.

---

*Building intelligent text-entry assistance for medical documentation and imaging workflows.*