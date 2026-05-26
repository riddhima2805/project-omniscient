class SuspectAgent:
    def __init__(self, data, victim, client, model):
        self.client = client
        self.model = model
        self.name = data.get("name", "Unknown")
        self.intro = data.get("introduction", "")
        self.story = data.get("story", "")
        self.task = data.get("task", "Answer truthfully.")
        prompt = f"You are {self.name}. {self.intro} {self.story} Detective is interrogating you about {victim}. {self.task}"
        self.history = [{"role": "system", "content": prompt}]
    def reply(self, q):
        self.history.append({"role": "user", "content": q})
        r = self.client.chat.completions.create(model=self.model, messages=self.history, temperature=0.6)
        a = r.choices[0].message.content
        self.history.append({"role": "assistant", "content": a})
        return a