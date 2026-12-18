# autograder_gen

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

`autograder_gen` helps lecturers across STEM set up automated marking for coding assignments on [Gradescope Autograder](https://guides.gradescope.com/hc/en-us/articles/22066635961357-Grading-a-Programming-Assignment) in minutes, without writing grading scripts from scratch, delivering timely and consistent feedback across large cohorts (200+ students). Try the live web interface at https://autograder-gen.vercel.app/.

As shown below, lecturers configure assessment tests via the web form or `config.yaml`, generate `autograder.zip` alongside sample test stubs, verify marking in Gradescope's sandbox (or locally with `autograder-run`), and publish for automatic student marking and instant feedback.

![](autograder_gen/web/static/img/workflow.svg)

## Key Features

- **Form and YAML Editing:** Edit assessments visually or in YAML, load built-in examples, or upload `config.yaml`.
- **Multi-Language:** Supports **Python**, **Java**, and **MATLAB** (via GNU Octave).
- **Test Types:** Program output, function return/output/signature, Git/GitLab/GitHub submission checks, and manual review.
- **Verification Stubs:** Auto-generates `correct.zip` and `wrong.zip` for pre-release testing.
- **Student Feedback:** Reports scores, expected vs. actual output, and [ACM ICPC](https://icpc.global/)-style statuses (`PASSED`, `COMPILE_ERROR`, `RUNTIME_ERROR`, `TIME_LIMIT_EXCEEDED`).
- **Local Runner & Docs:** Verify locally with `autograder-run` and optionally export `description.docx` via `--description`.

## Web Interface

Use the hosted version at https://autograder-gen.vercel.app/ or run it locally:

```bash
pip install autograder-gen
autograder-gen-web
```

## CLI

Install with `pip install autograder-gen`, then generate and test packages locally:

```bash
# Generate autograder.zip and stub ZIPs (stub_correct_answer.zip, stub_wrong_answer.zip, stub_compiler_error.zip, stub_correct_answer_wrong_location.zip)
autograder-gen lab/config.yaml

# Run solution/ and stub ZIPs locally against an autograder
autograder-run lab/config.yaml
```

Run `autograder-gen --help` or `autograder-run --help` for options (including batch directories and `--description`).

## Building from Source

For development setup, full CLI and batch usage, testing, deployment, and building distribution packages, see [BUILD.md](BUILD.md).

## Authors and Acknowledgements

- **Alan Guedes** - [@alanlivio](https://github.com/alanlivio): lead & maintainer (Department of Computer Science, University of Reading)
- **Giorgio Werberich Scur** - [@giorgioscur](https://github.com/giorgioscur): initial contributions

Originally funded by the University of Reading Teaching and Learning Enhancement Innovation Fund (TELIF) and used in routine teaching for programming coursework and practicals.

## License

Contributions are welcome and will be credited. This project is licensed under the [MIT License](LICENSE).  
The University of Reading retains rights of original contributions.
