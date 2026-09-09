# SiteSaha AI: Offline Field and Tender Command Assistant

SiteSaha AI is an offline Retrieval-Augmented Generation (RAG) system built for site engineers, project managers, and construction contractors. Operating entirely on local hardware with no external cloud API dependencies, the application provides guidance on tenders, progress payments (hakediş), construction accounting (Tekdüzen Hesap Planı), and health and safety (İSG) regulations.

## Interface Overview

<div align="center">
  <img src="docs/demo1.png" alt="SiteSaha AI Dashboard" width="800"/>
  <br/><br/>
  <img src="docs/demo2.png" alt="SiteSaha AI Query Result" width="800"/>
</div>

## Technical Features

* **Offline Execution**: Runs locally using the Microsoft Foundry Local SDK and Microsoft Phi-3.5-mini model.
* **Optimized Search Mechanism**: Uses a lightweight text-matching engine over an SQLite database to maintain stability and performance on standard CPU hardware.
* **Domain Knowledge Base**: Pre-loaded with content covering Turkish construction law, VAT withholding, price difference formulas, safety standards, and account codes.
* **Custom Dashboard**: Built with Streamlit, featuring high-contrast field themes, quick-action query controls, and session query history tracking.
* **Bilingual Prompting**: Responds in Turkish or English based on the input language.

## Architecture & Data Flow

* **AI Engine**: Microsoft Foundry Local SDK (`Phi-3.5-mini-instruct-generic-cpu:2`)
* **User Interface**: Streamlit
* **Local Storage**: SQLite (`rag_database.db`)
* **Runtime**: Python 3.10+

```text
[ knowledge.txt ] -> (ingest.py) -> [ SQLite Database ]
                                          |
[ User Query / Quick Action ] ------------+---> [ Text Match Engine ]
                                                      |
                                                      v
                                              [ Relevant Chunk ] -> [ Foundry Local SDK ]
                                                                             |
                                                                             v
                                                                   [ Streamlit Dashboard ]
```