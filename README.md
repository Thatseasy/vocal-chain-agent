# 🎚️ Vocal Chain Generator

**Turn plain English requests into Grammy-level vocal chains using your own plugins.**

![License](https://img.shields.io/badge/License-MIT-green)
![Gemini](https://img.shields.io/badge/AI-Gemini_2.0_Flash-blue)
![Notion](https://img.shields.io/badge/Integration-Notion-black)

## 🚀 The Promise

You type: *"I want a dark, distant Tame Impala-style vocal."*
The engine replies: *"Here is a 6-step chain using **your** installed plugins (Pro-Q 3, ValhallaVintageVerb) with exact settings to achieve that sound."*

It’s not just a preset generator. It’s an **AI Mixing Assistant** that knows your toolbox.

## ✨ Key Features

*   **Hybrid Agentic System**: Combines the structured data of **Notion** with the reasoning power of **Google Gemini**.
*   **Plugin Awareness**: It scans your actual usage VSTs/AU plugins so it never hallucinates tools you don't own.
*   **Sonic Identity**: Designed to act like a senior engineer—precisely intentioned moves, no "black magic".
*   **Local Execution**: Runs 100% on your machine. No audio is ever uploaded.

## 📚 Documentation

We believe in high-standard documentation. Everything you need is in the `docs/` folder:

*   **[Getting Started](docs/getting-started/installation.md)**: Install dependencies and set up Notion.
*   **[User Guide](docs/guides/workflow.md)**: How to make requests and read results.
*   **[Architecture](docs/explanation/architecture.md)**: How the "Brain" works.
*   **[Reference](docs/reference/schema.md)**: Database schema specifications.

## ⚡ Quick Start

1.  **Clone & Install**:
    ```bash
    git clone https://github.com/Thatseasy/vocal-chain-agent.git
    cd vocal-chain-agent
    pip install -r requirements.txt
    ```

2.  **Configure**:
    *   Copy `.env.template` to `.env` and fill in your Notion/Gemini keys.
    *   Run `scripts/Get-VstPlugins.ps1` to scan your plugins.

3.  **Run**:
    ```bash
    python src/engine.py
    ```

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for details on how to propose changes.

## 📄 License

MIT License. See [LICENSE](LICENSE) for details.
