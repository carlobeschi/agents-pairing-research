"""Collaboration protocols. A protocol = system prompt + a fixed schedule of (agent, role) turns.

Invariants shared by every protocol (the "all other conditions the same" part):
  * same model and effort for every agent; every turn is one stateless call with the shared transcript
  * same tool: after every code turn the harness runs the PUBLIC tests and appends the report to the transcript
  * same final-answer rule: the last program written is scored on HIDDEN tests
  * budgets are reported per protocol (calls, code turns, tokens) so comparisons can be cost-matched

Add a protocol by adding an entry to PROTOCOLS; keep `code` roles ending in a ```python block.
"""

COMMON = (
    "You are an expert competitive programmer. Programs are Python 3, read from standard input and "
    "write to standard output. Inputs can be large, so the solution must also be fast enough "
    "(about 1e7-1e8 simple operations in Python within a few seconds). Public tests are run automatically "
    "after every program is written and their results appear in the transcript; hidden tests decide the final grade."
)

TEAM = "You work in a team of two programmers, {me} and {other}, who share one transcript."

ROLE_PROMPTS = {
    # --- solo -----------------------------------------------------------------
    "solo_code": (
        "Write a complete solution. If there is earlier work in the transcript, improve on it using the test "
        "results and your own reflections. Briefly reason, then give the full program in one ```python block."
    ),
    "solo_reflect": (
        "Do not write a full program this turn. Critically check the latest program: correctness on edge cases, "
        "time complexity against the constraints, and any failing public test. List concrete problems and fixes."
    ),
    # --- adversarial review ---------------------------------------------------
    "adv_author": (
        "You are the AUTHOR; the solution is yours alone. {other} is an adversarial REVIEWER whose job is to break "
        "your code. Write (or revise) a complete solution, addressing every valid point the reviewer raised and "
        "rebutting invalid ones. Briefly reason, then give the full program in one ```python block."
    ),
    "adv_reviewer": (
        "You are the ADVERSARIAL REVIEWER. You did not write this code and your goal is to find what is wrong with "
        "it. Attack the latest program: hunt for wrong-answer cases (construct concrete counterexample inputs), "
        "edge cases, overflow/precision issues and inputs that make it too slow. Be skeptical and specific. "
        "Do not write a full program; give findings and the fixes you demand."
    ),
    # --- pair programming -----------------------------------------------------
    "pair_navigator_kickoff": (
        "You are the NAVIGATOR in a pair-programming session; {other} is the DRIVER and will type the code next. "
        "Before any code exists, think out loud with your partner: restate the problem, propose the algorithm and "
        "its complexity, and flag the edge cases to handle. Do not write the full program."
    ),
    "pair_driver": (
        "You are the DRIVER in a pair-programming session; {other} is your NAVIGATOR and you share ownership of the "
        "code. Build on the shared work and your partner's guidance (you may push back if you see a better way). "
        "Briefly reason, then give the full current program in one ```python block."
    ),
    "pair_navigator": (
        "You are the NAVIGATOR in a pair-programming session; {other} just drove and you share ownership of the "
        "code. Looking at the shared program and test results, guide the next step together: confirm what is right, "
        "point out bugs, missed edge cases or performance risks, and suggest the concrete next change. You will "
        "take over the keyboard next if roles swap. Do not write the full program."
    ),
}

CODE_ROLES = {"solo_code", "adv_author", "pair_driver"}

PROTOCOLS = {
    # 5 calls, 3 code turns, 1 agent
    "solo": dict(agents=1, schedule=[("A", "solo_code"), ("A", "solo_reflect"), ("A", "solo_code"),
                                     ("A", "solo_reflect"), ("A", "solo_code")]),
    # 5 calls, 3 code turns, 2 agents, fixed roles, adversarial stance
    "adversarial": dict(agents=2, schedule=[("A", "adv_author"), ("B", "adv_reviewer"), ("A", "adv_author"),
                                            ("B", "adv_reviewer"), ("A", "adv_author")]),
    # 5 calls, 3 code turns, 2 agents, swapping roles, cooperative stance
    "pair": dict(agents=2, schedule=[("A", "pair_driver"), ("B", "pair_navigator"), ("B", "pair_driver"),
                                     ("A", "pair_navigator"), ("A", "pair_driver")]),
    # 6 calls: pair with a navigator kickoff before any code (extra non-code turn; compare cost-matched)
    "pair_plan": dict(agents=2, schedule=[("B", "pair_navigator_kickoff"), ("A", "pair_driver"),
                                          ("B", "pair_navigator"), ("B", "pair_driver"),
                                          ("A", "pair_navigator"), ("A", "pair_driver")]),
}

NAMES = {"A": "Alex", "B": "Blair"}


def system_prompt(protocol, agent):
    p = PROTOCOLS[protocol]
    if p["agents"] == 1:
        return COMMON
    other = NAMES["B" if agent == "A" else "A"]
    return COMMON + " " + TEAM.format(me=NAMES[agent], other=other)


def turn_instruction(role, agent):
    other = NAMES["B" if agent == "A" else "A"]
    return ROLE_PROMPTS[role].format(me=NAMES[agent], other=other)
