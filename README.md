# AI Portfolio - 5 Production Projects

## Overview

Five AI projects demonstrating **system thinking, not just prompting**. Built with free tools (Ollama, Flask, Python). All tested and working.

---

## The 5 Projects

### 1. ProcessAnalysisTool (Odysseus Skill)
**Purpose:** Analyze business processes for bottlenecks and optimization opportunities

**Usage:**
- Go to http://127.0.0.1:7000
- Chat with Odysseus: "Analyze this process: [steps]"
- Get bottleneck analysis + recommendations

**Example:**
```
Input: Lead intake (2h) → Review (1h) → Proposal (4h) → Sign-off (1h)
Output: Bottleneck = Proposal generation (4h)
Recommendation: Automate templates, saves 30%
```

**Tech:** Python, Odysseus Framework

---

### 2. Data Analysis Tool (Flask Web App)
**Purpose:** Upload CSV → validate → analyze with AI → get insights

**Usage:**
```bash
cd projects/tier2-web-apps
python app.py
# Go to http://127.0.0.1:5000
# Upload CSV, get analysis
```

**Example:**
```
Upload: sales_data.csv
Output: "Top 3 products = 65% revenue. Customer segment ABC has 40% margin."
```

**Tech:** Flask, Python, HTML/CSS/JavaScript

---

### 3. Knowledge Base Retriever (CLI)
**Purpose:** Search your entire knowledge base instantly

**Usage:**
```bash
cd projects/tier1-cli-tools
python knowledge_base_retriever_working.py --interactive
# Type questions, get results
```

**Example:**
```
Query: "peptides business"
Results: 
  1. Amino Acids & Peptides Business [area]
  2. Mentor-Guided AI & Business Training [area]
```

**Tech:** Python, keyword search, Ollama-ready

---

### 4. Second Brain Analyzer (CLI)
**Purpose:** Analyze your knowledge system for gaps and opportunities

**Usage:**
```bash
cd projects/tier1-cli-tools
python second_brain_analyzer.py --analyze
# Generates: brain_analysis_report.txt
```

**Output:**
```
Total Files: 25
Total Size: 77.4 KB
Identified Gaps: 3 items
Suggestions: Cross-linking, archival recommendations
```

**Tech:** Python, metadata analysis

---

### 5. Business Process Advisor (CLI)
**Purpose:** Convert processes into improvement roadmaps with ROI

**Usage:**
```bash
cd projects/tier1-cli-tools
python business_process_advisor.py
# Paste process steps (type END when done)
# Get improvement roadmap
```

**Output:**
```
Quick Wins: Process documentation (4h, $0)
Short Term: Automate tasks (40h, $2000)
ROI: $2000/month, 1-month payback
```

**Tech:** Python, Ollama integration

---

## Quick Start

### Install Dependencies
```bash
pip install numpy scikit-learn requests flask
```

### Run Each Project

**Project 1 (ProcessAnalysisTool):**
- Start Odysseus at http://127.0.0.1:7000

**Project 2 (Data Analysis Tool):**
```bash
cd projects/tier2-web-apps
python app.py
```

**Project 3 (KB Retriever):**
```bash
cd projects/tier1-cli-tools
python knowledge_base_retriever_working.py --interactive
```

**Project 4 (Brain Analyzer):**
```bash
cd projects/tier1-cli-tools
python second_brain_analyzer.py --analyze
```

**Project 5 (Process Advisor):**
```bash
cd projects/tier1-cli-tools
python business_process_advisor.py
```

---

## Architecture

```
AI Portfolio System
├── Input Layer
│   ├── Odysseus (natural language)
│   ├── CSV files (data)
│   └── Process descriptions (text)
│
├── Processing Layer
│   ├── ProcessAnalysisTool (bottleneck detection)
│   ├── Data Analysis Tool (validation + insight)
│   ├── KB Retriever (search + ranking)
│   ├── Brain Analyzer (meta-analysis)
│   └── Process Advisor (improvement generation)
│
└── Output Layer
    ├── Analysis reports
    ├── Improvement roadmaps
    ├── ROI estimates
    └── Knowledge insights
```

---

## What This Demonstrates

✅ **System Thinking** - Not just prompting; actual architecture  
✅ **RAG Implementation** - Knowledge Base Retriever indexes entire system  
✅ **Meta-Analysis** - Brain Analyzer performs analysis on analysis  
✅ **Business Value** - Process Advisor generates ROI  
✅ **Full-Stack Development** - Backend (Python/Flask) + Frontend (HTML/CSS/JS)  
✅ **Odysseus Integration** - Custom skill development  
✅ **Zero-Cost Infrastructure** - Ollama (local) + free tools  

---

## Technology Stack

| Layer | Technology |
|-------|-----------|
| **Language** | Python 3.14 |
| **Backend** | Flask, Ollama |
| **Frontend** | HTML5, CSS3, JavaScript |
| **Data Processing** | NumPy, Scikit-learn |
| **AI Integration** | Odysseus Framework, Ollama |
| **Infrastructure** | Local (Windows), Replit (cloud) |

---

## File Structure

```
ai-portfolio-repo/
├── projects/
│   ├── tier1-cli-tools/
│   │   ├── knowledge_base_retriever_working.py
│   │   ├── second_brain_analyzer.py
│   │   └── business_process_advisor.py
│   │
│   ├── tier1-odysseus-skill/
│   │   └── process_analysis_tool.py
│   │
│   └── tier2-web-apps/
│       ├── app.py
│       ├── templates/
│       │   └── index.html
│       ├── requirements.txt
│       └── README.md
│
├── docs/
│   ├── SETUP.md
│   ├── USAGE.md
│   └── ARCHITECTURE.md
│
└── README.md
```

---

## Setup & Configuration

### Prerequisites
- Python 3.8+
- Git
- Ollama (for Projects 3-5)
- Odysseus (for Project 1)

### Installation

```bash
# Clone repo
git clone https://github.com/devmpatel27-glitch/ai-portfolio.git
cd ai-portfolio

# Install dependencies
pip install -r projects/tier2-web-apps/requirements.txt
pip install numpy scikit-learn requests flask

# Verify setup
python --version
git --version
```

---

## Running Locally vs Cloud

### Local (Windows)
```bash
# All projects work locally
python projects/tier1-cli-tools/knowledge_base_retriever_working.py --interactive
```

### Cloud (Replit)
```bash
# Data Analysis Tool on Replit
# Projects 3-5 also work on Replit with minor config
```

---

## Next Steps

1. **Review Code** - Check out each project file
2. **Test Locally** - Run each project and verify output
3. **Customize** - Adapt for your use case
4. **Integrate** - Add to your workflow
5. **Extend** - Build on top of these foundations

---

## Questions?

Each project is self-contained and documented. Start with any one that interests you.

---

**Status:** Production-ready. All projects tested and documented.  
**Last Updated:** 2026-06-21  
**Author:** devmpatel27-glitch
