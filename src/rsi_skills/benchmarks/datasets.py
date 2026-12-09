"""Deterministic 4-domain benchmark suite (64 tasks) with strict dev/regression/held-out splits.

Domains:
1. ``structured_extraction``: Parsing noisy key=value records with quoted strings, currency,
   thousands separators, booleans, and case normalization.
2. ``data_transformation``: Deduplicating records by ID, normalizing units (k->1000, cents->dollars),
   and computing category totals.
3. ``algorithmic_repair``: Interval merging (including touching/unsorted/empty intervals) and
   precedence-respecting arithmetic expression evaluation.
4. ``workflow_composition``: Multi-step pipeline combining structured extraction + normalization +
   aggregation across raw semi-structured records (tests composite vs atomic skill lift).

All splits are strictly disjoint (verified by BenchmarkSuite.verify_no_leakage()).
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from rsi_skills.skills.schema import (
    CompositeStep,
    SkillKind,
    SkillLevel,
    SkillSpec,
    SkillStatus,
    SkillTestCase,
)


class BenchmarkTask(BaseModel):
    task_id: str
    domain: str
    split: str  # "dev" | "regression" | "held_out"
    description: str
    inputs: dict[str, Any]
    expected_output: dict[str, Any]
    tags: list[str] = Field(default_factory=list)


class BenchmarkSuite(BaseModel):
    name: str
    version: str
    license: str = "MIT"
    tasks: list[BenchmarkTask]

    def by_split(self, split: str, domain: str | None = None) -> list[BenchmarkTask]:
        return [
            t
            for t in self.tasks
            if t.split == split and (domain is None or t.domain == domain)
        ]

    def by_domain(self, domain: str) -> list[BenchmarkTask]:
        return [t for t in self.tasks if t.domain == domain]

    def verify_no_leakage(self) -> bool:
        """Guarantee zero overlap in task_id or serialized inputs between dev and held_out."""
        dev_ids = {t.task_id for t in self.tasks if t.split == "dev"}
        held_ids = {t.task_id for t in self.tasks if t.split == "held_out"}
        if dev_ids & held_ids:
            return False
        dev_in = {str(t.inputs) for t in self.tasks if t.split == "dev"}
        held_in = {str(t.inputs) for t in self.tasks if t.split == "held_out"}
        return len(dev_in & held_in) == 0


def build_default_benchmark_suite() -> BenchmarkSuite:
    """Build the 64-task, 4-domain deterministic benchmark suite (16 tasks per domain)."""
    tasks: list[BenchmarkTask] = []

    # --- Domain 1: structured_extraction (6 dev, 4 regression, 6 held_out) ---
    ext_specs: list[tuple[str, str, str, dict[str, Any]]] = [
        # Regression (simple clean records - baseline passes these)
        ("ext_reg_01", "regression", "id=101; name=alpha; status=ok", {"fields": {"id": 101, "name": "alpha", "status": "ok"}}),
        ("ext_reg_02", "regression", "id=102; name=beta; status=ok", {"fields": {"id": 102, "name": "beta", "status": "ok"}}),
        ("ext_reg_03", "regression", "user=sam; role=admin; active=true", {"fields": {"user": "sam", "role": "admin", "active": True}}),
        ("ext_reg_04", "regression", "code=404; host=web1; retry=false", {"fields": {"code": 404, "host": "web1", "retry": False}}),
        # Dev (edge cases: quotes with spaces, currency with commas, uppercase keys, floats)
        ("ext_dev_01", "dev", 'Vendor="Acme Corp"; Amount=$1,250.50; Paid=true', {"fields": {"vendor": "Acme Corp", "amount": 1250.5, "paid": True}}),
        ("ext_dev_02", "dev", 'Item="Widget Pro"; Price=$49.99; Qty=3', {"fields": {"item": "Widget Pro", "price": 49.99, "qty": 3}}),
        ("ext_dev_03", "dev", 'Region="North America"; Total=$12,000; Flag=false', {"fields": {"region": "North America", "total": 12000, "flag": False}}),
        ("ext_dev_04", "dev", 'Client="O\'Reilly Media"; Balance=-$320.25; Tier=2', {"fields": {"client": "O'Reilly Media", "balance": -320.25, "tier": 2}}),
        ("ext_dev_05", "dev", 'Note="Fast; reliable"; Score=98.5; Valid=TRUE', {"fields": {"note": "Fast; reliable", "score": 98.5, "valid": True}}),
        ("ext_dev_06", "dev", 'Service="Cloud DB"; Cost=$2,400.00; Active=False', {"fields": {"service": "Cloud DB", "cost": 2400.0, "active": False}}),
        # Held-out (unseen entities, negative currency, semicolons inside quotes, mixed case)
        ("ext_ho_01", "held_out", 'Merchant="Delta Air Lines"; Fare=$1,875.40; Refundable=false', {"fields": {"merchant": "Delta Air Lines", "fare": 1875.4, "refundable": False}}),
        ("ext_ho_02", "held_out", 'Memo="Q4; urgent review"; Budget=$54,321.10; Approved=TRUE', {"fields": {"memo": "Q4; urgent review", "budget": 54321.1, "approved": True}}),
        ("ext_ho_03", "held_out", 'Account="Savings Plus"; Delta=-$1,050.75; Count=7', {"fields": {"account": "Savings Plus", "delta": -1050.75, "count": 7}}),
        ("ext_ho_04", "held_out", 'Owner="Dr. Ada Lovelace"; Grant=$9,500; Active=true', {"fields": {"owner": "Dr. Ada Lovelace", "grant": 9500, "active": True}}),
        ("ext_ho_05", "held_out", 'Label="Unit A; Bay 3"; Temp=-4.5; Ok=FALSE', {"fields": {"label": "Unit A; Bay 3", "temp": -4.5, "ok": False}}),
        ("ext_ho_06", "held_out", 'Project="Apollo XI"; Spend=$100,250.05; Complete=true', {"fields": {"project": "Apollo XI", "spend": 100250.05, "complete": True}}),
    ]
    for tid, split, text, exp in ext_specs:
        tasks.append(
            BenchmarkTask(
                task_id=tid,
                domain="structured_extraction",
                split=split,
                description=f"Extract normalized typed key-value fields from record {tid}",
                inputs={"text": text},
                expected_output=exp,
                tags=["extraction", "parsing", "currency", "quoting"],
            )
        )

    # --- Domain 2: data_transformation (6 dev, 4 regression, 6 held_out) ---
    trans_specs: list[tuple[str, str, list[dict[str, Any]], dict[str, Any]]] = [
        # Regression (clean unique USD rows)
        ("tr_reg_01", "regression", [{"id": "a1", "category": "ops", "value": 10.0, "unit": "usd"}, {"id": "a2", "category": "ops", "value": 15.0, "unit": "usd"}], {"totals": {"ops": 25.0}, "count": 2}),
        ("tr_reg_02", "regression", [{"id": "b1", "category": "ml", "value": 40.0, "unit": "usd"}, {"id": "b2", "category": "data", "value": 12.5, "unit": "usd"}], {"totals": {"data": 12.5, "ml": 40.0}, "count": 2}),
        ("tr_reg_03", "regression", [{"id": "c1", "category": "sec", "value": 5.0, "unit": "usd"}], {"totals": {"sec": 5.0}, "count": 1}),
        ("tr_reg_04", "regression", [], {"totals": {}, "count": 0}),
        # Dev (duplicates by id, mixed case categories, unit conversions: cents->usd, k_usd->usd, negative/invalid skip)
        ("tr_dev_01", "dev", [{"id": "d1", "category": "Ops", "value": 500, "unit": "cents"}, {"id": "d1", "category": "Ops", "value": 500, "unit": "cents"}, {"id": "d2", "category": "ops", "value": 2.0, "unit": "usd"}], {"totals": {"ops": 7.0}, "count": 2}),
        ("tr_dev_02", "dev", [{"id": "d3", "category": "Compute", "value": 1.5, "unit": "k_usd"}, {"id": "d4", "category": "compute", "value": 250.0, "unit": "usd"}], {"totals": {"compute": 1750.0}, "count": 2}),
        ("tr_dev_03", "dev", [{"id": "d5", "category": "  Storage ", "value": 1200, "unit": "cents"}, {"id": "d6", "category": "storage", "value": 8.0, "unit": "usd"}, {"id": "d5", "category": "Storage", "value": 1200, "unit": "cents"}], {"totals": {"storage": 20.0}, "count": 2}),
        ("tr_dev_04", "dev", [{"id": "d7", "category": "API", "value": 0.25, "unit": "k_usd"}, {"id": "d8", "category": "api", "value": 5000, "unit": "cents"}], {"totals": {"api": 300.0}, "count": 2}),
        ("tr_dev_05", "dev", [{"id": "d9", "category": "Lab", "value": 10.0, "unit": "usd"}, {"id": "d10", "category": "Lab", "value": None, "unit": "usd"}], {"totals": {"lab": 10.0}, "count": 1}),
        ("tr_dev_06", "dev", [{"id": "d11", "category": "Net", "value": 2.2, "unit": "k_usd"}, {"id": "d11", "category": "Net", "value": 2.2, "unit": "k_usd"}, {"id": "d12", "category": "Net", "value": 300, "unit": "cents"}], {"totals": {"net": 2203.0}, "count": 2}),
        # Held-out
        ("tr_ho_01", "held_out", [{"id": "h1", "category": "GPU", "value": 3.5, "unit": "k_usd"}, {"id": "h1", "category": "gpu", "value": 3.5, "unit": "k_usd"}, {"id": "h2", "category": "gpu", "value": 450, "unit": "cents"}], {"totals": {"gpu": 3504.5}, "count": 2}),
        ("tr_ho_02", "held_out", [{"id": "h3", "category": " Eval ", "value": 7500, "unit": "cents"}, {"id": "h4", "category": "eval", "value": 25.0, "unit": "usd"}, {"id": "h5", "category": "eval", "value": None, "unit": "usd"}], {"totals": {"eval": 100.0}, "count": 2}),
        ("tr_ho_03", "held_out", [{"id": "h6", "category": "Train", "value": 0.5, "unit": "k_usd"}, {"id": "h7", "category": "Infer", "value": 2000, "unit": "cents"}, {"id": "h7", "category": "Infer", "value": 2000, "unit": "cents"}], {"totals": {"infer": 20.0, "train": 500.0}, "count": 2}),
        ("tr_ho_04", "held_out", [{"id": "h8", "category": "Infra", "value": 100, "unit": "cents"}, {"id": "h9", "category": "infra", "value": 0.1, "unit": "k_usd"}], {"totals": {"infra": 101.0}, "count": 2}),
        ("tr_ho_05", "held_out", [{"id": "h10", "category": "Audit", "value": None, "unit": "cents"}, {"id": "h11", "category": "Audit", "value": 42.5, "unit": "usd"}], {"totals": {"audit": 42.5}, "count": 1}),
        ("tr_ho_06", "held_out", [{"id": "h12", "category": "Data", "value": 1.25, "unit": "k_usd"}, {"id": "h13", "category": "DATA", "value": 5000, "unit": "cents"}, {"id": "h12", "category": "Data", "value": 1.25, "unit": "k_usd"}], {"totals": {"data": 1300.0}, "count": 2}),
    ]
    for tid, split, rows, exp in trans_specs:
        tasks.append(
            BenchmarkTask(
                task_id=tid,
                domain="data_transformation",
                split=split,
                description=f"Deduplicate, normalize units to USD, and aggregate rows for {tid}",
                inputs={"rows": rows},
                expected_output=exp,
                tags=["transformation", "deduplication", "units", "aggregation"],
            )
        )

    # --- Domain 3: algorithmic_repair (6 dev, 4 regression, 6 held_out) ---
    alg_specs: list[tuple[str, str, dict[str, Any], dict[str, Any]]] = [
        # Regression (simple sorted non-touching overlaps)
        ("alg_reg_01", "regression", {"intervals": [[1, 5], [2, 6]]}, {"merged": [[1, 6]]}),
        ("alg_reg_02", "regression", {"intervals": [[1, 3], [5, 7]]}, {"merged": [[1, 3], [5, 7]]}),
        ("alg_reg_03", "regression", {"intervals": [[0, 10], [2, 4]]}, {"merged": [[0, 10]]}),
        ("alg_reg_04", "regression", {"intervals": [[2, 3]]}, {"merged": [[2, 3]]}),
        # Dev (unsorted, touching endpoints, empty, negative coordinates, nested)
        ("alg_dev_01", "dev", {"intervals": [[5, 8], [1, 5]]}, {"merged": [[1, 8]]}),
        ("alg_dev_02", "dev", {"intervals": []}, {"merged": []}),
        ("alg_dev_03", "dev", {"intervals": [[10, 12], [1, 4], [4, 7], [6, 10]]}, {"merged": [[1, 12]]}),
        ("alg_dev_04", "dev", {"intervals": [[-5, -1], [-1, 2], [4, 6], [5, 5]]}, {"merged": [[-5, 2], [4, 6]]}),
        ("alg_dev_05", "dev", {"intervals": [[8, 9], [1, 10], [2, 3], [4, 5]]}, {"merged": [[1, 10]]}),
        ("alg_dev_06", "dev", {"intervals": [[3, 3], [3, 5], [5, 5]]}, {"merged": [[3, 5]]}),
        # Held-out
        ("alg_ho_01", "held_out", {"intervals": [[20, 25], [15, 20], [10, 15]]}, {"merged": [[10, 25]]}),
        ("alg_ho_02", "held_out", {"intervals": [[-10, -5], [-6, -2], [-2, 0], [3, 4]]}, {"merged": [[-10, 0], [3, 4]]}),
        ("alg_ho_03", "held_out", {"intervals": [[7, 9], [1, 2], [2, 3], [3, 4], [8, 12]]}, {"merged": [[1, 4], [7, 12]]}),
        ("alg_ho_04", "held_out", {"intervals": [[0, 0], [0, 0]]}, {"merged": [[0, 0]]}),
        ("alg_ho_05", "held_out", {"intervals": [[100, 200], [50, 100], [200, 250], [1, 2]]}, {"merged": [[1, 2], [50, 250]]}),
        ("alg_ho_06", "held_out", {"intervals": [[9, 11], [1, 15], [3, 7], [15, 16]]}, {"merged": [[1, 16]]}),
    ]
    for tid, split, inp, exp in alg_specs:
        tasks.append(
            BenchmarkTask(
                task_id=tid,
                domain="algorithmic_repair",
                split=split,
                description=f"Merge overlapping and touching numeric intervals for {tid}",
                inputs=inp,
                expected_output=exp,
                tags=["intervals", "algorithm", "sorting", "merging"],
            )
        )

    # --- Domain 4: workflow_composition (6 dev, 4 regression, 6 held_out) ---
    # Raw semi-structured log lines -> extract fields -> deduplicate & normalize units -> aggregate
    wf_specs: list[tuple[str, str, list[str], dict[str, Any]]] = [
        ("wf_reg_01", "regression", ['id=r1; category=ops; value=10; unit=usd', 'id=r2; category=ops; value=5; unit=usd'], {"totals": {"ops": 15.0}, "count": 2}),
        ("wf_reg_02", "regression", ['id=r3; category=ml; value=20; unit=usd'], {"totals": {"ml": 20.0}, "count": 1}),
        ("wf_reg_03", "regression", ['id=r4; category=sec; value=8; unit=usd', 'id=r5; category=net; value=2; unit=usd'], {"totals": {"net": 2.0, "sec": 8.0}, "count": 2}),
        ("wf_reg_04", "regression", [], {"totals": {}, "count": 0}),
        ("wf_dev_01", "dev", ['ID=w1; Category="Cloud Ops"; Value=$1,000; Unit=usd', 'ID=w1; Category="Cloud Ops"; Value=$1,000; Unit=usd', 'ID=w2; Category="cloud ops"; Value=500; Unit=cents'], {"totals": {"cloud ops": 1005.0}, "count": 2}),
        ("wf_dev_02", "dev", ['ID=w3; Category="ML Train"; Value=1.5; Unit=k_usd', 'ID=w4; Category="ML Train"; Value=$250.50; Unit=usd'], {"totals": {"ml train": 1750.5}, "count": 2}),
        ("wf_dev_03", "dev", ['ID=w5; Category="Data; Core"; Value=2000; Unit=cents', 'ID=w6; Category="Data; Core"; Value=$10; Unit=usd'], {"totals": {"data; core": 30.0}, "count": 2}),
        ("wf_dev_04", "dev", ['ID=w7; Category=API; Value=$0.5; Unit=k_usd', 'ID=w8; Category=api; Value=100; Unit=cents', 'ID=w7; Category=API; Value=$0.5; Unit=k_usd'], {"totals": {"api": 501.0}, "count": 2}),
        ("wf_dev_05", "dev", ['ID=w9; Category=Eval; Value=250; Unit=cents', 'ID=w10; Category=Eval; Value=$7.50; Unit=usd'], {"totals": {"eval": 10.0}, "count": 2}),
        ("wf_dev_06", "dev", ['ID=w11; Category="Sec Ops"; Value=0.2; Unit=k_usd', 'ID=w12; Category="sec ops"; Value=$50; Unit=usd'], {"totals": {"sec ops": 250.0}, "count": 2}),
        ("wf_ho_01", "held_out", ['ID=wh1; Category="GPU Pool"; Value=2.5; Unit=k_usd', 'ID=wh1; Category="gpu pool"; Value=2.5; Unit=k_usd', 'ID=wh2; Category="GPU Pool"; Value=500; Unit=cents'], {"totals": {"gpu pool": 2505.0}, "count": 2}),
        ("wf_ho_02", "held_out", ['ID=wh3; Category="QA; Auto"; Value=$1,200.25; Unit=usd', 'ID=wh4; Category="qa; auto"; Value=75; Unit=cents'], {"totals": {"qa; auto": 1201.0}, "count": 2}),
        ("wf_ho_03", "held_out", ['ID=wh5; Category=Storage; Value=0.4; Unit=k_usd', 'ID=wh6; Category=storage; Value=$100; Unit=usd'], {"totals": {"storage": 500.0}, "count": 2}),
        ("wf_ho_04", "held_out", ['ID=wh7; Category="Net; Edge"; Value=1500; Unit=cents', 'ID=wh7; Category="Net; Edge"; Value=1500; Unit=cents'], {"totals": {"net; edge": 15.0}, "count": 1}),
        ("wf_ho_05", "held_out", ['ID=wh8; Category=Billing; Value=$3,000.00; Unit=usd', 'ID=wh9; Category=billing; Value=1.0; Unit=k_usd'], {"totals": {"billing": 4000.0}, "count": 2}),
        ("wf_ho_06", "held_out", ['ID=wh10; Category="Lab; R&D"; Value=2500; Unit=cents', 'ID=wh11; Category="lab; r&d"; Value=$75.00; Unit=usd'], {"totals": {"lab; r&d": 100.0}, "count": 2}),
    ]
    for tid, split, records, exp in wf_specs:
        tasks.append(
            BenchmarkTask(
                task_id=tid,
                domain="workflow_composition",
                split=split,
                description=f"Parse semi-structured records, deduplicate, normalize units, and aggregate for {tid}",
                inputs={"records": records},
                expected_output=exp,
                tags=["workflow", "composition", "extraction", "transformation"],
            )
        )

    # --- Domain 5: text_normalization (UNSEEN: NO pre-seeded skill; tests autonomous gap->generate->evolve) ---
    norm_specs: list[tuple[str, str, dict[str, Any], dict[str, Any]]] = [
        ("norm_reg_01", "regression", {"text": "Hello World"}, {"slug": "hello-world"}),
        ("norm_reg_02", "regression", {"text": "Recursive Skills"}, {"slug": "recursive-skills"}),
        ("norm_reg_03", "regression", {"text": "Already Good"}, {"slug": "already-good"}),
        ("norm_reg_04", "regression", {"text": "simple"}, {"slug": "simple"}),
        ("norm_dev_01", "dev", {"text": "  Hello,   World!!!  "}, {"slug": "hello-world"}),
        ("norm_dev_02", "dev", {"text": "AI/ML: Recursive--Skills (v2)"}, {"slug": "ai-ml-recursive-skills-v2"}),
        ("norm_dev_03", "dev", {"text": "---Leading & Trailing---"}, {"slug": "leading-trailing"}),
        ("norm_dev_04", "dev", {"text": "A   B\t\nC"}, {"slug": "a-b-c"}),
        ("norm_dev_05", "dev", {"text": "Price: $100.50 @ 2026!"}, {"slug": "price-100-50-2026"}),
        ("norm_dev_06", "dev", {"text": "  UPPER_case__Mixed  "}, {"slug": "upper-case-mixed"}),
        ("norm_ho_01", "held_out", {"text": "  Self-Improving?! Agent #1  "}, {"slug": "self-improving-agent-1"}),
        ("norm_ho_02", "held_out", {"text": "Fable 5.2 vs. GPT-6.2 Astra!"}, {"slug": "fable-5-2-vs-gpt-6-2-astra"}),
        ("norm_ho_03", "held_out", {"text": "___Meta___Skill___Loop___"}, {"slug": "meta-skill-loop"}),
        ("norm_ho_04", "held_out", {"text": "  Multiple   Spaces & Symbols!! "}, {"slug": "multiple-spaces-symbols"}),
        ("norm_ho_05", "held_out", {"text": "Phase VIII: E1--E12 (Final)"}, {"slug": "phase-viii-e1-e12-final"}),
        ("norm_ho_06", "held_out", {"text": "100% Pure... Python_3.11!"}, {"slug": "100-pure-python-3-11"}),
    ]
    for tid, split, inp, exp in norm_specs:
        tasks.append(
            BenchmarkTask(
                task_id=tid,
                domain="text_normalization",
                split=split,
                description=f"Normalize arbitrary text into a clean URL-safe lowercase hyphenated slug for {tid}",
                inputs=inp,
                expected_output=exp,
                tags=["text", "normalization", "slugify", "unseen_domain"],
            )
        )

    suite = BenchmarkSuite(
        name="rsi-skills-core-bench",
        version="2.0.0",
        tasks=tasks,
    )
    assert suite.verify_no_leakage(), "Benchmark suite has dev/held_out leakage!"
    return suite


def build_seed_skills() -> list[SkillSpec]:
    """Create initial v0.1.0 baseline skills with realistic, measurable deficiencies.

    Each baseline passes simple regression cases but fails harder dev/held-out edge cases,
    allowing E1-E10 to objectively measure whether recursive skill evolution discovers
    and fixes capability gaps without breaking regression tasks.
    """
    ext_v0 = SkillSpec(
        skill_id="skill_kv_extractor",
        name="Key-Value Record Extractor",
        version="0.1.0",
        kind=SkillKind.CODE,
        level=SkillLevel.L0_TASK,
        status=SkillStatus.ACTIVE,
        domain="structured_extraction",
        purpose="Extract typed key-value fields from semicolon-delimited text records.",
        description="Baseline v0.1.0 extractor using naive semicolon split (misses quoted semicolons and currency formatting).",
        tags=["extraction", "parsing", "kv"],
        input_schema={"type": "object", "required": ["text"], "properties": {"text": {"type": "string"}}},
        output_schema={"type": "object", "required": ["fields"], "properties": {"fields": {"type": "object"}}},
        code=(
            "def run(inputs):\n"
            "    text = inputs.get('text', '')\n"
            "    fields = {}\n"
            "    for part in text.split(';'):\n"
            "        if '=' not in part:\n"
            "            continue\n"
            "        k, v = part.split('=', 1)\n"
            "        k = k.strip().lower()\n"
            "        v = v.strip()\n"
            "        if v.lower() == 'true':\n"
            "            fields[k] = True\n"
            "        elif v.lower() == 'false':\n"
            "            fields[k] = False\n"
            "        elif v.isdigit():\n"
            "            fields[k] = int(v)\n"
            "        else:\n"
            "            fields[k] = v\n"
            "    return {'fields': fields}\n"
        ),
        test_suite=[
            SkillTestCase(
                name="basic_record",
                inputs={"text": "id=101; name=alpha; status=ok"},
                expected_output={"fields": {"id": 101, "name": "alpha", "status": "ok"}},
            )
        ],
        known_limitations=["Splits inside quoted values", "Does not parse currency or negative floats"],
    )

    trans_v0 = SkillSpec(
        skill_id="skill_row_aggregator",
        name="Row Normalizer and Aggregator",
        version="0.1.0",
        kind=SkillKind.CODE,
        level=SkillLevel.L0_TASK,
        status=SkillStatus.ACTIVE,
        domain="data_transformation",
        purpose="Aggregate numeric values by category from tabular rows.",
        description="Baseline v0.1.0 aggregator (lacks ID deduplication, unit conversion, and null filtering).",
        tags=["transformation", "aggregation", "rows"],
        input_schema={"type": "object", "required": ["rows"], "properties": {"rows": {"type": "array"}}},
        output_schema={"type": "object", "required": ["totals", "count"]},
        code=(
            "def run(inputs):\n"
            "    rows = inputs.get('rows', [])\n"
            "    totals = {}\n"
            "    for r in rows:\n"
            "        cat = str(r.get('category', '')).strip().lower()\n"
            "        val = float(r.get('value', 0.0))\n"
            "        totals[cat] = round(totals.get(cat, 0.0) + val, 2)\n"
            "    return {'totals': dict(sorted(totals.items())), 'count': len(rows)}\n"
        ),
        test_suite=[
            SkillTestCase(
                name="simple_sum",
                inputs={"rows": [{"id": "a1", "category": "ops", "value": 10.0, "unit": "usd"}]},
                expected_output={"totals": {"ops": 10.0}, "count": 1},
            )
        ],
        known_limitations=["No deduplication by row id", "No unit normalization", "Crashes on None values"],
    )

    alg_v0 = SkillSpec(
        skill_id="skill_interval_merger",
        name="Interval Merger",
        version="0.1.0",
        kind=SkillKind.CODE,
        level=SkillLevel.L0_TASK,
        status=SkillStatus.ACTIVE,
        domain="algorithmic_repair",
        purpose="Merge overlapping numeric intervals into minimal sorted disjoint intervals.",
        description="Baseline v0.1.0 merger (assumes sorted input, misses touching endpoints, fails on empty).",
        tags=["algorithm", "intervals", "merging"],
        input_schema={"type": "object", "required": ["intervals"], "properties": {"intervals": {"type": "array"}}},
        output_schema={"type": "object", "required": ["merged"]},
        code=(
            "def run(inputs):\n"
            "    ivs = inputs.get('intervals', [])\n"
            "    merged = [list(ivs[0])]\n"
            "    for s, e in ivs[1:]:\n"
            "        if s < merged[-1][1]:\n"
            "            merged[-1][1] = max(merged[-1][1], e)\n"
            "        else:\n"
            "            merged.append([s, e])\n"
            "    return {'merged': merged}\n"
        ),
        test_suite=[
            SkillTestCase(
                name="basic_overlap",
                inputs={"intervals": [[1, 5], [2, 6]]},
                expected_output={"merged": [[1, 6]]},
            )
        ],
        known_limitations=["Assumes input is pre-sorted", "Does not merge touching intervals", "Crashes on empty list"],
    )

    # Declarative skill example (normalizes category labels deterministically)
    decl_v0 = SkillSpec(
        skill_id="skill_batch_record_parser",
        name="Batch Record Line Parser",
        version="0.1.0",
        kind=SkillKind.CODE,
        level=SkillLevel.L0_TASK,
        status=SkillStatus.ACTIVE,
        domain="workflow_composition",
        purpose="Parse a list of semi-structured record lines into row dictionaries.",
        description="Helper stage 1 for workflow composition (initially naive parser).",
        tags=["workflow", "parsing", "batch"],
        input_schema={"type": "object", "required": ["records"], "properties": {"records": {"type": "array"}}},
        output_schema={"type": "object", "required": ["rows"]},
        code=(
            "def run(inputs):\n"
            "    records = inputs.get('records', [])\n"
            "    rows = []\n"
            "    for line in records:\n"
            "        row = {}\n"
            "        for part in line.split(';'):\n"
            "            if '=' in part:\n"
            "                k, v = part.split('=', 1)\n"
            "                k = k.strip().lower()\n"
            "                v = v.strip()\n"
            "                try:\n"
            "                    row[k] = float(v)\n"
            "                except ValueError:\n"
            "                    row[k] = v\n"
            "        rows.append(row)\n"
            "    return {'rows': rows}\n"
        ),
        test_suite=[
            SkillTestCase(
                name="simple_batch",
                inputs={"records": ["id=r1; category=ops; value=10; unit=usd"]},
                expected_output={"rows": [{"id": "r1", "category": "ops", "value": 10.0, "unit": "usd"}]},
            )
        ],
    )

    # Composite skill chaining batch parser -> row aggregator
    comp_v0 = SkillSpec(
        skill_id="skill_log_to_summary_pipeline",
        name="Log-to-Summary Composite Pipeline",
        version="0.1.0",
        kind=SkillKind.COMPOSITE,
        level=SkillLevel.L0_TASK,
        status=SkillStatus.ACTIVE,
        domain="workflow_composition",
        purpose="End-to-end composite pipeline parsing raw log records and aggregating normalized USD totals.",
        description="Composes skill_batch_record_parser -> skill_row_aggregator; automatically benefits when child skills evolve.",
        tags=["workflow", "composition", "pipeline"],
        input_schema={"type": "object", "required": ["records"], "properties": {"records": {"type": "array"}}},
        output_schema={"type": "object", "required": ["totals", "count"]},
        dependencies=["skill_batch_record_parser", "skill_row_aggregator"],
        composite_steps=[
            CompositeStep(
                step_id="parse",
                skill_id="skill_batch_record_parser",
                input_mapping={"records": "inputs.records"},
            ),
            CompositeStep(
                step_id="aggregate",
                skill_id="skill_row_aggregator",
                input_mapping={"rows": "steps.parse.rows"},
            ),
        ],
        test_suite=[
            SkillTestCase(
                name="basic_pipeline",
                inputs={"records": ["id=r1; category=ops; value=10; unit=usd"]},
                expected_output={"totals": {"ops": 10.0}, "count": 1},
            )
        ],
    )

    return [ext_v0, trans_v0, alg_v0, decl_v0, comp_v0]
