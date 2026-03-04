# 💳 Credit Card Statement Intelligence

An AI-powered system that **parses credit card PDF statements**, **generates financial insights**, and provides an **interactive RAG-based chat assistant** to answer questions about your spending.

---

## 🏗️ Architecture

```
PDF Statements (data/)
        │
        ▼
┌─────────────────────────────────────────┐
│  Part 1 — Parsing Engine (main.py)      │
│  ┌───────────┐ ┌───────────┐ ┌────────┐ │
│  │ PDF Reader │→│ Extractor │→│Classify│ │
│  │ pdfplumber │ │  Groq API │ │Groq API│ │
│  └───────────┘ └───────────┘ └────────┘ │
└──────────────────┬──────────────────────┘
                   │  Structured JSON (outputs/)
                   ▼
┌─────────────────────────────────────────┐
│  Part 2 — Insights Engine               │
│  ┌────────────┐  ┌───────────┐          │
│  │ Calculator │→ │ Formatter │          │
│  │ Pure Python │  │           │          │
│  └────────────┘  └───────────┘          │
└──────────────────┬──────────────────────┘
                   │  insights_*.json (outputs/)
                   ▼
┌─────────────────────────────────────────┐
│  Part 3 — Chat Assistant (chat.py)      │
│  ┌────────┐ ┌──────┐ ┌────────┐        │
│  │Chunker │→│FAISS │→│Retriever│        │
│  └────────┘ │Index │ └───┬────┘        │
│             └──────┘     │              │
│             ┌────────────▼────────────┐ │
│             │   Chat Engine (Groq)    │ │
│             └─────────────────────────┘ │
└─────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
credit-card-assistant/
├── main.py                  # Entry point: PDF → JSON → Insights
├── chat.py                  # Interactive RAG chat assistant
├── run_insights.py          # Standalone insights generator
├── requirements.txt
├── .env                     # GROQ_API_KEY=gsk_...
│
├── data/                    # Place PDF statements here
│   ├── HDFC-CREDIT-CARD-STATEMENT.pdf
│   └── ICICI-CREDIT-CARD-STATEMENT.pdf
│
├── parser/                  # Part 1: PDF parsing
│   ├── pdf_reader.py        # Raw text extraction via pdfplumber
│   ├── extractor.py         # Header & transaction extraction via Groq
│   └── categorizer.py       # Transaction classification via Groq
│
├── insights/                # Part 2: Financial analytics
│   ├── calculator.py        # Spending, charges, EMI, risk analysis
│   └── formatter.py         # Output schema normalization
│
├── rag/                     # Part 3: RAG chat pipeline
│   ├── chunker.py           # JSON → natural language chunks
│   ├── embedder.py          # Sentence embeddings + FAISS index
│   ├── retriever.py         # Semantic similarity search
│   └── chat_engine.py       # LLM answer generation
│
├── utils/                   # Shared utilities
│   └── groq_client.py       # Groq API client, retry logic
│
└── outputs/                 # Generated files (gitignored)
    ├── HDFC-CREDIT-CARD-STATEMENT.json
    ├── insights_HDFC-CREDIT-CARD-STATEMENT.json
    └── ...
```

---

## 🚀 Setup

### 1. Clone and create a virtual environment

```bash
git clone <repo-url>
cd credit-card-assistant

python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure API key

Create a `.env` file in the project root:

```
GROQ_API_KEY=gsk_your_api_key_here
```

Get your free API key from [Groq Console](https://console.groq.com/).

### 4. Add PDF statements

Place your credit card statement PDFs in the `data/` folder.

---

## 📖 Usage

### Step 1: Parse & Generate Insights

```bash
python main.py
```

This will:
1. Read all PDFs from `data/`
2. Extract header info and transactions via Groq API
3. Classify each transaction by category
4. Generate financial insights (spending breakdown, top merchants, risk analysis)
5. Save structured JSON outputs to `outputs/`

### Step 2: Chat with Your Statements

```bash
python chat.py
```

Ask questions like:
- *"What are the reward points of Nikhil Khandelwal?"*
- *"How much GST was paid by Nikhil?"*
- *"What are the top 5 merchants?"*
- *"Show me all travel transactions"*
- *"What is the credit utilization?"*

Type `exit` or `quit` to end the session.

---

## 🔧 Tech Stack

| Component         | Technology                  |
|-------------------|-----------------------------|
| PDF Parsing       | pdfplumber                  |
| LLM               | Llama 3.3 70B via Groq API |
| Embeddings        | all-MiniLM-L6-v2            |
| Vector Search     | FAISS                       |
| Language          | Python 3.10+                |

---

## 📊 Insights Generated

The insights engine computes the following for each statement:

- **Spending**: Total spend, net spend, category breakdown
- **Merchants**: Top 5 merchants by spend, recurring subscriptions
- **Charges**: Interest, late fees, other fees, GST
- **EMIs**: Count, total amount, individual merchant breakdown
- **Credit Health**: Utilization percentage and risk status
- **Risk Signals**: High-spend days, international transactions
- **Trends**: Month-over-month comparison (when multiple statements exist)
