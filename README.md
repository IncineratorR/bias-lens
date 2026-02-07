# 👁️ BiasLens - Text & AI Bias Detection Suite

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.0-green.svg)](https://flask.palletsprojects.com)

> **Detect and quantify hidden bias in any text across 7 dimensions.**

## 🎯 Problem It Solves

Bias in text perpetuates discrimination and inequality. BiasLens helps:
- **Content creators** ensure inclusive language
- **HR teams** audit job postings for bias
- **AI researchers** evaluate model outputs for fairness
- **Journalists** check articles for balanced reporting
- **Educators** promote awareness of implicit bias in language

## 🚀 Features

- **7 Bias Dimensions**: Gender, Racial/Ethnic, Political, Age, Disability, Socioeconomic, Framing
- **Quantified Scores**: 0-100 score per dimension with weighted overall score
- **Gender Analysis**: Male/female/neutral term counting, stereotype detection, gendered job titles
- **Debiasing Engine**: Actionable suggestions with specific replacements
- **Text Comparison**: Compare two texts side-by-side for bias differences

## 📦 Installation

```bash
git clone https://github.com/IncineratorR/bias-lens.git
cd bias-lens
pip install -r requirements.txt
python app.py
```

Open `http://localhost:5003`

## 📄 License

MIT License
