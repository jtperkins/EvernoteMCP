.PHONY: help install dev-install build run run-mock test clean docker-build docker-run docker-run-mock setup

# Default target
help:
	@echo "Evernote MCP Server - Available Commands"
	@echo "========================================="
	@echo ""
	@echo "Setup & Install:"
	@echo "  make setup          - First-time setup (venv + install)"
	@echo "  make install        - Install package in venv"
	@echo "  make dev-install    - Install with dev dependencies"
	@echo ""
	@echo "Running (Local Python):"
	@echo "  make run            - Run MCP server (requires EVERNOTE_ACCESS_TOKEN)"
	@echo "  make run-mock       - Run MCP server with mock client (no credentials needed)"
	@echo ""
	@echo "Docker:"
	@echo "  make docker-build   - Build Docker image"
	@echo "  make docker-run     - Run MCP server in Docker (requires EVERNOTE_ACCESS_TOKEN)"
	@echo "  make docker-run-mock - Run MCP server in Docker with mock client"
	@echo ""
	@echo "Development:"
	@echo "  make test           - Run tests"
	@echo "  make clean          - Remove build artifacts and venv"
	@echo ""
	@echo "Environment Variables:"
	@echo "  EVERNOTE_ACCESS_TOKEN  - OAuth access token (required for real API)"
	@echo "  EVERNOTE_ENVIRONMENT   - 'sandbox' or 'production' (default: sandbox)"

# =============================================================================
# Setup & Install
# =============================================================================

setup: .venv install
	@echo "Setup complete! Activate venv with: source .venv/bin/activate"

.venv:
	python3 -m venv .venv

install: .venv
	. .venv/bin/activate && pip install -e .

dev-install: .venv
	. .venv/bin/activate && pip install -e ".[dev]"

# =============================================================================
# Running (Local Python)
# =============================================================================

run:
	@if [ -z "$$EVERNOTE_ACCESS_TOKEN" ]; then \
		echo "Error: EVERNOTE_ACCESS_TOKEN not set"; \
		echo "Run: export EVERNOTE_ACCESS_TOKEN=your-token"; \
		exit 1; \
	fi
	. .venv/bin/activate && PYTHONPATH=src python -m evernote_mcp.server

run-mock:
	. .venv/bin/activate && PYTHONPATH=src EVERNOTE_USE_MOCK=true python -m evernote_mcp.server

# =============================================================================
# Docker
# =============================================================================

docker-build:
	docker build -t evernote-mcp .

docker-run:
	@if [ -z "$$EVERNOTE_ACCESS_TOKEN" ]; then \
		echo "Error: EVERNOTE_ACCESS_TOKEN not set"; \
		echo "Run: export EVERNOTE_ACCESS_TOKEN=your-token"; \
		exit 1; \
	fi
	docker run -i --rm \
		-e EVERNOTE_ACCESS_TOKEN \
		-e EVERNOTE_ENVIRONMENT=$${EVERNOTE_ENVIRONMENT:-sandbox} \
		evernote-mcp

docker-run-mock:
	docker run -i --rm -e EVERNOTE_USE_MOCK=true evernote-mcp

# =============================================================================
# Development
# =============================================================================

test:
	. .venv/bin/activate && pytest

clean:
	rm -rf .venv
	rm -rf dist build *.egg-info
	rm -rf src/*.egg-info
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
