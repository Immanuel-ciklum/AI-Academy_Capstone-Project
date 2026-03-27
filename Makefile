# Makefile for Election Agentic RAG System

.PHONY: help install setup run eval clean logs test

help:
	@echo "Election Agentic RAG System - Available Commands"
	@echo "================================================"
	@echo "  make install    - Install Python dependencies"
	@echo "  make setup      - Complete setup (install + data prep)"
	@echo "  make run        - Launch Gradio web UI (http://127.0.0.1:7870)"
	@echo "  make eval       - Run evaluation framework"
	@echo "  make test       - Run sanity checks"
	@echo "  make clean      - Remove generated files (chroma_db, logs)"
	@echo ""
	@echo "Quick Start:"
	@echo "  1. make install"
	@echo "  2. Place Election.pdf in project root"
	@echo "  3. make setup"
	@echo "  4. make run"

install:
	pip install -r requirements.txt

setup: install
	@echo "Preparing Election PDF for RAG system..."
	python -m pipeline.data_prep

run:
	python app_gradio.py

eval: install
	python eval/evaluation.py

clean:
	rm -rf chroma_db/
	rm -rf __pycache__ pipeline/__pycache__ eval/__pycache__
	rm -f *.log evaluation_report.json
	@echo "Cleaned generated files"

logs:
	@tail -f *.log 2>/dev/null || echo "No log files found"

test:
	@echo "Running basic sanity checks..."
	python -c "import langchain; import langgraph; import chromadb; print('✓ Core dependencies OK')"
	python -c "from pipeline.config import MODEL_NAME; print(f'✓ Config loads: {MODEL_NAME}')"
	python -c "from pipeline.data_prep import DataPreparation; print('✓ Data prep module OK')"
	python -c "from pipeline.agent import ElectionAgent; print('✓ Agent module OK')"
	@echo "✓ All sanity checks passed"
