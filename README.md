# Zebra Puzzle Slack Experiment

This project implements a Slack chatbot for studying
AI personality effects on collaborative problem solving.

Conditions:
- Default
- Aligned personality
- Inverted personality

Features:
- Slack integration
- GPT conversation
- Random experimental assignment
- Logging of all interactions
- Collaboration metrics

## Setup

1. Install dependencies

pip install -r requirements.txt

2. Create `.env` in the project root and add:

SLACK_BOT_TOKEN=your-slack-bot-token-here
SLACK_APP_TOKEN=your-slack-app-level-token-here
OPENAI_API_KEY=your-openai-key-here

3. Run bot

python app.py

## Data

Logs are stored in `/logs`.

Each participant receives a random condition.

## Analysis

Run:

python analysis/analyze_logs.py