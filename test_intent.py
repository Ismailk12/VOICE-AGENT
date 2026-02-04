from dspy_brain import decide_action

def test_intent():
    print("Testing 'Open YouTube'...")
    result = decide_action("Open YouTube")
    print(f"Result: {result}")
    
    if result['action'] == 'open_url' and 'youtube' in result['target']:
        print("PASS: Correctly classified as open_url")
    else:
        print("FAIL: Incorrect classification")

if __name__ == "__main__":
    test_intent()
