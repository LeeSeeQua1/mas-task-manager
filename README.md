# Task Planning Agent with Calendar Integration

An intelligent multi-agent system that transforms natural language tasks into scheduled calendar events with automatic time estimation and conflict resolution.

## Key Features

- **Natural language understanding**: Extracts dates/times from ambiguous user input ("next Friday afternoon")
- **Interactive clarification**: Asks follow-up questions when date/time is missing
- **Task decomposition**: Breaks complex tasks into actionable subtasks with time estimates
- **Google Calendar integration**: Creates events via MCP protocol
- **Conflict detection**: Checks calendar availability before scheduling
- **Reasoning mode**: Uses GPT-OSS 20B with enabled reasoning for improved planning accuracy

## Architecture

The system uses a **pipeline of 4 specialized agents** communicating via LiteLLM:

| Agent | Responsibility |
|-------|----------------|
| **Date Validator** | Extracts date and time from input, requests clarification if missing |
| **Breakdown Agent** | Decomposes task into subtasks with time estimates |
| **Calendar Agent** | Checks availability via MCP, creates events or reports conflicts |
| **Summary Agent** | Generates human-readable final report |

## Tech Stack

- **Language**: Python 
- **LLM Framework**: [LiteLLM](https://www.litellm.ai/) + [OpenRouter](https://openrouter.ai)
- **MCP**: [Open Source MCP for Google Calendar](https://github.com/deciduus/calendar-mcp)

## Quick Start

### 1. Prerequisites
- Python 3.10+
- Google Cloud Project with Calendar API enabled ([setup guide](https://github.com/deciduus/calendar-mcp))
- OpenRouter API key ([get free key](https://openrouter.ai/keys))

### 2. Installation
```bash
# Clone repository 
git clone https://github.com/LeeSeeQua1/mas-task-manager.git

# Install dependencies
pip install -r requirements.txt

# Setup calendar-mcp submodule
cd mas-task-manager
git clone https://github.com/deciduus/calendar-mcp.git
pip install -r requirements.txt
```

### 3. Configuration
Create `.env` file:
```env
OPENROUTER_KEY=sk-or-v1-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
GOOGLE_CALENDAR_CREDENTIALS_PATH=./calendar-mcp/.gcp-saved-tokens.json
```

### 4. Run the agent
```bash
python mas.py
```

## 💬 Example Interaction

```
Enter your task: Prepare presentation for ML hackathon

When would you like to prepare the presentation?
Your answer: the day after tomorrow
Date confirmed: Prepare presentation for ML hackathon at 2026-02-09 00:08:00

============================================================
FINAL RESULT
============================================================

Your ML Hackathon Prep


  #    Task                             Sub‑tasks                                                       Time   
 ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  1    Define Core Message              • Identify problem• Pinpoint key insight• Draft elevator        15 min  
                                        pitch
  2    Outline Presentation Structure   • Intro (1 slide)• Approach (3 slides)• Results (2 slides)•     10 min  
                                        Demo (1 slide)• Future & Q&A (1 slide)
  3    Collect Visual Assets            • Performance plots• Code screenshots• Logos                    20 min     
  4    Create Slide Deck                • Clean template• Title, agenda, headers• 5–7 bullets per       30 min    
                                        slide
  5    Add Speaker Notes                • Talking points• Key data & anecdotes                          15 min     
  6    Design Visuals & Animations      • Color‑blind friendly charts• Subtle transitions               15 min     
  7    Rehearse (Dry Run)               • 5 min per slide• Time yourself (10–12 min)• Optional video    20 min     
  8    Gather Feedback                  • Share with teammate/mentor• Quick edits (≤10 min)             10 min     
  9    Finalize & Export                • PPTX & PDF• Upload to portal• Cloud backup                    5 min     
  10   Prepare Backup Materials         • One‑page cheat sheet• USB/cloud link                          5 min     
  11   Rest & Mental Prep               • 5‑min break, hydrate, rehearse opening                        5 min     


Total Estimated Time: 2 h 30 min (150 min)
Buffer: 10 min (unexpected tweaks)
Completion Target: 14:30 (2 h 38 min from start)

───────────────────────────────────────────────────────────────────────────────────────────────────────────────
                                                      Calendar Status

 • Event Scheduled: 2026‑02‑09T00:08:00+03:00
   (This is the date/time you’ve set for the hackathon submission or final presentation. No conflicts reported.)

───────────────────────────────────────────────────────────────────────────────────────────────────────────────
```
