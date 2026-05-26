import json

PERSONAS = {
    "neutral": [
        "he asks open-ended and  fact based ques.",
        "he also maintains a calm tone.",
        "he focuses on timeline and location facts.",
    ],
    "sympathetic": [
        " he expresses empathy before asking ques.",
        "he frames ques softly, as if helping the suspect tell their story while in reality he is manipulating them for getting info.",
        "he never uses rude language.",
    ],
    "hostile": [
        " he challenges the suspect's statements directly.",
        "he points out inconsistencies in the statements immediately.",

    ],
    "analytical": [
        "he asks for particular times, locations, and names.",
        "he requests evidence for every claim.",
        "he summarizes things what was said before asking the next que.",
    ],

}

class Examiner:
    def __init__(self, crime_scene, client, model, persona="neutral"):


        self.crime_scene = crime_scene
        self.client = client
        self.model = model
        self.known = {
            crime_scene["victim"],
                 crime_scene["location"]
                      }
        self.persona = persona

    def set_persona(self, persona):
        if persona in PERSONAS:
            self.persona = persona

    def _prompt(self):
        rules = "\n".join(f"- {r}" for r in PERSONAS[self.persona])


        return (
            f"detective persona: {self.persona}\n"
            f"rules:\n{rules}\n"
            f"victim: {self.crime_scene['victim']}\n"
            f"location: {self.crime_scene['location']}\n"
            f"time: {self.crime_scene['time']}\n"
            f"pls ask 1 focused que."
        )

    def ask(self, suspect, directive):
        if directive.get("persona"):
            self.set_persona(directive["persona"])
        user_prompt = f"Ask about: {directive['que_topic']}."
        if directive.get("follow_up_hint"):
            user_prompt += f" Hint: {directive['follow_up_hint']}"

        q = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "system", 
                       "content": self._prompt()}, 
                       {"role": "user",
                        "content": user_prompt}],
            temperature=0.4,
        )
        question = q.choices[0].message.content.strip()
        answer = suspect.reply(question)
        ex = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "system", 
                       "content": "pls extract factual claims as json triples."},
                      {"role": "user", 
                       
                       "content": f"Suspect: {suspect.name}\nQ: {question}\nA: {answer} json array only"
                       }],
            temperature=0.0,
        )
        props = self._parse(ex.choices[0].message.content, suspect.name)
        for p in props:

            self.known.add(p.get("subject", ""))

            self.known.add(p.get("object", ""))
        return {"que": question, "raw_answer": answer, "propositions": props}
    

    def _parse(self, raw, suspect_name):


        try:
            data = json.loads(raw.strip().strip("```json").strip("```").strip())

            return [
                {
                "subject": str(item.get("subject", suspect_name)),
                "predicate": str(item.get("predicate", "unknown")),
                "object": str(item.get("object", "")),
                "negated": bool(item.get("negated", False)),
                "confidence": int(item.get("confidence", 0)),
                "source": suspect_name,
            } for item in data if isinstance(item, dict)]
        except Exception:
            return []