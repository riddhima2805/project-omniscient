## Thought process

so when i first read through the task i thought we have to create a full trained ai model . but considering the limited time that was not possible . also the task probably wants me to use a local llm like running a model on my own machine with the help of something like ollama rather then calling API like Gemini. I know that using the gemini api is a shortcut but i didnt have a choice also i am not able to test it on local llm.
i read the problem again and again so that i dont miss out on any details and help me understand what is actually being asked to do here. from than i decided to break down the problem into 3 parts mainly. it made it feel more doable because now i could think about each piece separately instead of the whole thing at once.

this code that i wrote is basically just API calls and python code which felt easy. the dataset was already provided and the template of main.py which was also given made my task a little more easier. so i thought to give it a try.

# interrogator

The interrogator hasd to do mainly three things frame a que and than send it to the suspect, and then make sense of the answer.

The making sense part was the tricky bit. i was basically stuck here for a long time as using llm call again and again is not a good idea its not optimized and also i will be of no use herethan i decided to convert every answer into structured triples like subject predicate object. So the sentence becomes ram was_at library. now we can actually check if ram said something different earlier which might be contradicting to hear.

# engine

this is the main part of the whole thing. it mainly contains 3 impo files which is contradiction_detector, investigative_loop and a suspicion_scorer there task is obv from their names. the investigative loop is basically it goes through each suspect, rounds after rounds, collecting info each time until it reaches a conclusion.
i went with a simple score based system. every suspect starts at zero. if they contradict themselves their score goes up. if they're ambiguous also than score goes up. if another suspect backs up their alibi the score decreases. whoever has the highest score at the end is the culprit.

The reason I didn't use an llm to do the reasoning is that it would just be a black box. the task specifically said the system needs to be auditable and explainable. with scoring we can look at the log and see exactly why someone was convicted for exa Maya contradicted herself about her location which gave her +3 points in scoreboard."

# things i am not sure about

i am not sure on whether to use more round of queing to increase the accuracy or focus on optimizing the code by reducing the number of tokens used by reducing the no of questioning rounds. so i have settled on 5 to be the maximum limit of questioning round. i am also not sure about the automatic follow up question by the interrogator.if a suspect mentions a new info in their statement then the interrogator automatically asks about it without being told to. It felt like a nice touch that shows the system can think a little independently but I kept it to just one follow up so it doesn't spiral and asks question endlessly.
