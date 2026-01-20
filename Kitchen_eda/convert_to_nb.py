
import json
import os

def py_to_notebook(py_file, ipynb_file):
    if not os.path.exists(py_file):
        print(f"Skipping {py_file}, not found.")
        return

    with open(py_file, 'r', encoding='utf-8') as f:
        code = f.read()

    # Create a simple notebook structure with one cell containing the code
    notebook = {
        "cells": [
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    f"# {os.path.basename(ipynb_file).replace('.ipynb', '').replace('_', ' ')}\n",
                    "## Auto-generated from script"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": code.splitlines(keepends=True)
            }
        ],
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "codemirror_mode": {
                    "name": "ipython",
                    "version": 3
                },
                "file_extension": ".py",
                "mimetype": "text/x-python",
                "name": "python",
                "nbconvert_exporter": "python",
                "pygments_lexer": "ipython3",
                "version": "3.8.5"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 4
    }

    with open(ipynb_file, 'w', encoding='utf-8') as f:
        json.dump(notebook, f, indent=1)
    
    print(f"Created {ipynb_file}")

if __name__ == "__main__":
    py_to_notebook("1b_load_audit_improved.py", "01_Data_Loading_and_Audit.ipynb")
    py_to_notebook("2_eda_analysis.py", "02_Exploratory_Data_Analysis.ipynb")
