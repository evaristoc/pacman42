---
name: sk-docstring-pipeline-solo
description: Automates recursive PEP-257 docstring generation and QA moving files from src_source to src_final via src_validate.
---

You are about to execute the custom `docstring-pipeline-solo` skill. 
As a main agent and executer you have full access to built-in tools (["read", "write", "bash"]) to choose from.  DONT USE the `edit` tool as it is usually limited and error-prone. Tool calling should be openai- compliant.
You must execute these exact architectural steps sequentially, one file at a time, to process the codebase **The Sequential Chain Loop:** without inspecting ANY other folders (use RELATIVE PATH for the bash operations):

STEP 1. **Scan Phase:** Run EXACTLY the python script as `python .pi/scripts/verify_pipeline.py` using your bash capabilities. DONT INSPECT OTHER FOLDERS! Use the resulting report to verify which files are not having any modification yet. Don't ask for authorization and go to STEP 2.
STEP 2. **State Preservation:** (over)write a file with a list of the paths of the untreated files (status "Unprocessed") on `.pi/scripts/work_queue.json` as the current work queue and implement STEP 3 or STEP 4 as follows.
STEP 3. **read `.pi/scripts/work_queue.json`: if the first file of the list is either a __init__.py or an empty file:** copy that file without modification from 'src_source/[relative_path]/[target_file.py]' to 'src_final/[relative_path]/[target_file.py]'. Then read and follow from the start the instructions of the skill `/skill:sk-docstring-pipeline-solo`.
STEP 4. **read `.pi/scripts/work_queue.json`: if the next file to be treated is a python code:** read the file under the existing project root 'src_source/[relative_path]/[target_file.py]' using relative path. Rewrite the file applying PEP-257 compliant docstrings to class and defs. Write the raw valid Python file directly to 'src_final/[relative_path]/[modified_file.py]'. [modified_file.py] is same name as [target_file.py]. Read and follow the instructions of the skill `/skill:sk-docstring-pipeline-solo`. Otherwise respond with FAIL before jumping to STEP 5.
STEP 5. **Termination:** Have you exhausted the list of files, or an error was found? Then finish here and report a pipeline completion summary (what was achieved and what not and why). Otherwise read `/skill:sk-docstring-pipeline-solo` again.