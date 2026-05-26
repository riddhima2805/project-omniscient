import logging
from typing import Optional
from engine.contradiction_detector import mismatch
from engine.suspicion_scorer import doubtmeter

logger = logging.getLogger("detective.loop")


class caseloop:
    def __init__(self, interrogator, suspects, crime_scene, case_id):
        self.interrogator = interrogator
        self.suspects = suspects
        self.crime_scene = crime_scene
        self.case_id = case_id
        self.testimony_bank = {s.name: [] for s in suspects}
        self.casebook = []
        self.reasoning_chain = []
        self.scorer = doubtmeter([s.name for s in suspects])
        self.detector = mismatch()
        self.tokens_used = 0

    def run(self):
        self._log("inquiry started.", "start")

        verdict = None
        for rnd in range(1, 5):
            for suspect in self.suspects:
                directive = self.craft_guidance(suspect, rnd)

                if hasattr(self.interrogator, 'set_persona') and directive.get("persona"):
                    self.interrogator.set_persona(directive["persona"])


                testimony = self.interrogator.ask(suspect, directive)
                self.tokens_used += testimony.get("tokens_used", 0)

                self.testimony_bank[suspect.name].extend(testimony["propositions"])
                self.casebook.append({
                    "round": rnd,
                    "suspect": suspect.name,
                    "que": testimony["question"],
                    "answer": testimony["raw_answer"],

                    "propositions": testimony["propositions"],

                    "follow_up": testimony.get("follow_up_done", False),
                })

                for c in self.detector.logic_clashes(self.testimony_bank[suspect.name]):
                    self.scorer.add_score(suspect.name, 3, f"Internal contradiction: {c}")
                    self._log(f"Contradiction in {suspect.name}: {c}", "contradiction")

                for suspect_b, c in self.detector.conflict_map(suspect.name, testimony["propositions"], self.testimony_bank):
                    self.scorer.add_score(suspect.name, 2, f"contradicts {suspect_b}: {c}")
                    self._log(f"{suspect.name} contradicts {suspect_b}: {c}", "cross_contradiction")

                evasive = sum(1 for p in testimony["propositions"] if p.get("confidence") == -1)

                if evasive > 0:
                    self.scorer.add_score(suspect.name, evasive, f"Evasive on {evasive} point(s)")

                self._check_alibi(suspect.name)

            if rnd >= 2:
                verdict = self._judge_suspects()
                if verdict:
                    self._log(f"Verdict: {verdict} is the murderer.", "verdict")
                    break

        if not verdict:
            verdict = self.toprank()
            self._log(f"Final verdict: {verdict}", "verdict")

        return {
            "verdict": verdict,
            "investigation_log": self.casebook,
            "reasoning_chain": self.reasoning_chain,
            "tokens_used": self.tokens_used,
        }

    def craft_guidance(self, suspect, round_num):
        persona = "neutral"
        if round_num == 2:
            persona = "analytical"
        elif round_num == 3:
            persona = "sympathetic"
        elif round_num >= 4:
            persona = "hostile"

        if round_num == 1:
            return {"que_topic": f"whereabouts at {self.crime_scene['time']}", "follow_up_hint": f"Crime occurred at {self.crime_scene['location']}.", "persona": persona}
        elif round_num == 2:
            return {"que_topic": f"relation with victim {self.crime_scene['victim']}", "follow_up_hint": None, "persona": persona}
        else:
            score = self.scorer.scoreboard().get(suspect.name, 0)
            if score >= 3:
                return {"que_topic": "inconsistencies in their previous statements", 
                        "follow_up_hint": "point out  that their story has changed.", "persona": persona}
            
            return {"que_topic": "anyone else who might have had a motive", 
                    "follow_up_hint": "ask if they noticed anything unusual.", "persona": persona}

    def _judge_suspects(self) -> Optional[str]:
        for name, score in self.scorer.scoreboard().items():
            if score >= 15:
                self._log(f"{name} hit threshold with score {score}.", 
                          "threshold")
                return name
        return None

    def toprank(self) -> Optional[str]:
        scores = self.scorer.scoreboard()
        return max(scores, key=scores.get) if scores else None

    def _check_alibi(self, suspect_name):
        for other_name, props in self.testimony_bank.items():
            if other_name == suspect_name:
                continue
            for prop in props:
                if prop["subject"] == suspect_name and prop["predicate"] in ("was_at", "seen_at", "with") and not prop["negated"] and prop["confidence"] == 1:
                    self.scorer.add_score(suspect_name, -2, f"alibi validatedd by {other_name}")
                    self._log(f"{suspect_name}'s alibi validated by {other_name}.", "alibi")

    def _log(self, message, step_type="info"):
        self.reasoning_chain.append({
            "step": len(self.reasoning_chain) + 1,
            "type": step_type,
            "message": message,
            "scores_snapshot": self.scorer.scoreboard(),
        })
        logger.info(f"[{step_type.upper()}] {message}")