import os
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from datetime import datetime
from typing import Dict, List

# ==========================================================
# APP CONFIGURATION
# ==========================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.normpath(os.path.join(BASE_DIR, '..', 'frontend'))

app = Flask(
    __name__,
    static_folder=FRONTEND_DIR,
    static_url_path='',
    template_folder=FRONTEND_DIR
)

CORS(app)

# ==========================================================
# KNOWLEDGE BASE
# ==========================================================

HARVEST_CYCLES = {
    "matooke": {
        "planting": ["Mar", "Apr"],
        "harvest": ["Sept", "Oct"]
    },
    "maize": {
        "planting": ["Mar", "Apr", "Sept"],
        "harvest": ["Aug", "Sept", "Jan"]
    },
    "beans": {
        "planting": ["Mar", "Apr", "Aug"],
        "harvest": ["Jul", "Aug", "Nov"]
    },
    "coffee": {
        "planting": ["Apr", "May"],
        "harvest": ["Oct", "Nov", "Dec"]
    }
}

REGION_ADAPTATIONS = {
    "kakamega": {
        "language_primary": "Luhya",
        "language_secondary": "Swahili",
        "economic_activity": "maize_farming",
        "common_tech_challenges": [
            "network_coverage",
            "device_sharing"
        ]
    },
    "busia": {
        "language_primary": "Luhya",
        "language_secondary": "Swahili",
        "economic_activity": "fishing",
        "common_tech_challenges": [
            "electricity_access",
            "device_cost"
        ]
    },
    "kiambu": {
        "language_primary": "Kikuyu",
        "language_secondary": "Swahili",
        "economic_activity": "coffee_farming",
        "common_tech_challenges": [
            "digital_literacy",
            "language_barrier"
        ]
    }
}

# ==========================================================
# OCEAN VERIFIER
# ==========================================================

class OCEANVerifier:

    @staticmethod
    def verify_claim(claim: str) -> Dict:

        claim = claim.lower()

        verification = {
            "observable": False,
            "checkable": False,
            "evidence_based": False,
            "actionable": False,
            "neutral": True
        }

        finance_keywords = [
            "interest",
            "loan",
            "savings",
            "deposit",
            "withdrawal",
            "sacco"
        ]

        if any(word in claim for word in finance_keywords):
            verification["checkable"] = True
            verification["evidence_based"] = True

        local_keywords = [
            "maize",
            "matooke",
            "shamba",
            "market",
            "sacco",
            "chama"
        ]

        if any(word in claim for word in local_keywords):
            verification["observable"] = True

        if any(
            word in claim
            for word in [
                "save",
                "plan",
                "learn",
                "use",
                "consider"
            ]
        ):
            verification["actionable"] = True

        return verification

# ==========================================================
# ADAPTATION ENGINE
# ==========================================================

class LiteracyAdaptationEngine:

    def __init__(self):

        self.physical_analogies = {
            "digital_payment": {
                "farming":
                    "Like selling produce at the market and receiving payment directly on your phone",
                "fishing":
                    "Like a fish buyer collecting payments from many fishermen",
                "trading":
                    "Like recording transactions in a market ledger"
            },
            "mobile_banking": {
                "farming":
                    "Like a savings box that you can access anywhere",
                "fishing":
                    "Like a cooperative account available while on the lake",
                "trading":
                    "Like a chama account managed through your phone"
            }
        }

    def adapt_content(
        self,
        topic: str,
        region: str,
        activity_type: str = None
    ) -> str:

        region_data = REGION_ADAPTATIONS.get(
            region,
            REGION_ADAPTATIONS["kakamega"]
        )

        activity = activity_type

        if not activity:

            economic = region_data["economic_activity"]

            if "_" in economic:
                activity = economic.split("_")[0]
            else:
                activity = economic

        analogy = (
            self.physical_analogies
            .get(topic, {})
            .get(
                activity,
                f"Like daily work in your community"
            )
        )

        language_hint = (
            f"(Local language: "
            f"{region_data['language_primary']})"
        )

        return f"{analogy}. {language_hint}"


adaptation_engine = LiteracyAdaptationEngine()

# ==========================================================
# SCOUT AGENT
# ==========================================================

class ScoutAgent:

    def respond(
        self,
        query: str,
        region: str,
        context: Dict
    ) -> Dict:

        stress_signals = [
            "school fees",
            "medical bill",
            "harvest failed",
            "no money"
        ]

        is_stressed = any(
            signal in query.lower()
            for signal in stress_signals
        )

        adaptation = adaptation_engine.adapt_content(
            topic="digital_payment",
            region=region,
            activity_type=context.get(
                "economic_activity"
            )
        )

        if is_stressed:

            response = (
                f"I understand your concern. "
                f"{adaptation}. "
                f"{self.harvest_advice()}"
            )

        else:

            response = (
                f"{adaptation}. "
                f"Would you like to learn more "
                f"about digital financial tools?"
            )

        return {
            "response": response,
            "requires_escalation": is_stressed
        }

    def harvest_advice(self):

        current_month = datetime.now().strftime("%b")

        harvests = [
            crop
            for crop, cycle in HARVEST_CYCLES.items()
            if current_month in cycle["harvest"]
        ]

        if harvests:
            return (
                f"{harvests[0].title()} harvest season "
                f"is approaching. Consider planning savings."
            )

        return (
            "Try setting aside a small amount "
            "after every market day."
        )

# ==========================================================
# GUARDIAN AGENT
# ==========================================================

class GuardianAgent:

    def validate_content(
        self,
        content: str,
        region: str
    ) -> Dict:

        blocked_words = [
            "ignorant",
            "unreliable",
            "risky"
        ]

        for word in blocked_words:

            if word in content.lower():

                return {
                    "approved": False,
                    "reason": f"Blocked word: {word}"
                }

        verification = OCEANVerifier.verify_claim(content)

        score = sum(verification.values())

        approved = score >= 2

        return {
            "approved": approved,
            "verification": verification,
            "requires_human_review": not approved
        }

# ==========================================================
# HUNTER AGENT
# ==========================================================

class HunterAgent:

    def prepare_briefing(
        self,
        query: str,
        validation: Dict,
        context: Dict
    ) -> Dict:

        return {
            "query_summary": query[:200],
            "approved": validation["approved"],
            "context": context,
            "recommended_action":
                "Human review required"
        }

# ==========================================================
# ROUTES
# ==========================================================

@app.route("/")
def index():

    try:
        return render_template("index.html")

    except Exception:

        return jsonify({
            "status": "Backend running"
        })

@app.route("/api/learn", methods=["POST"])
def learn():

    try:

        data = request.get_json(
            silent=True
        ) or {}

        query = data.get("query", "")
        region = data.get(
            "region",
            "kakamega"
        )

        context = data.get(
            "context",
            {}
        )

        scout = ScoutAgent()
        scout_result = scout.respond(
            query,
            region,
            context
        )

        guardian = GuardianAgent()

        validation = guardian.validate_content(
            scout_result["response"],
            region
        )

        if (
            validation["requires_human_review"]
            or scout_result["requires_escalation"]
        ):

            hunter = HunterAgent()

            briefing = (
                hunter.prepare_briefing(
                    query,
                    validation,
                    context
                )
            )

            return jsonify({
                "requires_human": True,
                "briefing": briefing,
                "response":
                    "A human expert review is recommended."
            })

        return jsonify({
            "requires_human": False,
            "response":
                scout_result["response"],
            "validation":
                validation
        })

    except Exception as e:

        return jsonify({
            "error": str(e)
        }), 500

@app.route("/api/region-info")
def region_info():

    region = request.args.get(
        "region",
        "kakamega"
    )

    region_data = REGION_ADAPTATIONS.get(
        region,
        REGION_ADAPTATIONS["kakamega"]
    )

    current_month = datetime.now().strftime("%b")

    harvest_info = {
        crop: cycle
        for crop, cycle
        in HARVEST_CYCLES.items()
        if current_month in cycle["harvest"]
    }

    return jsonify({
        "region": region,
        "adaptations": region_data,
        "current_harvest": harvest_info
    })

@app.route("/api/track-audit")
def track_audit():

    return jsonify({
        "training_data": {
            "informal_traders": 32,
            "women": 45,
            "rural": 28
        },
        "recommendations": [
            "Increase rural representation",
            "Improve women vendor data",
            "Include seasonal workers"
        ]
    })

@app.route(
    "/api/ethos-check",
    methods=["POST"]
)
def ethos_check():

    data = request.get_json(
        silent=True
    ) or {}

    content = data.get(
        "content",
        ""
    )

    return jsonify({
        "content_length": len(content),
        "audit_trail_designed": True,
        "food_security_impact":
            "Considers agricultural cycles",
        "data_sovereignty":
            "Complies with local regulations"
    })

# ==========================================================
# MAIN
# ==========================================================

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )