# Statistical Model Explainer
> “A data scientist is not a button pusher.” - Prof. Luiz Paulo Fávero - USP

### Making GLM, Linear Models, and Multilevel Models easier to understand - without cutting corners


## Why this project exists

Statistical models are powerful.
But if you’ve ever stared at a regression table, a GLM summary, or a mixed-effects output, you already know the problem:

The math is right.
The software works.
But the **interpretation is not obvious**.

This project exists because *good models are often misunderstood*, miscommunicated, or oversimplified - especially once results leave the hands of the person who built them.

The goal here is straightforward:

> **Take real statistical model outputs and explain them clearly, correctly, and responsibly.**

No shortcuts.
No “AI magic”.
No replacing statistical thinking with buzzwords.

---

## What this project is (and what it is not)

### What it *is*

* A **statistical interpretation assistant**
* Focused on:

  * Linear Regression
  * Generalized Linear Models (GLM)
  * Multilevel / Mixed-Effects Models (HLM)
* Built around:

  * carefully written statistical knowledge
  * semantic retrieval (vector search)
* Designed to help with:

  * learning
  * teaching
  * communicating results to others

### What it *is not*

* Not an automatic modeling tool
* Not a black-box predictor
* Not a “just ask GPT” wrapper
* Not a replacement for statistical judgment

This system **supports interpretation** - it does not invent conclusions.

---

## The core idea

The project is built around a very deliberate separation of responsibilities:

1. **Statistical knowledge** lives in human-written documents
2. **Retrieval** finds relevant concepts based on what appears in the model output
3. (Later) **LLMs** may help turn technical explanations into readable text

At every step, **statistics comes first**.

---

## How it works (conceptually)

1. You provide the model output in the same format as the R summaries in `examples/`
2. The system identifies key elements such as:

   * coefficients
   * standard errors
   * p-values
   * AIC / BIC / logLik
   * fixed and random effects
   * variance components
3. A semantic search retrieves **relevant statistical explanations**
4. The report keeps the values from your model separate from the explanations and examples in the knowledge base.

The focus is always on **correct interpretation**, not storytelling.

---

## Knowledge base philosophy

The knowledge base is intentionally:

* small
* modular
* explicit
* written by humans

Each Markdown file focuses on a statistical topic.

* coefficients
* residuals
* multicollinearity
* AIC / BIC
* random effects
* and so on

This makes the system:

* easier to audit
* easier to extend
* safer to use

---

## A simple example

**Model output** (from [glm_output_R.txt](examples/glm_output_R.txt))

```text
         Estimate Std. Error t value Pr(>|t|)
PromoYes   1.7600     0.1184  14.868  < 2e-16
```

**Interpretation**

* Estimated mean sales are 1.76 units higher with a promotion than without one.
* This comparison holds store type and season constant.
* The low p-value suggests strong evidence against the null hypothesis that the coefficient is zero.

No exaggeration.
No causal claims.
Just correct statistical language.

---

## Current status

This repository is intentionally **minimal and focused**.

* No web interface (yet)
* No production deployment
* No unnecessary infrastructure

The priority right now is **clarity and correctness**, not scale.

---

## Project structure

Below is the directory structure, shown in list format to reflect the conceptual separation of the project:

```
statistical-model-explainer/

  retrieval/
     __init__.py
     build_index.py
     search.py
     logging_config.py

  kb/

   aic_bic.md
   coefficients_interpretation.md
   diagnostics.md
   glm_basics.md
   goodness_of_fit.md
   linear_regression.md
   loglikelihood.md
   mixed_effects_models.md
   model_selection.md
   multicollinearity.md
   multilevel_interpretation_advanced.md
   nlme_lme_specific.md
   p_values.md
   residuals.md
   standard_error.md


  examples/
     glm_output_R.txt
     hlm_output_multilevel_R.txt

  tests/
     test_pipeline_minimal.py

  interpret_example.py
  interpret_example_multilevel.py
  pyproject.toml
  README.md
  LICENSE
  requirements.txt
```

---

## Why this structure matters

Each directory has **one clear responsibility**:

* `kb/` : statistical knowledge (the core asset)
* `retrieval/` : semantic access to that knowledge
* `examples/` → sample model outputs from R
* `tests/` → basic checks for the retrieval pipeline

This keeps the project:

* easy to reason about
* easy to extend
* easy to explain to others

---

## Running the examples locally

This project is intentionally lightweight and can be run locally with a standard Python setup.

### Requirements

* Python 3.10+
* No GPU required

### Setup

Clone the repository and install the dependencies:

```bash
git clone https://github.com/celsomsilva/statistical-model-explainer.git
cd statistical-model-explainer
pip install -r requirements.txt
pip install -e .
```

### Running tests

```bash
python3 -m pytest -q
```


### Build the knowledge index

The semantic index is built from the human-written statistical knowledge base:

```bash
python3 -m retrieval.build_index
```

The first run downloads the embedding model and creates a local ChromaDB index in `index/`.
Run it again whenever you change the files in `kb/`.

### Run the interpretation examples

```bash
LOG_LEVEL=WARNING python3 interpret_example.py
LOG_LEVEL=WARNING python3 interpret_example_multilevel.py
```

The first script reads `glm_output_R.txt`. That’s the promotion example above, fitted in R using a Gaussian GLM with an identity link.

The second script reads [hlm_output_multilevel_R.txt](examples/hlm_output_multilevel_R.txt). Here, weeks are nested within departments, and departments within stores.
The report shows the fixed effects and calculates the variances by squaring the standard deviations reported by `nlme`.


---

## Future directions (intentionally postponed)

These are **possible next steps**, not current goals:

* Add an LLM layer for natural language generation
* Build a simple CLI or notebook interface
* Export interpretations to Markdown or PDF
* Publish the knowledge base as a standalone resource

None of these are required to validate the core idea.

---

## Final note

This project is based on a simple belief:

> **Good statistical explanations matter as much as good models.**

If you can’t explain your model clearly, you probably don’t understand it well enough.

This repository is an attempt to help close that gap.



---

## Author

This project was developed by an engineer and data scientist with a background in:

* Postgraduate degree in **Data Science and Analytics (USP)**
* Bachelor of **Science in Electrical and Computer Engineering (UERJ)**
* Special interest in statistical models, interpretability, and applied AI


---


## Contact  

- [LinkedIn](https://linkedin.com/in/celso-m-silva)  
- Or open an [issue](https://github.com/celsomsilva/statistical-model-explainer/issues)


