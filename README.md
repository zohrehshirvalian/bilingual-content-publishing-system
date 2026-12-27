# Intelligent Bilingual Content Publishing System

An AI-powered bilingual publishing system integrating content management, machine translation, technical SEO, static website generation, and automated deployment.

**Developed by Zohreh Shirvalian**

![Python](https://img.shields.io/badge/Python-3.11-blue)
![AI](https://img.shields.io/badge/AI-NLLB-purple)
![SEO](https://img.shields.io/badge/SEO-Multilingual-green)
![Version](https://img.shields.io/badge/Version-0.1.0-purple)
![GitHub Actions](https://github.com/zohrehshirvalian/bilingual-content-publishing-system/actions/workflows/publish.yml/badge.svg)

## Live Demo

[Explore the live website](https://zohrehshirvalian.github.io/bilingual-content-publishing-system/)

### Demonstration Articles

- [Original Persian Article](https://zohrehshirvalian.github.io/bilingual-content-publishing-system/fa/articles/from-seo-to-aeo/)
- [Automatically Translated English Article](https://zohrehshirvalian.github.io/bilingual-content-publishing-system/en/articles/from-seo-to-aeo/)

## Project Overview

This project explores the intersection of artificial intelligence, multilingual SEO, content marketing, and publishing automation.

It transforms structured Persian content into a bilingual static website through an integrated publishing pipeline, reducing repetitive manual work while maintaining a structured and searchable content architecture.

## Key Features

- Automated Persian-to-English machine translation
- Headless CMS configuration using Pages CMS
- Structured JSON content management
- Markdown content processing
- Responsive RTL and LTR article layouts
- Dynamic article listings
- Automated reading-time estimation
- Persistent translation caching
- Canonical URLs and reciprocal hreflang annotations
- Article structured data using JSON-LD
- XML sitemap generation
- Robots.txt generation
- HTML sanitization
- Automated validation and unit tests
- CI/CD with GitHub Actions
- Automated GitHub Pages deployment

## System Architecture

```mermaid
flowchart TD
    A[Headless CMS] --> B[Structured JSON Content]
    B --> C[AI Translation Engine]
    C --> D[Translation Cache]
    D --> E[Python Static Site Generator]
    E --> F[Technical SEO Engine]
    F --> G[Automated Validation]
    G --> H[GitHub Pages Deployment]
    H --> I[Live Bilingual Website]
```

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Machine Translation | NLLB-200 |
| AI Framework | PyTorch and Transformers |
| Content Management | Pages CMS |
| Data Storage | JSON |
| Content Formatting | Markdown |
| Template Engine | Jinja2 |
| HTML Sanitization | Bleach |
| Frontend | HTML, CSS, JavaScript |
| Testing | Python unittest |
| CI/CD | GitHub Actions |
| Hosting | GitHub Pages |

## Related Project

The translation component integrates a separate reusable project:

[Persian-English Auto Translator](https://github.com/zohrehshirvalian/persian-english-auto-translator)

## Getting Started

Clone the repository:

```bash
git clone https://github.com/zohrehshirvalian/bilingual-content-publishing-system.git
cd bilingual-content-publishing-system
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Initialize the translation engine:

```bash
python tools/setup_translator.py
```

Translate published content:

```bash
python tools/translate_posts.py
```

Generate the bilingual website:

```bash
python tools/build_posts.py --base-url https://example.com
```

Run automated tests:

```bash
python -m unittest discover -s tests -v
```

Generated website files are stored in the `dist/` directory.

## Publishing Workflow

1. Create or edit Persian content.
2. Store the article in the structured content database.
3. Leave English translation fields empty for automated translation.
4. Commit the changes to the main branch.
5. GitHub Actions processes and validates the content.
6. The generated website is automatically deployed.

Existing manual English translations are preserved.

## Project Objectives

- Reduce repetitive multilingual publishing tasks.
- Explore practical applications of AI in content operations.
- Integrate multilingual SEO into automated workflows.
- Demonstrate reproducible content publishing architecture.
- Connect digital marketing expertise with software automation.

## Limitations

This project is an experimental portfolio prototype.

Machine-generated translations require editorial review, particularly for specialized terminology.

Automated tests provide basic validation and do not guarantee complete security, accessibility, translation accuracy, or SEO performance.

The generated robots.txt file may not control crawling when hosted under a GitHub Pages project subdirectory.

The NLLB model is subject to its own licensing conditions, including non-commercial restrictions.

## Development Approach

This project was developed through AI-assisted programming, iterative implementation, workflow configuration, testing, and deployment.

## Author

**Zohreh Shirvalian**

SEO and Content Marketing Specialist | Academic Researcher

- [Personal Website](https://zohrehshirvalian.ir/)
- [GitHub Profile](https://github.com/zohrehshirvalian)

## Project Status

Version 0.1.0 — Experimental Portfolio Prototype

Built to explore the intersection of content, artificial intelligence, search optimization, and publishing automation.
