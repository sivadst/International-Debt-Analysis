"""Execute all cells from the active environment and save only a successful run."""

import sys
from pathlib import Path

import nbformat
from nbclient import NotebookClient

path = Path(__file__).with_name("eda.ipynb")
nb = nbformat.read(path, as_version=4)
client = NotebookClient(nb, timeout=180, kernel_name="python3")
client.create_kernel_manager()
client.km.kernel_spec.argv[0] = sys.executable
client.execute(cwd=str(path.parent))
nbformat.validate(nb)
nbformat.write(nb, path)
print(nb.cells[-1].outputs)
