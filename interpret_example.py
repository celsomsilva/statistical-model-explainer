"""
Minimal interpreter for linear and GLM model outputs.
This script demonstrates the core idea of the project:
Take a model summary, detect key statistical elements,
and retrieve the relevant explanations from the knowledge base.
This version does not use LLMs.
Everything is grounded in explicit statistical knowledge.
"""


from pathlib import Path
import re
from typing import List, Dict
from retrieval.logging_config import setup_logging
logger = setup_logging("interpret.linear")


from retrieval.search import semantic_search


# =========================
# Paths
# =========================

PROJECT_ROOT = Path(__file__).resolve().parent
EXAMPLES_PATH = PROJECT_ROOT / "examples"




def clean_markdown(text):
    """
    Remove markdown formatting so explanations can be printed cleanly.
    This keeps output readable and avoids leaking formatting artifacts
    from the KB files.
    """

    cleaned_lines = []

    for line in text.splitlines():

        stripped = line.strip()

        # remove linhas vazias
        if not stripped:
            continue

        # remove títulos markdown mesmo com "-"
        if stripped.startswith("#"):
            continue

        if stripped.startswith("- #"):
            continue

        if stripped.startswith("##"):
            continue

        if stripped.startswith("###"):
            continue

        # remove "-" inicial mas mantém conteúdo
        if stripped.startswith("- "):
            stripped = stripped[2:]

        cleaned_lines.append(stripped)

    return "\n".join(cleaned_lines)




def extract_statistical_signals(text: str) -> Dict[str, List[str]]:
    """
    Inspect model output and detect statistical concepts present.
    This is a heuristic parser, not a full statistical parser.
    The goal is simply to identify which explanations should be retrieved.
    """
    
    #Extracts interpretable statistical signals from model output.    
    signals = {
        "coefficients": [],
        "model_metrics": [],
        "inference": []
    }

    # Detect coefficient table
    coef_pattern = re.compile(
        r"^\s*(?:Coefficients\b|Estimate\s+Std\.\s*Error\b)",
        re.IGNORECASE | re.MULTILINE
    )

    if coef_pattern.search(text):
        signals["coefficients"].append(
            "interpretation of coefficients in linear regression model"
    )   

    # Detect AIC / BIC
    if "AIC" in text:
        signals["model_metrics"].append("AIC interpretation in linear regression model")

    if "BIC" in text:
        signals["model_metrics"].append("BIC interpretation in linear regression model")
    
    # Detect p-values
    if "Pr(>|t|)" in text or "Pr(>|z|)" in text or "p-value" in text:
        signals["inference"].append(
        "interpretation of p-values in linear regression model"
    )

    # Detect standard errors
    if "Std. Error" in text or "Std Error" in text:
        signals["inference"].append(
        "interpretation of standard errors in regression"
    )
    
    # Detect log-lik
    if "log-lik" in text or "loglik)" in text or "logLik" in text:
        signals["model_metrics"].append(
        "interpretation of log likelihood in linear regression model"
    )

    return signals




def unique_and_trim(texts):
    """
    Remove duplicate retrieval results and limit their size.
    Retrieval systems sometimes return overlapping chunks.
    This keeps output concise.
    """
    seen = set()
    cleaned = []

    for t in texts:
        t = t.strip()
        if t and t not in seen:
            seen.add(t)
            cleaned.append(t)

    return cleaned




def interpret_model_output(text: str) -> None:
    """
    Main interpretation pipeline.
    This function:
    - detects statistical signals
    - retrieves relevant explanations
    - prints a structured report
    It does not modify the model output itself.
    It explains it.
    """

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Invalid model output")
        
    print("=== INTERPRETATION REPORT ===\n")

    logger.info("Interpreting model output (%d chars)", len(text))

    signals = extract_statistical_signals(text)
    
    displayed = set()

    logger.info("Detected signals: %s", [k for k, v in signals.items() if v])


    # --- Coefficients ---
    if signals["coefficients"]:
        print("## Coefficient Interpretation\n")
        number = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
        stat = None
        
        identity_model = re.search(
            r"\bglm\s*\(\s*(?:formula\s*=\s*)?([\w.]+)\s*~\s*"
            r"[\w.]+(?:\s*\+\s*[\w.]+)*\s*,\s*"
            r"""family\s*=\s*gaussian\s*\(\s*link\s*=\s*["']identity["']\s*\)""",
            text,
        )
        significant = []

        for line in text.splitlines():

            line = line.strip()

            if stat is None:

                header = re.match(
                    r"Estimate\s+Std\.\s*Error\s+([tz])\s+value\b",
                    line
                )

                if header:
                    stat = header.group(1)

                continue

            if not line or line.startswith("---"):
                break

            match = re.fullmatch(
                rf"(.+?)\s+({number})\s+({number})\s+({number})\s+"
                rf"([<>]?)\s*({number})\s*[.*]*", line
            )

            if match:

                term, beta, se, value, op, p = match.groups()

                print(
                    f"  {term}: β = {beta}, SE = {se}, "
                    f"{stat} = {value}, p {op or '='} {p}"
                )
                

                if (not op and float(p) < 0.05) or (op == "<" and float(p) <= 0.05):
                    significant.append(term)

                if identity_model:
                    y = identity_model.group(1)

                    if term in ("(Intercept)", "Intercept"):
                        print(f"    Estimated mean of {y} at baseline: {beta}.")

                    elif float(beta) == 0:
                        print("    No change at the displayed precision.")

                    else:
                        direction = "higher" if float(beta) > 0 else "lower"
                        print(
                            f"    For {term} = 1 vs 0, estimated mean {y} is "
                            f"{beta.lstrip('+-')} units {direction}, other predictors held fixed."
                        )

        if significant:
            print("\n  Terms with p < 0.05:", ", ".join(significant))

        print("\n  General notes and examples from the knowledge base:\n")
        
        
        for signal in signals["coefficients"]:
            logger.debug("Searching KB for signal: %s", signal)

            try:
                results = semantic_search(signal, k=2)
            except Exception as e:
                logger.error("Search failed for signal '%s': %s", signal, e)
                continue


            results = unique_and_trim(results)
            results = results[:1]

            for r in results:
                formatted = clean_markdown(r)
                if not formatted or formatted in displayed:
                    continue

                displayed.add(formatted)
                paragraphs = formatted.split("\n")

                for p in paragraphs:
                    if p.strip():
                        print(" ", p)

                print()

        print()
        
     
    if signals["inference"]:

        print("## Statistical Inference\n")

        for signal in signals["inference"]:
            logger.debug("Searching KB for signal: %s", signal)
            try:
                results = semantic_search(signal, k=2)
            except Exception as e:
                logger.error("Search failed for signal '%s': %s", signal, e)
                continue       
                
                
            results = unique_and_trim(results)
            results = results[:1]

            for r in results:
                formatted = clean_markdown(r)
                if not formatted or formatted in displayed:
                    continue

                displayed.add(formatted)               
                paragraphs = formatted.split("\n")

                for p in paragraphs:
                    if p.strip():
                        print(" ", p)

                print()

        print()

    # --- Model Metrics ---
    if signals["model_metrics"]:
        print("## Model Fit and Selection\n")
        
        
        for line in text.splitlines():

            match = re.fullmatch(
                r"(AIC|BIC|logLik)\s*:\s*([+-]?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)",
                line.strip()
            )

            if match:
                metric, value = match.groups()
                print(f"  {metric} = {value}")

        print()
     
        
        for signal in signals["model_metrics"]:
            logger.debug("Searching KB for signal: %s", signal)
            try:
                results = semantic_search(signal, k=3)
            except Exception as e:
                logger.error("Search failed for signal '%s': %s", signal, e)
                continue
            results = unique_and_trim(results)
            results = results[:1]
            
            for r in results:
                formatted = clean_markdown(r)
                if not formatted or formatted in displayed:
                    continue

                displayed.add(formatted)
                paragraphs = formatted.split("\n")

                for p in paragraphs:
                    if p.strip():
                        print(" ", p)

                print()

        print()        

    print("=== END OF REPORT ===")


# =========================
# CLI entry point
# Allows running the interpreter directly on example files.
# =========================

if __name__ == "__main__":
    example_file = EXAMPLES_PATH / "glm_output_R.txt"

    if not example_file.exists():
        raise FileNotFoundError(
            f"Example file not found: {example_file}"
        )

    model_output = example_file.read_text(encoding="utf-8")
    interpret_model_output(model_output)

