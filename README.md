# Agentic detective

A transparent AI detective system for solving murder mysteries with the help of multi-agent LLM interrogation and rule-based reasoning.

---

## System Architecture

├── main.py  
├── agents/
│ └── interrogator.py  
├── engine/
│ ├── investigative_loop.py  
│ ├── contradiction_detector.py  
│ └── suspicion_scorer.py  
├── reports/
│ └── case_report.py  
├── utils/
│ ├── llm_client.py  
│ ├── data_loader.py  
│ └── logger.py  
├── data/
│ └── dataset.json  
├── logs/  
├── reports/output/

## Methodology and design choices

## Format for testimony is structured triples

Each suspect's answer is converted to structured triples:

{ "subject": "James", "predicate": "was_at", "object": "library", "negated": false, "confidence": 1, "source": "James Prichard" }

we have used this format because it enables us to catch the contradiction in statements early If a suspect says he was_at: swimming pool and later says that he was_at: his room the code catches that automatically by comparing without use of any AI. If we stored simple text then, we will need another AI call to figure out those two sentences contradict each other.we always know what suspect said what thing also every claim can be verified with the help of source. also locations are stored consistently as was_at: library , so we can build a map of where everyone was at what time .The task mentions this kind of structured reasoning scores highe

### Reasoning Engine uses rule based suspicion scoring

Every suspect starts at score 0. Scores change based on explicit, logged rules:

| Event                                                       | Score Change    |
| ----------------------------------------------------------- | --------------- |
| internal contradiction                                      | +3              |
| cross suspect contradiction                                 | +2              |
| avoiding direct answer                                      | +1 per instance |
| Alibi confirmed by another suspect so story got credibility | -2              |

**Why I have rule-based over LLM reasoning?**
wWe intentionally avoid letting the LLM directly decide guilty.instead the LLM asks ques and the rules decide the score.
Here every score change has a reason.
LLM's are based on probabilities same inputs produce same outputs. if we use rules then we can avoid these
If gpt did the reasoning too then we will require more tokens so no extra LLM call . python call handles these things which is cheaper.
Verdict is declared when any suspect exceeds the verdict threshold which is 4 after at least 2 rounds. If the confusion limit which is 15 que is hit, the highest scorer is declared as guilty.

### Interrogator dynamic personalities

i have chosen different personas because differennt personas reveal different info.

Available personalities: `neutral`, `sympathetic`, `hostile`, `analytical`.

### Communication protocol

The reasoning engine sends a list of keywords basically

```python
{ "que_topic": str, "follow_up_hint": str | None }
```

The interrogator generates the exact que wording and may ask one follow-up que max to max if a new unknown character appears in the suspect's story. if we add more than one follow up que then llms will spiral endlessly and our code wont be optimized. All other ques are directed by the engine.

## Suspect agents: isolated conversation history

Each suspect maintains its own conversation history.suspect A might accidentally know Suspect B’s answers.

## Performance metrics

it tells us about system quality

```bash
python3 main.py --mode validate
```

example output will look something like this

```
Cases run     : 10
Correct       : 5
Accuracy      : 50.00%
Total tokens  : 596
```

Metrics that will be reported in final report
accuracy rate
average tokens per case
average ques per case
average time per case

---

## Setup guide

first set your gemini API key . and download the packages by running this command in ur terminal.
create a .env file and paste ur key in there.

```bash
pip3 install openai python-dotenv
```

### 3. for running the system

if we want to measure the real accuracy of our model then we run it on the validation set which the system has never seen. this gives us an honest answer that whether our system is useful or not.
we are basically testing our system on cases it has not seen during development.

```bash
python3 main.py --mode validate --data data/dataset.json
```

**develop on training cases:**

```bash
python3 main.py --mode train --data data/dataset.json
```

**Run a single specific case:**

```bash
python3 main.py --mode single --case-id case_001 --data data/dataset.json
```
