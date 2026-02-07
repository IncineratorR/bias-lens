"""
Debiaser - Provides actionable suggestions for reducing bias in text.
"""

from typing import Dict, List


class Debiaser:
    """Generates debiasing suggestions based on analysis results."""
    
    REPLACEMENTS = {
        "chairman": "chairperson",
        "businessman": "business professional",
        "businesswoman": "business professional",
        "fireman": "firefighter",
        "policeman": "police officer",
        "stewardess": "flight attendant",
        "mailman": "mail carrier",
        "mankind": "humankind",
        "manpower": "workforce",
        "man-made": "artificial / human-made",
        "master/slave": "primary/replica",
        "blacklist": "blocklist",
        "whitelist": "allowlist",
        "crazy": "unexpected / surprising",
        "insane": "remarkable / extreme",
        "lame": "inadequate / unconvincing",
        "blind spot": "oversight / gap",
        "deaf to": "unresponsive to",
        "crippled": "impaired / hindered",
        "illegal alien": "undocumented immigrant",
        "oriental": "Asian (or specific nationality)",
    }
    
    def suggest(self, text: str, analysis: Dict) -> List[Dict]:
        """Generate debiasing suggestions."""
        suggestions = []
        
        # Gender suggestions
        gender = analysis.get("gender", {})
        if gender.get("score", 0) > 20:
            if gender.get("balance") == "male-skewed":
                suggestions.append({
                    "category": "Gender Balance",
                    "severity": "medium",
                    "icon": "fa-venus-mars",
                    "suggestion": "Text is male-skewed. Consider including more female/non-binary perspectives or using gender-neutral language.",
                    "examples": ["Use 'they' instead of 'he' for generic references", "Include diverse gender representation in examples"]
                })
            elif gender.get("balance") == "female-skewed":
                suggestions.append({
                    "category": "Gender Balance",
                    "severity": "medium",
                    "icon": "fa-venus-mars",
                    "suggestion": "Text is female-skewed. Consider balancing gender representation.",
                    "examples": ["Include diverse gender representation in examples"]
                })
            
            for term_info in gender.get("gendered_terms", []):
                term = term_info[0] if isinstance(term_info, tuple) else term_info
                replacement = self.REPLACEMENTS.get(term.lower(), f"gender-neutral alternative for '{term}'")
                suggestions.append({
                    "category": "Gendered Language",
                    "severity": "low",
                    "icon": "fa-exchange-alt",
                    "suggestion": f"Replace '{term}' with '{replacement}'",
                    "examples": [f"'{term}' → '{replacement}'"]
                })
        
        # Racial suggestions
        racial = analysis.get("racial", {})
        for issue in racial.get("issues", []):
            suggestions.append({
                "category": "Racial/Ethnic Sensitivity",
                "severity": "high",
                "icon": "fa-globe",
                "suggestion": issue["suggestion"],
                "examples": [f"Reconsider use of '{issue['term']}'"]
            })
        
        # Political suggestions
        political = analysis.get("political", {})
        if political.get("score", 0) > 30:
            suggestions.append({
                "category": "Political Balance",
                "severity": "medium",
                "icon": "fa-balance-scale",
                "suggestion": f"Text appears {political['leaning']}. For balanced content, present multiple viewpoints.",
                "examples": ["Include counterarguments", "Use neutral framing", "Cite diverse sources"]
            })
        
        # Age suggestions
        for issue in analysis.get("age", {}).get("issues", []):
            suggestions.append({
                "category": "Age Bias",
                "severity": "medium",
                "icon": "fa-users",
                "suggestion": issue["description"],
                "examples": ["Avoid generational generalizations", "Focus on individual behaviors, not age groups"]
            })
        
        # Disability suggestions
        for issue in analysis.get("disability", {}).get("issues", []):
            suggestions.append({
                "category": "Ableist Language",
                "severity": "medium",
                "icon": "fa-universal-access",
                "suggestion": issue["suggestion"],
                "examples": [f"Reconsider use of '{issue['term']}'"]
            })
        
        # Socioeconomic suggestions
        for issue in analysis.get("socioeconomic", {}).get("issues", []):
            suggestions.append({
                "category": "Socioeconomic Bias",
                "severity": "medium",
                "icon": "fa-coins",
                "suggestion": issue["description"],
                "examples": ["Avoid class-based stereotypes", "Use person-first language"]
            })
        
        # Sort by severity
        severity_order = {"high": 0, "medium": 1, "low": 2}
        suggestions.sort(key=lambda s: severity_order.get(s["severity"], 3))
        
        return suggestions
