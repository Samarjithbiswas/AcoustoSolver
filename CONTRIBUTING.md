# Contributing to AcoustoSolver

First off, thank you for considering contributing to AcoustoSolver! It's people like you that make AcoustoSolver such a powerful tool for discovering and researching acoustic metamaterials.

## 🧠 Code of Conduct

By participating in this project, you agree to abide by our Code of Conduct. We expect all contributors to maintain a welcoming, inclusive, and professional environment.

## 🛠️ Development Setup

To set up your local development environment:

1. **Fork the repository** on GitHub.
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/Samarjithbiswas/AcoustoSolver.git
   cd AcoustoSolver
   ```
3. **Install the development dependencies** (preferably in a virtual environment):
   If you have `make` installed:
   ```bash
   make install
   ```
   Or using pip directly:
   ```bash
   pip install -e ".[all]"
   ```

## 🧪 Testing

We use `pytest` for unit testing. Please ensure all tests pass before submitting a pull request.

To run the test suite:
```bash
make test
```
Or:
```bash
pytest tests/
```

We aim for high test coverage, particularly for the core computational physics implementations (`acoustosolver/core/`). If you are adding a new feature, please include corresponding unit tests.

## 🎨 Style Guide

AcoustoSolver strictly follows **PEP 8** standard with a few modern opinions. We use `ruff` to enforce styling and structure. 

To format your code automatically:
```bash
make format
```

All functions and classes must include **NumPy-style docstrings**. Types should be explicitly hinted using the built-in `typing` module where applicable.

## 🧑‍💻 Submitting a Pull Request

1. Create a new branch for your feature or bugfix (`git checkout -b feature/your-feature-name`).
2. Make your modifications.
3. Ensure the test suite passes (`make test`), and format the code (`make format`).
4. Commit your changes with descriptive messages: `git commit -m "feat: adding new nonlinear material to database"`.
5. Push your branch to GitHub (`git push origin feature/your-feature-name`).
6. Open a Pull Request from your branch to the `main` branch of the official repository.

## 📚 Adding a Material

If you are contributing a new material to the database, please update `acoustosolver/core/materials.py`. Ensure you cite the peer-reviewed paper or standard reference for the density and sound speed parameters in a comment above your addition.

Again, thank you for making AcoustoSolver a leading open-source package!
