<img src="assets/terminal.svg" alt="ASCII portrait of Ahmed Arfaoui, AI / ML Engineer in Tunis, beside a terminal profile. Stack: Python, TypeScript, LangGraph, PyTorch, FastAPI." width="100%">

I'm an AI/ML engineer in Tunis. I work on browser agents, retrieval and ranking, and forecasting models, mostly in Python and TypeScript. I'm looking for AI/ML engineering work.

[Portfolio](https://ahmed-arfaoui-portfolio.vercel.app) · [LinkedIn](https://www.linkedin.com/in/ahmedarfaoui99/) · [Résumé](resume/Ahmed-Arfaoui-AI-ML-Engineer-Resume.pdf) · [Email](mailto:ahmedarfaoui2000@gmail.com)

## Projects

<img src="assets/galaxy.svg" alt="Projects drawn as stars in a text-character galaxy. Each one is described below." width="100%">

<img src="assets/pipelines.svg" alt="How data flows through the four main projects." width="100%">

### [Open Web Catcher](https://github.com/arfaouiahmed1/Open-Web-Catcher)

Agents that browse dynamic pages and collect evidence you can inspect. A LangGraph orchestrator hands work to specialists for page classification, landing pages, hosting pages and embedded players. They drive an isolated browser through Playwright MCP, and each run is stored in PostgreSQL behind a FastAPI service with a Next.js console.

In the internship evaluation: 126 end-to-end runs, 97.6% tool-call success, $0.152 average cost per persisted run.

[Architecture notes](https://github.com/arfaouiahmed1/Open-Web-Catcher/blob/main/docs/wiki/Architecture.md)

### [PitWall ML](https://github.com/arfaouiahmed1/PitWall-ML)

Lap-time forecasting with a race strategy simulator, built on Polars, LightGBM and FastAPI, with Prometheus and Grafana for drift monitoring.

On 3,931 test laps the MAE is 1.27 s. Conformal calibration raised coverage of the nominal 80% interval from 58.4% to 78.6%, and widened the mean interval from 1.20 s to 2.26 s.

[Demo](https://arfaouiahmed1.github.io/PitWall-ML/) · [Metrics](https://github.com/arfaouiahmed1/PitWall-ML/blob/main/artifacts/champion/metrics.json)

<img src="assets/calibration.svg" alt="PitWall ML calibration: coverage 58.4% to 78.6%, interval width 1.20 s to 2.26 s." width="100%">

### [HuntFlow](https://github.com/arfaouiahmed1/huntflow)

A local-first tool for finding jobs, drafting documents and tracking applications. It combines BM25 and vector search over my evidence (reciprocal rank fusion), checkpoints LangGraph workflows in SQLite, and waits for human review before going on. TypeScript and Next.js.

[Architecture](https://github.com/arfaouiahmed1/huntflow/blob/master/docs/ARCHITECTURE.md)

### [SignalRank](https://github.com/arfaouiahmed1/signalrank)

Matches CVs to jobs. BM25, PostgreSQL full-text and pgvector results are fused with reciprocal rank fusion, with an optional cross-encoder rerank. It reports precision, recall, MRR and nDCG over 500 jobs. The relevance labels are weak and come from a single CV, so read the numbers as an experiment.

[Demo](https://arfaouiahmed1.github.io/signalrank/) · [Evaluation](https://github.com/arfaouiahmed1/signalrank/blob/main/artifacts/metrics.json)

### Earlier work

- [FarmWise](https://github.com/arfaouiahmed1/Data-Farmers-FarmWise-4DS3): a collaborative agriculture platform. YOLOv8 for plant disease and weed/crop segmentation, Random Forest for crop recommendation, CatBoost for yield, and retrieval over treatment records with Gemma and FAISS. [Product video](https://youtu.be/Dbv44AOnYsQ), [technical demo](https://youtu.be/bAqBds2t3mg).
- [NewsBot AI](https://github.com/arfaouiahmed1/NewBot-AI): a React news-analysis app with a Gemini assistant that cites its search sources. Dashboard articles and forecasts are sample data.
- [Portfolio site](https://github.com/arfaouiahmed1/ahmed-arfaoui-portfolio): Next.js, with project case studies and my photography.

## Experience

<img src="assets/gitlog.svg" alt="Career timeline drawn as a git log. Details below." width="100%">

**Soft Stars**, AI & agentic systems engineering intern (Dec 2025 to Jun 2026, graduation internship)
Built Open Web Catcher, moving an n8n and Puppeteer prototype to LangGraph, MCP, FastAPI and Next.js.

**VERMEG**, data science intern (Aug to Sep 2025)
Converted 50+ XML security configurations to Java with Spring Boot and Spring AI. 90% conversion accuracy on the evaluated set and about 95% less manual refactoring for that workflow.

**ESPRIT**, data science intern (Jun to Aug 2025)
Built the FastAPI backend and data layer for an ML learning platform, with Gemini RAG for quizzes. Compared six clustering approaches, improved silhouette score by 15% and kept inference under 200 ms.

**CMR Tunisie**, BI & data science intern (Jul to Aug 2024)
Cleaned multi-source sales data and compared ARIMA, SARIMA, SARIMAX and Prophet forecasts.

## Education

Engineering degree in Software Engineering (Data Science & AI), ESPRIT, 2022 to 2026, Mention Excellent. Before that, the Mathematics and Physics preparatory cycle at IPEIB (2019 to 2022). It was a difficult stretch and I changed direction.

## Tools

<img src="assets/languages.svg" alt="Primary languages across public projects." width="100%">

Python, TypeScript, Java. PyTorch, scikit-learn, LightGBM, Polars. LangGraph, LangChain, Playwright. FastAPI, Django REST, PostgreSQL, SQLite. Docker, Azure, Prometheus, Grafana.

<img src="assets/footer.svg" alt="Let's build." width="100%">
