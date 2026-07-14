import urllib.request
import json

BASE_URL = "http://127.0.0.1:8000"

def test_endpoint(endpoint, payload):
    url = f"{BASE_URL}{endpoint}"
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    
    try:
        with urllib.request.urlopen(req) as response:
            res_data = response.read().decode("utf-8")
            return json.loads(res_data)
    except Exception as e:
        print(f"Error testing {endpoint}: {e}")
        return None

def verify_all():
    print("=== STARTING PROGRAMMATIC API VERIFICATION ===")
    
    # 1. Test Chat / Q&A
    print("\n1. Testing /api/chat...")
    chat_res = test_endpoint("/api/chat", {"message": "Which is the largest ocean?", "complexity": "default"})
    if chat_res and "reply" in chat_res:
        print("[SUCCESS] Chat API responded correctly.")
        print(f"Reply Preview: {chat_res['reply'][:100]}...")
        print(f"Keywords: {chat_res.get('additional_context')}")
    else:
        print("[FAILED] Chat API failed.")

    # 2. Test Quiz Generation
    print("\n2. Testing /api/quiz/generate...")
    quiz_res = test_endpoint("/api/quiz/generate", {"topic": "Pythagoras Theorem", "num_questions": 5})
    if quiz_res and "questions" in quiz_res:
        print("[SUCCESS] Quiz API responded correctly.")
        print(f"Topic: {quiz_res['topic']}")
        print(f"Questions Generated: {len(quiz_res['questions'])}")
        if len(quiz_res['questions']) > 0:
            q = quiz_res['questions'][0]
            print(f"First Question: {q['question']}")
            print(f"Options: {q['options']}")
            print(f"Correct: {q['correct_answer']}")
    else:
        print("[FAILED] Quiz API failed.")

    # 3. Test Summarization
    print("\n3. Testing /api/summarize...")
    sum_res = test_endpoint("/api/summarize", {
        "text": "FastAPI is a modern, fast (high-performance), web framework for building APIs with Python 3.8+ based on standard Python type hints. The key features are: Fast, Fast to code, Fewer bugs, Intuitive, Easy, Short, Robust, Standards-based.",
        "summary_type": "bullet-points"
    })
    if sum_res and "summary" in sum_res:
        print("[SUCCESS] Summarize API responded correctly.")
        print(f"Summary Output: {sum_res['summary']}")
        print(f"Original Words: {sum_res['word_count_original']} | Summary Words: {sum_res['word_count_summary']}")
    else:
        print("[FAILED] Summarize API failed.")

    # 4. Test Learning Path Roadmap
    print("\n4. Testing /api/recommend-path...")
    path_res = test_endpoint("/api/recommend-path", {"subject": "SQL"})
    if path_res and "difficulty_levels" in path_res:
        print("[SUCCESS] Learning Path API responded correctly.")
        print(f"Subject: {path_res['subject']}")
        print(f"Difficulty Levels: {[level['level'] for level in path_res['difficulty_levels']]}")
        for level in path_res['difficulty_levels']:
            print(f" - {level['level']}: {len(level['modules'])} modules")
    else:
        print("[FAILED] Learning Path API failed.")

    print("\n=== VERIFICATION COMPLETE ===")

if __name__ == "__main__":
    verify_all()
