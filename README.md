# 🛡️ Personally Identifiable Information (PII) Scrubber

An automated, privacy-aware text anonymization web application built using a hybrid **Regex + NLP (spaCy)** approach to detect, mask, and tokenize sensitive data across General, Medical, and Banking contexts.

---

## 📖 Table of Contents
- [About the Project](#-about-the-project)
- [Key Features](#-key-features)
- [System Architecture](#-system-architecture)
- [Tech Stack](#-tech-stack)
- [Usage & Examples](#-usage--examples)
- [Getting Started](#-getting-started)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
- [Future Scope](#-future-scope)
- [Author & Academic Info](#-author--academic-info)

---

## 💻 About the Project

Sharing raw text containing Personally Identifiable Information (PII)—such as names, emails, phone numbers, and financial details—exposes individuals and organizations to severe privacy risks and data misuse. Manual redaction is slow and prone to human error.

Traditional scrubbing tools rely solely on rigid Regex rules, while pure Machine Learning approaches can be computationally heavy for structured patterns. This project solves both limitations by combining **Regex precision** with **spaCy Named Entity Recognition (NER) and Dependency Parsing**, ensuring stateless, context-aware data anonymization.

### Use Cases
* **Healthcare:** Redacting patient-identifiable data in alignment with HIPAA Safe Harbor standards.
* **Banking & Finance:** Masking credit card numbers and customer contact details.
* **Data Analytics:** Preparing privacy-safe datasets for research and model training.
* **Customer Support:** Sanitizing sensitive details in chat transcripts before storage or sharing.

---

## ✨ Key Features

* **Hybrid Detection Engine:** Combines Regular Expressions (for structured formats like emails, phone numbers, and card numbers) with spaCy NER and Dependency Parsing (for contextual entities like names and locations).
* **Context-Aware Scrubbing Profiles:** Tailors redaction logic based on the selected domain (`General`, `Medical`, or `Banking`).
* **Consistent Tokenization & Masking:** Replaces detected entities with readable placeholders (e.g., `[USER_1]`, `[EMAIL_1]`, `[AGE_90+]`) or partial masks (`1234-XXXX-XXXX-3456`) while preserving sentence readability.
* **Stateless Processing:** Processes text in-memory without storing user inputs, ensuring strict data security.
* **Clean Web Interface:** Simple side-by-side input/output text areas with one-click **Scrub**, **Copy**, and **Clear All** controls.

---

## 🏗️ System Architecture

```text
User (Web Browser)
       │
       ▼
Frontend UI (HTML / CSS / JS)
       │
       ▼
Flask Server (Python Backend)
       │
       ▼
PII Detection Engine (Regex + spaCy NER & Dependency Parsing)
       │
       ▼
Data Scrubber (Profile-Based Masking & Tokenization)
       │
       ▼
Scrubbed Output Returned to UI
```

---

## 🛠️ Tech Stack

* **Backend:** Python, Flask
* **NLP & Pattern Matching:** spaCy (NER & Dependency Parsing), Python `re` (Regular Expressions)
* **Frontend:** HTML5, CSS3, JavaScript

---

## 🧪 Usage & Examples

Select your target profile from the dropdown menu, paste your text, and click **Scrub**:

### 1. General Profile
* **Input:** 
  > John Doe lives in New York. His email is john.doe@gmail.com and phone number is 9876543210.
* **Output:** 
  > `[USER_1]` lives in `[LOCATION_1]`. His email is `[EMAIL_1]` and phone number is `[PHONE_1]`.

### 2. Medical Profile (HIPAA-Inspired)
* **Input:** 
  > Patient Mark was born on 12/05/1930. He is 92 years old and lives in California.
* **Output:** 
  > Patient `[USER_1]` was born on `[1930]`. He is `[AGE_90+]` and lives in California.

### 3. Banking Profile
* **Input:** 
  > Customer Rahul used card 1234 5678 9012 3456 for payment. Contact: rahul@gmail.com
* **Output:** 
  > `[USER_1]` used card `1234-XXXX-XXXX-3456` for payment. Contact: `[EMAIL_1]`

---

## ⚙️ Getting Started

### Prerequisites
* Python 3.8 or higher
* `pip` package manager

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com
   cd pii-scrubber
   ```

2. **Install required dependencies**
   ```bash
   pip install flask spacy
   ```

3. **Download the spaCy English language model**
   ```bash
   python -m spacy download en_core_web_sm
   ```

4. **Run the Flask application**
   ```bash
   python app.py
   ```

5. **Open in your browser**
   Navigate to `http://127.0.0` to start scrubbing text.

---

## 🚀 Future Scope

* Support for broader global compliance frameworks (GDPR, automated HIPAA audit reports).
* Direct document upload and batch scrubbing for `.pdf`, `.docx`, and `.csv` files.
* REST API endpoints for seamless integration into enterprise data pipelines.
* Multi-language PII detection support.

---

## 👨‍💻 Author & Academic Info

* **Name:** Akshat Yadav
* **Course:** Natural Language Processing
* **Roll No:** 44030725023

---

## 📚 References
* [spaCy Natural Language Processing Library](https://spacy.io)
* [Flask Web Framework Documentation](https://palletsprojects.com)
* [HIPAA Safe Harbor De-identification Standards](https://hhs.gov)
