# Factory Document AI Assistant

A RAG-based assistant that answers questions from factory documents
(SOPs, maintenance manuals) and cites the source document and page.

## Why this project

Factory knowledge is often buried in long PDF manuals. This project
combines my production-control and software-engineering background to
make that knowledge searchable in seconds, with verifiable sources.

## Planned features

- [ ] Upload SOP / maintenance manual PDFs
- [ ] Chunk and embed document text into a vector database
- [ ] Ask questions and get answers with source citations
- [ ] Streaming responses in a Vue chat interface
- [ ] One-command startup with Docker Compose

## Tech stack

- Backend: Python, FastAPI
- Frontend: Vue 3
- Vector database: Chroma
- Deployment: Docker / Docker Compose

## Roadmap

- Week 1: FastAPI service + LLM API integration
- Week 2: RAG core (PDF parsing, embeddings, retrieval, citations)
- Week 3: Vue frontend + Docker packaging
- Week 4: Demo, documentation, and portfolio polish

## Status

Work in progress — building in public over 30 days, starting 2026-12-16.
