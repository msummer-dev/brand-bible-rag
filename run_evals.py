import json
from ask_docs import ask
from ask_docs import client

def judge(question, expected_answer, answer):
    prompt = f"""Question: {question}
Expected answer: {expected_answer}
Actual answer: {answer}
Does the actual answer contain the expected fact? Reply with only PASS or FAIL."""
    #print(prompt)
    with client.beta.messages.stream(
        model="claude-opus-5-5",
        max_tokens=64000,
        # If a safety check declines the request, retry on a fallback model.
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        messages=[{"role": "user", "content": prompt}],
    ) as stream:

        message = stream.get_final_message()

        for block in message.content:
            if block.type == "text":
                return "PASS" in block.text.strip()
            


with open("evals.json") as f:
    evals = json.load(f)
score = 0
for item in evals:
    answer, _ = ask(item["question"])
    if item["in_docs"]:
        passed = judge(item["question"], item["expected"], answer)
    else:
        passed = "i don't know" in answer.lower()
    if passed:
        score +=1

    print("PASS" if passed else "FAIL", item["question"])
    if not passed:
        print(answer)
   
print(f"{score}/{len(evals)}")