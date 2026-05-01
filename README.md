# Security Agent - Strands SDK with AWS AgentCore

This folder contains v0 base for a security verification agent built on Strands SDK using Claude for reasoning, with documentations deployable on AWS AgentCore runtime.
Please use and enhance to meet current usecases. 

## Overview

This agent operates in two modes:
1. **Intent Verification Mode** - Validates customer intent payloads from Amazon Connect
2. **Execution Plan Verification Mode** - Validates orchestrator execution plans for security risks

## Project Structure

```
security-agent/
├── src/
│   └── security_agent/
│       ├── agent/           # Core agent implementation
│       ├── modes/           # Verification mode handlers
│       ├── tools/           # AgentCore gateway tools
│       ├── models/          # Data models
│       └── utils/           # Utilities
├── tests/                   # Unit tests
├── terraform/               # Infrastructure as Code
├── docker/                  # Container configuration
└── docs/                    # Documentation
```

## Quick Start

See [Installation Guide](docs/installation-guide.html) for setup instructions.


