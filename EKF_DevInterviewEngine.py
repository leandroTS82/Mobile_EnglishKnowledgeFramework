"""
====================================================================================
 EKF_DevInterviewEngine.py
 Dev Interview Training Engine (Groq Only)
 Versão: V6.1 - Study + Interview + Review (Robusto)
====================================================================================
"""

import os
import sys
import json
import random
import requests
from itertools import cycle
from datetime import datetime

# =============================================================================
# BASE CONFIG
# =============================================================================

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from groq_keys_loader import GROQ_KEYS

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "openai/gpt-oss-20b"

STUDY_FILE = os.path.join(os.path.dirname(__file__), "study_history.json")
INTERVIEW_FILE = os.path.join(os.path.dirname(__file__), "interview_history.json")

# =============================================================================
# UTIL
# =============================================================================

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")

def wait_enter():
    input("\nPress ENTER to continue...")

# =============================================================================
# GROQ
# =============================================================================

_groq_key_cycle = cycle(random.sample(GROQ_KEYS, len(GROQ_KEYS)))

def get_next_groq_key():
    for _ in range(len(GROQ_KEYS)):
        key = next(_groq_key_cycle).get("key", "").strip()
        if key.startswith("gsk_"):
            return key
    raise RuntimeError("❌ Nenhuma GROQ API Key válida encontrada.")

def groq_json(prompt: str) -> dict:
    api_key = get_next_groq_key()

    response = requests.post(
        GROQ_URL,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        },
        json={
            "model": GROQ_MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.4
        },
        timeout=60
    )

    response.raise_for_status()
    raw = response.json()["choices"][0]["message"]["content"]
    raw_json = raw[raw.find("{"): raw.rfind("}") + 1]
    return json.loads(raw_json)

# =============================================================================
# FILE HANDLERS
# =============================================================================

def load_json(path, default):
    if not os.path.exists(path):
        return default
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

# =============================================================================
# PROMPTS
# =============================================================================

def build_study_prompt(area: str, level: str):
    return f"""
You are a senior backend architect teaching for interviews.

Topic: {area}
Level: {level}

Return ONLY JSON:

{{
  "overview": "...",
  "key_concepts": ["...", "..."],
  "common_mistakes": ["...", "..."],
  "study_question": "Generate ONE technical study question."
}}
"""

def build_interview_prompt(area: str, level: str):
    return f"""
You are a senior interviewer.

Area: {area}
Level: {level}

Return ONLY JSON:
{{ "question": "..." }}
"""

def build_evaluation_prompt(question: str, answer: str):
    return f"""
Evaluate this answer.

Question: "{question}"
Answer: "{answer}"

Return ONLY JSON:
{{
  "technical_score": 0,
  "clarity_score": 0,
  "architecture_score": 0,
  "english_level": "...",
  "feedback": "...",
  "improved_answer_example": "..."
}}
"""

# =============================================================================
# SELECT HELPERS
# =============================================================================

def select_level():
    while True:
        clear_screen()
        print("=== SELECT LEVEL ===")
        print("1 - Mid")
        print("2 - Senior")
        print("3 - Architect")
        print("\nv = voltar | s = sair")

        cmd = input("Option: ").strip().lower()

        if cmd == "s":
            sys.exit()
        if cmd == "v":
            return None

        level = {"1": "mid", "2": "senior", "3": "architect"}.get(cmd)
        if level:
            return level

def select_area():
    while True:
        clear_screen()
        print("=== SELECT AREA ===")
        print("1 - Microservices")
        print("2 - Event-Driven")
        print("3 - Azure")
        print("4 - AWS")
        print("5 - System Design")
        print("6 - Payments")
        print("\nv = voltar | s = sair")

        cmd = input("Option: ").strip().lower()

        if cmd == "s":
            sys.exit()
        if cmd == "v":
            return None

        area = {
            "1": "Microservices",
            "2": "Event-Driven Architecture",
            "3": "Azure",
            "4": "AWS",
            "5": "System Design",
            "6": "Payments Architecture"
        }.get(cmd)

        if area:
            return area

# =============================================================================
# STUDY MODE
# =============================================================================

def run_study_mode():
    level = select_level()
    if not level:
        return

    area = select_area()
    if not area:
        return

    clear_screen()
    print("📚 Generating study material...\n")

    study_data = groq_json(build_study_prompt(area, level))

    print("=== STUDY MATERIAL ===\n")
    print(study_data["overview"])

    print("\nKey Concepts:")
    for c in study_data["key_concepts"]:
        print(f" - {c}")

    print("\nCommon Mistakes:")
    for m in study_data["common_mistakes"]:
        print(f" - {m}")

    question = study_data["study_question"]

    print("\n🎯 Study Question:")
    print(question)

    print("\n1 - Answer now")
    print("2 - Answer later")
    print("v - voltar | s - sair")

    cmd = input("Option: ").strip().lower()

    history = load_json(STUDY_FILE, {"studies": []})

    entry = {
        "date": datetime.now().isoformat(),
        "area": area,
        "level": level,
        "question": question,
        "answer": None,
        "evaluation": None,
        "status": "pending"
    }

    if cmd == "1":
        print("\nType your answer:\n")
        answer = input("> ")

        evaluation = groq_json(build_evaluation_prompt(question, answer))

        entry["answer"] = answer
        entry["evaluation"] = evaluation
        entry["status"] = "answered"

        clear_screen()
        print("=== RESULT ===\n")
        show_evaluation(evaluation)
        wait_enter()

    history["studies"].append(entry)
    save_json(STUDY_FILE, history)

# =============================================================================
# INTERVIEW MODE
# =============================================================================

def run_interview_mode():
    level = select_level()
    if not level:
        return

    area = select_area()
    if not area:
        return

    clear_screen()
    print("🧠 Generating interview question...\n")

    question = groq_json(build_interview_prompt(area, level))["question"]

    print("=== INTERVIEW QUESTION ===\n")
    print(question)

    print("\nType your answer:\n")
    answer = input("> ")

    evaluation = groq_json(build_evaluation_prompt(question, answer))

    clear_screen()
    print("=== RESULT ===\n")
    show_evaluation(evaluation)

    history = load_json(INTERVIEW_FILE, {"interviews": []})
    history["interviews"].append({
        "date": datetime.now().isoformat(),
        "area": area,
        "level": level,
        "question": question,
        "answer": answer,
        "evaluation": evaluation
    })
    save_json(INTERVIEW_FILE, history)

    wait_enter()

# =============================================================================
# REVIEW MODE (ROBUSTO)
# =============================================================================

def run_review_mode():
    history = load_json(STUDY_FILE, {"studies": []})["studies"]

    if not history:
        print("No study history found.")
        wait_enter()
        return

    while True:
        clear_screen()
        print("=== STUDY HISTORY ===\n")

        for i, h in enumerate(history):
            question_text = h.get("question") or h.get("overview") or "No data"
            preview = question_text[:60].replace("\n", " ") + "..."
            status = h.get("status", "legacy")
            print(f"{i+1} - {h.get('area','?')} | {h.get('level','?')} - {preview} ({status})")

        print("\nv = voltar | s = sair")

        cmd = input("Option: ").strip().lower()

        if cmd == "s":
            sys.exit()
        if cmd == "v":
            return

        if cmd.isdigit():
            index = int(cmd) - 1
            if 0 <= index < len(history):
                review_study_entry(history, index)

# =============================================================================
# REVIEW DETAIL (ROBUSTO)
# =============================================================================

def review_study_entry(history, index):
    entry = history[index]

    clear_screen()
    print("=== STUDY DETAIL ===\n")

    question_text = entry.get("question") or entry.get("overview") or "No question stored"
    print("Question:\n", question_text)

    if entry.get("status") == "pending":
        print("\n1 - Answer now")
        print("v - voltar")

        cmd = input("Option: ").strip().lower()

        if cmd == "1":
            print("\nType your answer:\n")
            answer = input("> ")

            evaluation = groq_json(
                build_evaluation_prompt(question_text, answer)
            )

            entry["answer"] = answer
            entry["evaluation"] = evaluation
            entry["status"] = "answered"

            save_json(STUDY_FILE, {"studies": history})

            clear_screen()
            print("=== RESULT ===\n")
            show_evaluation(evaluation)
            wait_enter()
    else:
        print("\nYour Answer:\n", entry.get("answer"))
        print("\nEvaluation:\n")
        if entry.get("evaluation"):
            show_evaluation(entry["evaluation"])
        else:
            print("No evaluation stored.")
        wait_enter()

# =============================================================================
# SHARED DISPLAY
# =============================================================================

def show_evaluation(evaluation):
    print(f"Technical: {evaluation.get('technical_score',0)}/10")
    print(f"Clarity: {evaluation.get('clarity_score',0)}/10")
    print(f"Architecture: {evaluation.get('architecture_score',0)}/10")
    print(f"English: {evaluation.get('english_level','N/A')}")
    print("\nFeedback:")
    print(evaluation.get("feedback",""))
    print("\nImproved Example:")
    print(evaluation.get("improved_answer_example",""))

# =============================================================================
# MAIN
# =============================================================================

def main():
    while True:
        clear_screen()
        print("=== EKF DEV INTERVIEW ENGINE ===\n")
        print("1 - Interview Mode")
        print("2 - Study Mode")
        print("3 - Review Study History")
        print("\ns = sair")

        cmd = input("Option: ").strip().lower()

        if cmd == "s":
            break
        if cmd == "1":
            run_interview_mode()
        if cmd == "2":
            run_study_mode()
        if cmd == "3":
            run_review_mode()

if __name__ == "__main__":
    main()