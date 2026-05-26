import json
import os
import time
import logging
import argparse
from pathlib import Path
from openai import OpenAI
from dotenv import load_dotenv

from agents.interrogator import inquirer
from engine.investigative_loop import caseloop
from reports.case_report import wrapup
from utils.data_loader import read_cases, divid_cases
from utils.logger import bootlog

load_dotenv()
redline = 15


class SuspectAgent:

    def __init__(self, suspect_data, victim_name, model_client, model_name="default"):

        self.client = model_client
        self.model_name = model_name
        self.name = suspect_data.get("name", "unknown suspect")
        self.introduction = suspect_data.get("introduction", "")
        self.story = suspect_data.get("story", "")
        self.task = suspect_data.get("task", "answer que truthfully.")
        self.relation = suspect_data.get("relation", "")

        system_prompt = (
            f"u re {self.name}. dont break away from character.\n\n"
            f"### ur background ###\n{self.introduction}\n\n"
            f"### whats ur story nd timeline ###\n{self.story}\n\n"
            f"### Case relation ###\n"
            f"The detective is interrogating you regarding the murder of {victim_name}.\n\n"
            f"### ur behavioral DIRECTIVE ###\n{self.task}\n"
        )

        self.conversation_history = [
            {"role": "system", 
             "content": system_prompt}
        ]

    def interrogate(self, question: str) -> str:
        self.conversation_history.append({"role": "user", 
                                          "content": "que" })
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=self.conversation_history,
            temperature=0.6
        )
        answer = response.choices[0].message.content
        self.conversation_history.append({"role": "assistant", 
                                          "content": answer})
        return answer

    def reply(self, question: str) -> str:
        return self.interrogate(question)

    def rewind(self) -> list:
        return self.conversation_history[1:]


def make_client() -> OpenAI:
    return OpenAI(
        api_key=os.environ.get("GEMINI_API_KEY"),
        base_url="https://generativelanguage.googleapis.com/v1beta/openai"
    )


def runner(case: dict, gemini_client: OpenAI, model_name: str) -> dict:

    logger = logging.getLogger("detective.main")
    logger.info(
        f"Starting case: {case.get('id')} | Victim: {
        case['crime_scene']['victim']}"
        )

    start_time = time.time()
    crime_scene = case["crime_scene"]

    suspects = []
    for s in case["suspects_raw"]:
        suspect = SuspectAgent(
            suspect_data=s,
            victim_name=crime_scene["victim"],

            model_client=gemini_client,
            model_name=model_name,
        )
        suspects.append(suspect)
        

    interrogator = inquirer(
        
        crime_scene=crime_scene,

        gemini_client=gemini_client,
        model_name=model_name,
    )

    loop = caseloop(
        interrogator=interrogator,

        suspects=suspects,
        crime_scene=crime_scene,
        case_id=case.get("id", "unknown"),
    )
    result = loop.run()

    time_taken = time.time() - start_time

    reporter = wrapup(case_id=case.get("id", "unknown")
                      )
    report_path = reporter.generate(
        crime_scene=crime_scene,
        suspects=suspects,
        casebook=result["casebook"],

        verdict=result["verdict"],
        reasoning_chain=result["reasoning_chain"],

        tokens_used=result["tokens_used"],
        timetake=time_taken,
    )

    correct = result["verdict"] == case.get("answer")
    logger.info(
        f"case {case['id']} | Verdict: {result['verdict']} | "
        f"answer: {case.get('answer')} | {'right' if correct else 'wrong'}"

    )

    return {
        "case_id": case.get("id"),
        "verdict": result["verdict"],
        "correct_answer": case.get("answer"),
        "correct": correct,
        "report_path": report_path,
        "tokens_used": result["tokens_used"],
        "timetake": round(time_taken, 2),

    }


def main():
    parser = argparse.ArgumentParser(description="ai sherlock holmes")

    parser.add_argument("--data", type=str, 
                        default="dataset.json")
    parser.add_argument("--mode", type=str, 
                        choices=["train", "validate", "single"], 
                        default="validate")
    
    parser.add_argument("--case-id", 
                        type=str, default=None)
    
    parser.add_argument("--limit", type=int, default=None)

    parser.add_argument("--model", 
                        type=str, 
                        default="gemini-2.5-flash")
    parser.add_argument("--log-level", 
                        type=str, 
                        default="INFO",
                        choices=["DEBUG", "INFO", "WARNING", "ERROR"])
    args = parser.parse_args()

    bootlog(level=args.log_level)
    logger = logging.getLogger("detective.main")

    logger.info(f"loading data from {args.data}")

    dataset = read_cases(args.data)
    train_set, val_set = divid_cases(dataset, train_ratio=0.65)

    if args.mode == "train":
        cases = train_set

    elif args.mode == "validate":
        cases = val_set

    elif args.mode == "single":

        if not args.case_id:
            logger.error(" please put case idfor single mode.")
            return
        
        cases = [c for c in dataset if str(c.get("id")) == args.case_id]

        if not cases:
            logger.error(f"case id '{args.case_id}' not found.")
            return

    if args.limit:
        cases = cases[:args.limit]

    logger.info(f"running {len(cases)} cases | Model: {args.model}")

    gemini_client = make_client()
    results = []

    for i, case in enumerate(cases, 1):
        try:
            result = runner(case, gemini_client, args.model)
            results.append(result)
            status = "right" if result["correct"] else "wrong"
            print(f"[{i}/{len(cases)}] Case {result['case_id']}: {status} | Verdict: {result['verdict']} | Answer: {result['correct_answer']} | Tokens: {
                result['tokens_used']}"
                )
        except Exception as e:
            logger.error(f"error on case {case.get('id')}: {e}", exc_info=True)
            results.append({"case_id": case.get("id"), "error": str(e), "correct": False})


    solved = [r for r in results if r.get("correct")]

    accuracy = len(solved) / len(results) * 100 if results else 0
    total_tokens = sum(r.get("tokens_used", 0) for r in results)
    total_time = sum(r.get("timetake", 0) for r in results)

    print(f"\n{'='*45}")
    print(f"  summary ({args.mode.upper()})")
    print(f"  cases ran      : {len(results)}")
    print(f"  crrect        : {len(solved)}")
    print(f"  accuracy       : {accuracy:.1f}%")
    print(f"  total tokens   : {total_tokens:,}")
    print(f"  avg tokens per case: {int(total_tokens/len(results)) 
        if results else 0:,}"
    )
    print(f"  total time     : {total_time:.1f}s")
    print(f"{'='*45}")

    summary_path = Path("logs/results_summary.json")

    summary_path.parent.mkdir(exist_ok=True)

    with open(summary_path, "w") as f:
        json.dump(results, f, indent=2)

    logger.info(f"Results saved to {summary_path}")


if __name__ == "__main__":
    main()

