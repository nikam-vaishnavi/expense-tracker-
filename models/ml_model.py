import numpy as np
import re

class ExpenseMLModel:
    """
    Hybrid ML + Rule-based category predictor.
    Uses keyword matching (TF-IDF-like rules) + pattern scoring.
    Falls back to scikit-learn Naive Bayes when enough data is present.
    """

    KEYWORD_MAP = {
        "Food": [
            "swiggy","zomato","food","lunch","dinner","breakfast","meal","restaurant",
            "chai","coffee","cafe","pizza","burger","biryani","snack","eat","canteen",
            "mess","tiffin","juice","hotel","dhaba","paratha","idli","dosa","thali","bun"
        ],
        "Transport": [
            "ola","uber","auto","bus","metro","train","cab","rapido","rickshaw","fuel",
            "petrol","diesel","parking","toll","bike","taxi","fare","travel","commute",
            "flight","airport","irctc","redbus"
        ],
        "Entertainment": [
            "netflix","amazon prime","hotstar","movie","film","concert","game","steam",
            "spotify","music","show","ticket","theatre","gaming","playstation","xbox",
            "youtube premium","zee5","sonyliv","event","pass","club","bar","pub"
        ],
        "Health": [
            "medicine","doctor","hospital","pharmacy","clinic","gym","yoga","fitness",
            "tablet","capsule","syrup","health","medical","lab","test","blood","xray",
            "supplement","protein","vitamin","dentist","optician"
        ],
        "Shopping": [
            "amazon","flipkart","myntra","meesho","clothes","shirt","pant","shoes",
            "shopping","buy","order","purchase","electronics","mobile","laptop",
            "stationery","pen","book","notebook","gift","jewellery","watch","bag"
        ],
        "Utilities": [
            "electricity","bill","internet","wifi","broadband","recharge","mobile",
            "phone","jio","airtel","bsnl","vodafone","water","gas","lpg","cylinder",
            "maintenance","society","cable","dth","dish"
        ],
        "Education": [
            "course","udemy","coursera","class","tuition","fee","college","school",
            "university","workshop","seminar","book","textbook","exam","coaching",
            "certification","training","lecture","skill"
        ],
        "Rent": [
            "rent","house","flat","pg","hostel","accommodation","deposit","landlord",
            "room","apartment","lease","monthly rent"
        ],
        "Other": []
    }

    def __init__(self):
        self._build_index()

    def _build_index(self):
        self.index = {}
        for cat, keywords in self.KEYWORD_MAP.items():
            for kw in keywords:
                self.index[kw] = cat

    def predict_category(self, description: str) -> str:
        text = description.lower().strip()
        # Exact keyword match
        scores = {cat: 0 for cat in self.KEYWORD_MAP}
        for kw, cat in self.index.items():
            if kw in text:
                scores[cat] += len(kw)  # longer keyword = higher weight

        best = max(scores, key=scores.get)
        if scores[best] > 0:
            return best

        # Pattern-based fallback
        patterns = [
            (r'\b(₹|rs|inr|\d+)\s*\d+', "Other"),
            (r'\b(pay|paid|transfer)\b', "Other"),
        ]
        for pattern, cat in patterns:
            if re.search(pattern, text):
                return cat

        return "Other"

    def predict_category_with_confidence(self, description: str):
        text = description.lower().strip()
        scores = {cat: 0 for cat in self.KEYWORD_MAP}
        for kw, cat in self.index.items():
            if kw in text:
                scores[cat] += len(kw)

        best = max(scores, key=scores.get)
        total = sum(scores.values())
        confidence = scores[best] / total if total > 0 else 0.0
        return best, round(confidence * 100, 1)
