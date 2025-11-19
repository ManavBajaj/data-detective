"""
Question prompts for each round of Operation Data Detective.

Contains the prompts shown to users for each question.
"""

QUESTION_PROMPTS = {
    1: {
        "title": "⭐ ROUND 1 — The Erratic Core",
        "prompt": """
Something in the central reactor modules is misbehaving.

Perry intercepts a diagnostic trail that mentions **"multiple thermal mismatches across inner core assemblies."**

Doof insists it's "just the toaster," but the logs say otherwise.

The instability seems to show up only when certain components stop behaving like their usual stable selves.

---

### Your Mission:

Search through the system diagnostics and identify which segment of the reactor keeps showing recurring abnormal patterns.

**Focus on rows that "don't look stable," and look for recurring identifiers in their log fragments.**

Those fragments point you toward something important outside this database.

---

💡 **Hint:** This forces you into `core_diagnostics_log`, filtering unstable/warn/critical statuses.
        """.strip()
    },
    2: {
        "title": "⭐ ROUND 2 — Flux is Off the Charts",
        "prompt": """
A sudden surge in the power network caused the entire subsystem grid to flicker.

OWCA's temporary flux analysers show a repeating signature that the power team annotated as **"refer to the flux documentation sets."**

Of course, Doof doesn't document anything properly, so the only way to find the right reference set is by examining the high-severity subsystems and noticing which report family keeps getting mentioned.

---

### Your Mission:

Filter the power subsystem mappings for unstable or high-impact entries, and spot which report family name is repeatedly pointed to in their fragments.

---

💡 **Hint:** Pushes you to `power_subsystems_map`, filtering severity ≥ 7.
        """.strip()
    },
    3: {
        "title": "⭐ ROUND 3 — Sentinel Panic Signals",
        "prompt": """
Doof tried "upgrading" the security system, which somehow made it more sensitive to everything, including his own voice echoes.

Now Perry receives a cluster of alerts tagged under **"escalated security vectors within sentinel processes."**

Some logs are noise, some are old, but among the highest-priority confirmed incidents, the same alert family keeps appearing.

---

### Your Mission:

Investigate the event archives for the most severe, confirmed anomalies, and identify which alert group the system repeatedly references.

---

💡 **Hint:** This drives you into `security_event_archive`, filtering priority >= 7 and revealed = true.
        """.strip()
    },
    4: {
        "title": "⭐ ROUND 4 — Configuration Drift",
        "prompt": """
The system configuration has suffered what Doof calls a **"minor scribble accident."**

Entire sections have been overwritten with… doodles?

Amidst all the chaos, OWCA notices repeated mentions of a particular configuration set used as a fallback for emergency overrides.

But the fragments are scattered across multiple entries.

---

### Your Mission:

Inspect the configuration index to discover which override-related manifest or group keeps reappearing within its metadata fragments.

---

💡 **Hint:** Pushes you to `system_config_index`, reading hint_fragment patterns around override manifests.
        """.strip()
    },
    5: {
        "title": "⭐ ROUND 5 — Blueprint Discontinuity",
        "prompt": """
Something is deeply wrong with the final reactor blueprint.

Half the nodes don't align, and Ferb would cry if he saw this drawing.

Perry digs into the blueprint integrity logs and notices that multiple analysis entries refer to a particular blueprint family used for the final-stage design.

These references only appear in certain structural test entries, not the healthy ones.

---

### Your Mission:

Identify which blueprint family the system keeps citing in the integrity fragments tied to failing or low-integrity components.

---

💡 **Hint:** Pushes you to `blueprint_integrity_report`, filtering integrity < 60.
        """.strip()
    }
}

FINAL_PROMPTS = {
    1: {
        "title": "⭐ FINAL PUZZLE A — Override Fragment A",
        "prompt": """
The Override Matrix is incomplete.

The Confusion-Inator's core lock can only be bypassed by reconstructing **Fragment A** of the override sequencing protocol.

OWCA's stolen logs indicate that **"Shard A is usually embedded in protocol references tied to decoder operations."**

---

### Your Mission:

Search within the override matrix entries connected to decoder-related systems.

The hints in those entries collectively point toward a specific protocol shard family stored outside this DB.

---

💡 **Hint:** Filter rows with `system_name LIKE '%decoder%'`.
        """.strip()
    },
    2: {
        "title": "⭐ FINAL PUZZLE B — Override Fragment B",
        "prompt": """
Time is almost up.

The Inator is seconds away from full logic rewrite.

**Fragment B** of the override sequence is hidden inside entries associated with **"failsafe lineage and legacy lock systems."**

---

### Your Mission:

Investigate override matrix rows tied to failsafe or legacy lock modules.

Determine which failsafe reference group continues to appear within their hint fragments.

---

💡 **Hint:** This points to `system_name` containing "core_lock" or "failsafe".
        """.strip()
    }
}

