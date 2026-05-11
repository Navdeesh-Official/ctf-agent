from backend.loop_detect import LoopDetector

def test_loop_detector_basic():
    detector = LoopDetector(warn_threshold=2, break_threshold=3)

    # First call
    assert detector.check("test_tool") is None
    assert detector.last_sig == "test_tool"

    # Second call (warn threshold)
    assert detector.check("test_tool") == "warn"

    # Third call (break threshold)
    assert detector.check("test_tool") == "break"

def test_loop_detector_args_handling():
    detector = LoopDetector()

    # Dict args
    detector.check("tool", {"b": 2, "a": 1})
    assert detector.last_sig == 'tool:{"a": 1, "b": 2}'

    # String args
    detector.check("tool", "some_string")
    assert detector.last_sig == "tool:some_string"

    # Truncation
    long_arg = "x" * 1000
    detector.check("tool", long_arg)
    assert len(detector.last_sig) == 5 + 500 # "tool:" + 500 chars
    assert detector.last_sig == f"tool:{long_arg[:500]}"

def test_loop_detector_window_eviction():
    # Small window for testing
    detector = LoopDetector(window=3, warn_threshold=2, break_threshold=3)

    assert detector.check("a") is None # ['a']
    assert detector.check("b") is None # ['a', 'b']
    assert detector.check("a") == "warn" # ['a', 'b', 'a']

    # Next call evicts first 'a'
    assert detector.check("c") is None # ['b', 'a', 'c']

    # 'a' count is now 1, so calling 'a' again should be "warn" (count=2)
    assert detector.check("a") == "warn" # ['a', 'c', 'a']

def test_loop_detector_reset():
    detector = LoopDetector(warn_threshold=2)
    detector.check("tool")
    assert detector.last_sig == "tool"

    detector.reset()
    assert detector.last_sig == ""
    assert detector.check("tool") is None # Should not warn because it was reset

def test_loop_detector_empty_last_sig():
    detector = LoopDetector()
    assert detector.last_sig == ""

def test_loop_detector_different_tools_no_loop():
    detector = LoopDetector(warn_threshold=3)
    assert detector.check("tool1") is None
    assert detector.check("tool2") is None
    assert detector.check("tool1") is None # count is 2, threshold is 3
