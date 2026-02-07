"""
BiasLens - Text & AI Bias Detection Suite
Analyzes text for gender, racial, political, age, and other biases.
Provides quantified scores and debiasing suggestions.
"""

from flask import Flask, render_template, request, jsonify
from utils.bias_analyzer import BiasAnalyzer
from utils.debiaser import Debiaser

app = Flask(__name__)
analyzer = BiasAnalyzer()
debiaser = Debiaser()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/analyze", methods=["POST"])
def analyze_bias():
    data = request.get_json()
    text = data.get("text", "")
    if not text.strip():
        return jsonify({"error": "No text provided"}), 400
    
    analysis = analyzer.analyze(text)
    suggestions = debiaser.suggest(text, analysis)
    
    return jsonify({
        "analysis": analysis,
        "suggestions": suggestions,
        "overall_bias_score": analysis["overall_score"],
        "text_length": len(text),
        "word_count": len(text.split())
    })


@app.route("/api/compare", methods=["POST"])
def compare_texts():
    data = request.get_json()
    text_a = data.get("text_a", "")
    text_b = data.get("text_b", "")
    
    analysis_a = analyzer.analyze(text_a)
    analysis_b = analyzer.analyze(text_b)
    
    return jsonify({
        "text_a": {"analysis": analysis_a, "overall": analysis_a["overall_score"]},
        "text_b": {"analysis": analysis_b, "overall": analysis_b["overall_score"]},
        "comparison": analyzer.compare(analysis_a, analysis_b)
    })


if __name__ == "__main__":
    app.run(debug=True, port=5003)
