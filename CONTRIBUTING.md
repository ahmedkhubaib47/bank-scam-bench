# Contributing

Contributions and corrections are welcome through GitHub issues and
pull requests.

- Keep public-data, synthetic, and model-based results clearly
  separated and labeled; never present synthetic or scenario output
  as an empirical finding.
- Cite the primary source (with URL and access date) for every
  external figure, and do not add confidential, proprietary, or
  personal data.
- Do not add real customer conversations, personal data, institution names, or usable fraud scripts; scenarios must stay stylized, customer-point-of-view, and clearly synthetic.
- Run the test suite before submitting:
  `python -m unittest discover -s tests -v`.
- Use American spelling and keep claims proportional to the evidence
  in `results/`.
