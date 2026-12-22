"""
Interpreter specialized for multilevel (mixed-effects) model outputs.

Multilevel models contain additional components such as random effects
and variance structures.

This module focuses on explaining those elements correctly.
"""


import re
from typing import Dict, List
from retrieval.search import semantic_search
from retrieval.logging_config import setup_logging
logger = setup_logging("interpret.linear")




# Same purpose as in linear interpreter.
# Kept separate for clarity and independence.

def clean_markdown(text: str) -> str:
    """
    Remove markdown artifacts and bullet symbols for clean reporting.
    """
    cleaned_lines = []

    for line in text.splitlines():

        stripped = line.strip()

        if not stripped:
            continue

        if stripped.startswith("#"):
            continue

        if stripped.startswith("##"):
            continue

        if stripped.startswith("###"):
            continue

        if stripped.startswith("---"):
            continue

        if stripped.startswith("- "):
            stripped = stripped[2:]

        cleaned_lines.append(stripped)

    return "\n".join(cleaned_lines)


# Removes duplicate KB hits.
# Multilevel queries often retrieve overlapping explanations.

def unique_and_trim(results: List[str]) -> List[str]:

    seen = set()
    unique = []

    for r in results:

        key = r[:120]

        if key not in seen:

            seen.add(key)
            unique.append(r)

    return unique



def extract_multilevel_signals(text: str) -> Dict[str, List[str]]:
    """
    Detect multilevel-specific statistical concepts in model output.
    This includes:
    - fixed effects
    - random effects
    - variance components
    - model selection metrics
    """

    signals = {}

    if "lme(" in text or "Random effects" in text:

        signals["model_type"] = [
            "interpretation of nlme lme model with nested random effects"
        ]

    if "Fixed effects" in text:

        signals["fixed"] = [
            "interpretation of fixed effects in multilevel model"
        ]

    if "Random effects" in text:

        signals["variance"] = [
            "interpretation of random effects variance components"
        ]

    # Detect AIC / BIC / logLik
    if "AIC" in text or "BIC" in text or "loglik" in text or "logLik" in text or "loglik" in text:

        signals["metrics"] = [
            "model selection criteria in multilevel models AIC BIC logLik REML ML"
        ]
        

    return signals




def interpret_multilevel_output(text: str):
    """
    Main interpretation pipeline for multilevel models.
    This works similarly to the linear interpreter but targets
    hierarchical model concepts.
    """

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Invalid model output")


    print("=== MULTILEVEL MODEL INTERPRETATION ===\n")
    
    logger.info("Interpreting model output (%d chars)", len(text))

    signals = extract_multilevel_signals(text)
    
    logger.info("Detected signals: %s", list(signals.keys()))

    if "model_type" in signals:

        print("## Model Type\n")

        for q in signals["model_type"]:
        
            logger.debug("Searching KB for signal: %s", q)
            try:
                results = semantic_search(q, k=3)
            except Exception as e:
                logger.error("Search failed for signal '%s': %s", q, e)
                continue

            results = unique_and_trim(results)

            results = results[:1]

            for r in results:

                formatted = clean_markdown(r)

                for p in formatted.split("\n"):

                    if p.strip():

                        print(" ", p)

                print()

    if "fixed" in signals:

        print("## Fixed Effects\n")
        fixed = text.partition("Fixed effects")[2]
        header = re.search(
            r"Value\s+Std\.Error\s+DF\s+t-value\s+p-value",
            fixed
        )

        if header:
            for line in fixed[header.end():].strip().splitlines():
                fields = line.split(maxsplit=5)

                if len(fields) != 6 or not fields[3].isdigit():
                    break

                term, beta, se, df, t, p = fields

                if p == "0.0000":
                    p = "< 0.0001"
                elif not p.startswith(("<", ">")):
                    p = f"= {p}"

                print(f"  {term}: β = {beta}, SE = {se}, df = {df}, t = {t}, p {p}")

        print("\n  General notes and examples from the knowledge base:\n")
        
        for q in signals["fixed"]:
        
            logger.debug("Searching KB for signal: %s", q)
            try:
                results = semantic_search(q, k=3)
            except Exception as e:
                logger.error("Search failed for signal '%s': %s", q, e)
                continue

            results = unique_and_trim(results)

            results = results[:1]

            for r in results:

                formatted = clean_markdown(r)

                for p in formatted.split("\n"):

                    if p.strip():

                        print(" ", p)

                print()

    if "variance" in signals:

        print("## Variance Components\n")
        
        random_block = text.partition("Random effects:")[2].partition("Fixed effects")[0]

        for block in random_block.split("Formula:")[1:]:
            group = block.partition("\n")[0].partition("|")[2].strip()
            rows = block.partition("StdDev")[2].splitlines()[1:]

            for row in rows:
                fields = row.split()

                if len(fields) < 2:
                    continue

                term, sd = fields[:2]

                try:
                    variance = float(sd) ** 2
                except ValueError:
                    continue

                label = term if term == "Residual" else f"{group} / {term}"
                print(f"  {label}: SD = {sd}, variance = {variance:.8f}")

        print("\n  General notes and examples from the knowledge base:\n")
        for q in signals["variance"]:
        
            logger.debug("Searching KB for signal: %s", q)
            try:	
                results = semantic_search(q, k=3)
            except Exception as e:
                logger.error("Search failed for signal '%s': %s", q, e)
                continue

            results = unique_and_trim(results)

            results = results[:1]

            for r in results:

                formatted = clean_markdown(r)

                for p in formatted.split("\n"):

                    if p.strip():

                        print(" ", p)

                print()

    if "metrics" in signals:

        print("## Model Metrics\n")


        number = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"

        for name, value in re.findall(
            rf"(?im)^[ \t]*(AIC|BIC|logLik)[ \t]*[:=][ \t]*({number})[ \t]*\r?$", text
        ):
            print(f"  {name} = {value}")

        print("\n  General notes and examples from the knowledge base:\n")
        for q in signals["metrics"]:

            logger.debug("Searching KB for signal: %s", q)
            try:
                results = semantic_search(q, k=3)
            except Exception as e:
                logger.error("Search failed for signal '%s': %s", q, e)
                continue


            results = unique_and_trim(results)

            results = results[:1]

            for r in results:

                formatted = clean_markdown(r)

                for p in formatted.split("\n"):

                    if p.strip():

                        print(" ", p)

                print()

    print("=== END OF REPORT ===")

# Entry point for manual testing with example multilevel output.
if __name__ == "__main__":

    with open("examples/hlm_output_multilevel_R.txt") as f:

        text = f.read()

    interpret_multilevel_output(text)
