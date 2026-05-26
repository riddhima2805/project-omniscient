import json
from datetime import datetime
from pathlib import Path

class wrapup:
    def __init__(self, case_id):
        self.case_id = case_id
        self.dir = Path("reports/output"); self.dir.mkdir(parents=True, exist_ok=True)
    def generate(self, crime_scene, suspects, casebook, verdict, reasoning_chain, errors=None, tokens_used=0, timetook=0.0):
        errors = errors or []
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        md_path = self.dir / f"case_{self.case_id}_{timestamp}.md"
        json_path = self.dir / f"case_{self.case_id}_{timestamp}.json"
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(f"# Case {self.case_id}\nVerdict: {verdict}\n")
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump({
                "case_id": self.case_id,
                "timestamp": timestamp,
                "crime_scene": crime_scene,
                "verdict": verdict,
                "reasoning_chain": reasoning_chain,
                "casebook": casebook,
                "errors": errors,
                "metrics": {
                    "tokens_used": tokens_used,
                    "timetook": timetook,
                    "total_ques": len(casebook),
                },
            }, f, indent=2)
        return str(md_path)
        f"Q: {entry['question']} | A: {entry['answer']}"
            

        response = call_llm(
            system="u are a professional crime report writer. pls be fact based and concise.",
            user=(
                f"pls write the rebuild timeline of this case.\n"

                f"Victim: {crime_scene['victim']}\n"
                f"Location: {crime_scene['location']}\n"
                f"Time: {crime_scene['time']}\n\n"
                f"Testimonies:\n" + "\n".join(testimony_lines) + f"\n\n"
                f"Verdict: {verdict} is the murderer.\n\n"
                f"plain text only pls, no headers or bullets:"
            ),
        )
        return response["text"].strip()

    def _build_markdown(self, crime_scene, 
                        suspects, casebook, verdict,
                        reasoning_chain, narrative, 
                        errors, tokens_used,
                        timetook, timestamp) -> str:
        lines = []

        lines.append(f"# Case report- {self.case_id}")
        lines.append(f"generated at- {timestamp}  ")

        lines.append(f"victim- {crime_scene['victim']}  ")
        lines.append(f"location- {crime_scene['location']}  ")

        lines.append(f"Time of death:** {crime_scene['time']}  ")
        lines.append("")

        lines.append("---")
        lines.append("# verdict")
        lines.append(f"The murderer is- {verdict}" if verdict else "inconclusive")
        lines.append("")

        lines.append("## ordered rebuild")

        lines.append(narrative)
        lines.append("")

        lines.append("---")
        lines.append("## Suspects")
        for s in suspects:
            lines.append(
                f"### {getattr(s, 'name', 'Unknown')}"
                         )
            if getattr(s, "relation", ""):
                lines.append(f"- relation: {s.relation}")

            lines.append("")
        lines.append("## detective reasoning Chain")
        lines.append("")
        for step in reasoning_chain:
            lines.append(f"Step {step['step']} [{step['type'].upper()}]: {step['message']}")
            if step.get("scores_snapshot"):
                scores_str = ", ".join(f"{k}: {v}" for k, v in step["scores_snapshot"].items())
                lines.append(f"  *Scores: {scores_str}*")

            lines.append("")

        lines.append("## interrogation transcript")
        for entry in casebook:
            lines.append(f"### round {entry['round']} — {entry['suspect']}")
            lines.append(f"Q- {entry['question']}")
            lines.append(f"A- {entry['answer']}")
            if entry.get("follow_up"):
                lines.append("[automatic follow-up]")

            if entry.get("propositions"):
                lines.append("extracted propositions-")
                for prop in entry["propositions"]:
                    neg = "NOT " if prop.get("negated") else ""
                    lines.append(
                        f"  - {prop['subject']} {neg}{prop['predicate']} "

                        f"{prop['object']} (confidence: {prop.get('confidence', '?')})"
                    )
            lines.append("")

        lines.append(" # computational costs")
        lines.append(f"- total tokens used:  {tokens_used:,}")


        lines.append(f"- total que asked: {len(casebook)}")
        lines.append(
            f"- time taken: {timetook:.2f} seconds"
                     )
        lines.append("")

        return "\n".join(lines)