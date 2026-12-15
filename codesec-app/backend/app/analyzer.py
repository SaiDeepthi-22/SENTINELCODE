from sqlalchemy.orm import Session

from . import security_rules as sr
from . import ai_provider


def run_analysis(db: Session, filename: str, code: str, language: str = None, use_ai: bool = True):
    lang = language or sr.guess_language(filename, code)
    findings = sr.detect_rule_based_vulnerabilities(code, filename)

    ai_enriched = False
    if use_ai and findings:
        cfg = ai_provider.get_active_config(db)
        if cfg:
            # Enrich only the highest-risk findings to limit external calls
            findings_sorted = sorted(findings, key=lambda f: f["risk_score"], reverse=True)
            top = findings_sorted[:5]
            for f in top:
                context = sr.get_context(code, f["line_number"], window=5)
                result = ai_provider.enrich_finding_with_ai(db, f, context)
                if result:
                    f["ai_explanation"] = result.get("explanation")
                    f["ai_attack_scenario"] = result.get("attack_scenario")
                    if result.get("secure_code"):
                        f["secure_example"] = result.get("secure_code")
                    ai_enriched = True

    summary = sr.summarize_findings(findings)
    return {
        "filename": filename,
        "language": lang,
        "lines_of_code": len(code.splitlines()),
        "total_findings": len(findings),
        "overall_risk_score": summary["overall_risk_score"],
        "overall_risk_level": summary["overall_risk_level"],
        "severity_breakdown": summary["severity_breakdown"],
        "cwe_breakdown": summary["cwe_breakdown"],
        "findings": findings,
        "ai_enriched": ai_enriched,
    }
