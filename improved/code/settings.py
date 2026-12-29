"""Every choice the paper leaves open, as a named switch (see out/choices.tsv for the place in the paper)."""

LOG_BASE = "e"               # C1: "e" (natural) or "10"
TIME_UNIT = "minutes"        # C2
IDLE_TIME = "span"           # C3: "span" (workspace_created to last interaction) or "active" (gaps cut at IDLE_CAP_MINUTES)
IDLE_CAP_MINUTES = 10.0      # C3, used only when IDLE_TIME = "active"
NONCOMPLETERS = "include"    # C4: "include" or "drop"
MISSING_TOPLANG = "listwise"  # C5: rows with a blank are dropped only from models that use TopLangCpp
SE_TYPE = "classical"        # C6: "classical", "HC1" or "HC3"
CONSTANT = True              # C7
CI_TYPE = "t"                # C8: "t" (n-k df) or "normal"
HOURS_CUT = 5                # C9: AvgProgHrsDay = 1 if hours per day >= HOURS_CUT
HIGH_FREQ = ["A few times a week", "Daily", "Several times a day"]  # C10: answers meaning more than once a week
BLANK_AREA = "zero"          # C10: "zero" or "missing"
EXPERTISE_CODES = {"Learner": 0, "Practitioner": 1, "Advanced": 2, "Expert": 3}  # C12 (middle labels ours)
AI_ARM = "AI"                # C13
TTEST_SAMPLE = "completers"  # C15: "completers" or "all"

N_AREAS = 13                 # p. 6: the questionnaire columns ai_freq_<area> are read from the file header; there must be 13

MODELS = {  # Table III, Models 1 to 3
    "model1_complete": ["ExpCon", "AvgProgHrsDay", "Level", "NbrHighFreqAreas", "TopLangCpp", "DataLogExp"],
    "model2_dev": ["ExpCon", "AvgProgHrsDay", "Level", "NbrHighFreqAreas"],
    "model3_task": ["ExpCon", "TopLangCpp", "DataLogExp"],
}
MAIN_MODEL = "model2_dev"
