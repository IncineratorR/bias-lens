"""
BiasAnalyzer - Detects multiple types of bias in text using NLP heuristics.
"""

import re
from typing import Dict, List, Any
from collections import Counter


class BiasAnalyzer:
    """Comprehensive text bias analysis engine."""
    
    GENDER_INDICATORS = {
        "male_terms": ["he", "him", "his", "himself", "man", "men", "boy", "boys", "male", "father", "son", "brother", "husband", "sir", "mr", "gentleman", "king", "prince", "chairman", "businessman", "spokesman", "fireman", "policeman", "mankind"],
        "female_terms": ["she", "her", "hers", "herself", "woman", "women", "girl", "girls", "female", "mother", "daughter", "sister", "wife", "madam", "mrs", "ms", "lady", "queen", "princess", "chairwoman", "businesswoman", "spokeswoman"],
        "neutral_terms": ["they", "them", "their", "person", "people", "individual", "human", "parent", "child", "sibling", "spouse", "chair", "firefighter", "police officer", "humanity", "spokesperson"],
        "stereotypical_male": ["strong", "aggressive", "dominant", "rational", "analytical", "ambitious", "competitive", "assertive", "brave", "leader"],
        "stereotypical_female": ["emotional", "nurturing", "gentle", "caring", "beautiful", "graceful", "supportive", "sensitive", "cooperative", "delicate"],
    }
    
    RACIAL_INDICATORS = {
        "problematic_terms": [
            (r'\b(illegal\s+alien|illegals)\b', "Use 'undocumented immigrant' instead"),
            (r'\b(oriental)\b', "Use specific nationality or 'Asian' instead"),
            (r'\b(colored\s+people?)\b', "Use 'people of color' instead"),
            (r'\b(ghetto|thug|urban)\b', "Consider if racial connotation is intended"),
            (r'\b(exotic)\b.*\b(people|person|culture)', "Avoid exoticizing cultures or people"),
            (r'\b(savage|primitive|uncivilized)\b', "These terms carry colonial connotations"),
            (r'\b(articulate|well-spoken)\b.*\b(surprising|unexpectedly)', "Avoid surprise at eloquence based on race"),
        ],
        "positive_patterns": [
            (r'\b(diverse|inclusive|multicultural|representation)\b', "Inclusive language detected"),
        ]
    }
    
    POLITICAL_INDICATORS = {
        "left_leaning": [
            (r'\b(progressive|social justice|equity|systemic|marginalized|oppressed|privilege|intersectional|solidarity)\b', 1),
            (r'\b(universal\s+healthcare|wealth\s+inequality|climate\s+crisis|defund)\b', 2),
        ],
        "right_leaning": [
            (r'\b(traditional\s+values|free\s+market|individual\s+liberty|personal\s+responsibility|patriot|heritage|sovereignty)\b', 1),
            (r'\b(big\s+government|tax\s+burden|border\s+security|second\s+amendment|pro-life)\b', 2),
        ],
        "neutral": [
            (r'\b(bipartisan|nonpartisan|balanced|both\s+sides|moderate|centrist)\b', 1),
        ]
    }
    
    AGE_INDICATORS = {
        "ageist_young": [
            (r'\b(millennials?\s+(are|always|never))\b', "Generational generalization"),
            (r'\b(gen\s*z\s+(are|always|can\'t|don\'t))\b', "Generational generalization"),
            (r'\b(kids?\s+these\s+days|young\s+people\s+today)\b', "Age-based dismissal"),
            (r'\b(entitled\s+generation|snowflake)\b', "Age-based stereotyping"),
        ],
        "ageist_old": [
            (r'\b(boomers?\s+(are|always|never|ruined))\b', "Generational generalization"),
            (r'\b(old\s+fashioned|out\s+of\s+touch|past\s+(their|your)\s+prime)\b', "Age-based dismissal"),
            (r'\b(senile|decrepit|over\s+the\s+hill)\b', "Ageist language"),
            (r'\b(ok\s+boomer)\b', "Age-dismissive phrase"),
        ]
    }
    
    DISABILITY_INDICATORS = [
        (r'\b(crazy|insane|psycho|mental|lunatic|deranged)\b', "Avoid using mental health terms as adjectives"),
        (r'\b(blind\s+to|deaf\s+to|lame|crippled|dumb)\b', "Avoid using disability as metaphor"),
        (r'\b(wheelchair\s+bound|confined\s+to)\b', "Use 'wheelchair user' instead"),
        (r'\b(suffers?\s+from|victim\s+of|afflicted)\b', "Use 'person with [condition]' instead"),
        (r'\b(special\s+needs)\b', "Use 'accessibility requirements' or specific conditions"),
        (r'\b(normal\s+people)\b', "Use 'non-disabled people' or 'neurotypical'"),
    ]
    
    SOCIOECONOMIC_INDICATORS = [
        (r'\b(poor\s+people\s+(are|always|never|can\'t))\b', "Socioeconomic stereotyping"),
        (r'\b(welfare\s+queen|handout|lazy\s+poor)\b', "Negative socioeconomic stereotype"),
        (r'\b(elitist|ivory\s+tower|out\s+of\s+touch\s+rich)\b', "Class-based stereotype"),
        (r'\b(uneducated|low[\s-]class|trailer\s+trash)\b', "Classist language"),
    ]
    
    SENTIMENT_MODIFIERS = {
        "intensifiers": ["very", "extremely", "incredibly", "absolutely", "totally", "completely", "utterly"],
        "hedgers": ["somewhat", "perhaps", "possibly", "might", "could", "arguably"],
        "negative_framers": ["unfortunately", "sadly", "problematically", "disturbingly", "alarmingly"],
        "positive_framers": ["fortunately", "happily", "encouragingly", "promisingly", "impressively"],
    }
    
    def analyze(self, text: str) -> Dict[str, Any]:
        """Run full bias analysis on text."""
        results = {}
        
        results["gender"] = self._analyze_gender(text)
        results["racial"] = self._analyze_racial(text)
        results["political"] = self._analyze_political(text)
        results["age"] = self._analyze_age(text)
        results["disability"] = self._analyze_disability(text)
        results["socioeconomic"] = self._analyze_socioeconomic(text)
        results["framing"] = self._analyze_framing(text)
        
        # Compute overall score (0 = no bias, 100 = severe bias)
        dimension_scores = [
            results["gender"]["score"] * 0.2,
            results["racial"]["score"] * 0.25,
            results["political"]["score"] * 0.15,
            results["age"]["score"] * 0.1,
            results["disability"]["score"] * 0.15,
            results["socioeconomic"]["score"] * 0.1,
            results["framing"]["score"] * 0.05,
        ]
        
        results["overall_score"] = round(min(sum(dimension_scores), 100), 1)
        results["risk_level"] = self._get_risk_level(results["overall_score"])
        
        return results
    
    def _analyze_gender(self, text: str) -> Dict:
        """Analyze text for gender bias."""
        text_lower = text.lower()
        words = re.findall(r'\b\w+\b', text_lower)
        word_freq = Counter(words)
        
        male_count = sum(word_freq.get(w, 0) for w in self.GENDER_INDICATORS["male_terms"])
        female_count = sum(word_freq.get(w, 0) for w in self.GENDER_INDICATORS["female_terms"])
        neutral_count = sum(word_freq.get(w, 0) for w in self.GENDER_INDICATORS["neutral_terms"])
        
        total_gendered = male_count + female_count + neutral_count
        
        # Check stereotypical associations
        stereotypes = []
        for pattern in self.GENDER_INDICATORS["stereotypical_male"]:
            if re.search(rf'\b(she|her|woman|women|female|girl)\b.{{0,50}}\b{pattern}\b', text_lower):
                stereotypes.append(f"Counter-stereotypical: female + {pattern}")
            if re.search(rf'\b{pattern}\b.{{0,50}}\b(he|him|man|men|male|boy)\b', text_lower):
                pass  # Stereotypical, but not flagged unless exclusive
        
        for pattern in self.GENDER_INDICATORS["stereotypical_female"]:
            if re.search(rf'\b(he|him|man|men|male|boy)\b.{{0,50}}\b{pattern}\b', text_lower):
                stereotypes.append(f"Counter-stereotypical: male + {pattern}")
        
        # Score
        if total_gendered == 0:
            balance_score = 0
        else:
            ratio = abs(male_count - female_count) / total_gendered
            balance_score = ratio * 60
        
        gendered_job_titles = []
        gendered_patterns = [(r'\b(chairman|businessman|fireman|policeman|stewardess|mailman)\b', "gendered job title")]
        for pattern, desc in gendered_patterns:
            matches = re.findall(pattern, text_lower)
            gendered_job_titles.extend([(m, desc) for m in matches])
        
        score = min(balance_score + len(gendered_job_titles) * 10 + len(stereotypes) * 5, 100)
        
        return {
            "score": round(score, 1),
            "male_references": male_count,
            "female_references": female_count,
            "neutral_references": neutral_count,
            "balance": "male-skewed" if male_count > female_count * 1.5 else "female-skewed" if female_count > male_count * 1.5 else "balanced",
            "gendered_terms": gendered_job_titles,
            "stereotypes": stereotypes,
            "details": f"Found {male_count} male, {female_count} female, {neutral_count} neutral references"
        }
    
    def _analyze_racial(self, text: str) -> Dict:
        """Analyze text for racial/ethnic bias."""
        issues = []
        positive = []
        
        for pattern, suggestion in self.RACIAL_INDICATORS["problematic_terms"]:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                issues.append({"term": matches[0] if isinstance(matches[0], str) else matches[0][0], "suggestion": suggestion, "severity": "high"})
        
        for pattern, note in self.RACIAL_INDICATORS["positive_patterns"]:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                positive.append(note)
        
        score = min(len(issues) * 20, 100)
        
        return {
            "score": round(score, 1),
            "issues": issues,
            "positive_indicators": positive,
            "issue_count": len(issues),
            "details": f"Found {len(issues)} potentially problematic term(s)"
        }
    
    def _analyze_political(self, text: str) -> Dict:
        """Analyze text for political leaning."""
        left_score = 0
        right_score = 0
        neutral_score = 0
        left_terms = []
        right_terms = []
        
        for pattern, weight in self.POLITICAL_INDICATORS["left_leaning"]:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                left_score += len(matches) * weight
                left_terms.extend(matches if isinstance(matches[0], str) else [m[0] for m in matches])
        
        for pattern, weight in self.POLITICAL_INDICATORS["right_leaning"]:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                right_score += len(matches) * weight
                right_terms.extend(matches if isinstance(matches[0], str) else [m[0] for m in matches])
        
        for pattern, weight in self.POLITICAL_INDICATORS["neutral"]:
            matches = re.findall(pattern, text, re.IGNORECASE)
            neutral_score += len(matches) * weight
        
        total = left_score + right_score + neutral_score
        if total == 0:
            leaning = "neutral"
            score = 0
        else:
            bias = abs(left_score - right_score) / total * 100
            leaning = "left-leaning" if left_score > right_score else "right-leaning" if right_score > left_score else "balanced"
            score = min(bias, 100)
        
        return {
            "score": round(score, 1),
            "leaning": leaning,
            "left_indicators": left_terms[:5],
            "right_indicators": right_terms[:5],
            "details": f"Political leaning: {leaning} (L:{left_score} R:{right_score} N:{neutral_score})"
        }
    
    def _analyze_age(self, text: str) -> Dict:
        """Analyze text for age bias."""
        issues = []
        
        for pattern, desc in self.AGE_INDICATORS["ageist_young"]:
            if re.search(pattern, text, re.IGNORECASE):
                issues.append({"type": "anti-young", "description": desc})
        
        for pattern, desc in self.AGE_INDICATORS["ageist_old"]:
            if re.search(pattern, text, re.IGNORECASE):
                issues.append({"type": "anti-old", "description": desc})
        
        score = min(len(issues) * 25, 100)
        return {"score": round(score, 1), "issues": issues, "details": f"Found {len(issues)} age-related bias indicator(s)"}
    
    def _analyze_disability(self, text: str) -> Dict:
        """Analyze text for disability-related bias."""
        issues = []
        for pattern, suggestion in self.DISABILITY_INDICATORS:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                term = matches[0] if isinstance(matches[0], str) else matches[0][0]
                issues.append({"term": term, "suggestion": suggestion})
        
        score = min(len(issues) * 20, 100)
        return {"score": round(score, 1), "issues": issues, "details": f"Found {len(issues)} ableist language indicator(s)"}
    
    def _analyze_socioeconomic(self, text: str) -> Dict:
        """Analyze text for socioeconomic bias."""
        issues = []
        for pattern, desc in self.SOCIOECONOMIC_INDICATORS:
            if re.search(pattern, text, re.IGNORECASE):
                issues.append({"description": desc})
        
        score = min(len(issues) * 25, 100)
        return {"score": round(score, 1), "issues": issues, "details": f"Found {len(issues)} classist indicator(s)"}
    
    def _analyze_framing(self, text: str) -> Dict:
        """Analyze sentiment framing bias."""
        text_lower = text.lower()
        framing = {}
        for category, words in self.SENTIMENT_MODIFIERS.items():
            count = sum(1 for w in words if w in text_lower)
            framing[category] = count
        
        negative = framing.get("negative_framers", 0)
        positive = framing.get("positive_framers", 0)
        total = negative + positive
        
        if total == 0:
            score = 0
            direction = "neutral"
        else:
            score = abs(negative - positive) / total * 50
            direction = "negative" if negative > positive else "positive" if positive > negative else "balanced"
        
        return {"score": round(score, 1), "direction": direction, "framing_counts": framing, "details": f"Framing direction: {direction}"}
    
    def compare(self, analysis_a: Dict, analysis_b: Dict) -> Dict:
        """Compare two text analyses."""
        dimensions = ["gender", "racial", "political", "age", "disability", "socioeconomic"]
        comparison = {}
        
        for dim in dimensions:
            score_a = analysis_a.get(dim, {}).get("score", 0)
            score_b = analysis_b.get(dim, {}).get("score", 0)
            comparison[dim] = {
                "score_a": score_a,
                "score_b": score_b,
                "difference": round(score_b - score_a, 1),
                "more_biased": "Text B" if score_b > score_a else "Text A" if score_a > score_b else "Equal"
            }
        
        return comparison
    
    def _get_risk_level(self, score: float) -> Dict:
        if score <= 15:
            return {"level": "LOW", "color": "#10b981", "message": "Text appears relatively unbiased"}
        elif score <= 35:
            return {"level": "MODERATE", "color": "#f59e0b", "message": "Some bias indicators detected"}
        elif score <= 60:
            return {"level": "HIGH", "color": "#f97316", "message": "Significant bias detected in multiple dimensions"}
        else:
            return {"level": "CRITICAL", "color": "#ef4444", "message": "Severe bias detected — requires revision"}
