import os
import subprocess

from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Execute a Python file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to read.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="List of command-line arguments to pass to the script.",
                items=types.Schema(type=types.Type.STRING),
            ),
        },
    ),
)


def run_python_file(working_directory, file_path, args=None) -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        absolute_file_path = os.path.join(working_dir_abs, file_path)
        target_dir = os.path.normpath(absolute_file_path)

        # Finds the longest string from start in the path that matches (common ancestor)
        valid_target_dir = (
            os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        )

        if not file_path[-3:] == ".py":
            return f'Error: "{file_path}" is not a Python file'

        if not valid_target_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(absolute_file_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        command = ["python", absolute_file_path]

        if args:
            command.extend(args)

        completed_process = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=30,
            cwd=working_dir_abs,
        )

        if completed_process.returncode != 0:
            return f"Process exited with code {completed_process.returncode}"

        if None == completed_process.stdout or None == completed_process.stderr:
            return "No output produced"

        return f"STDOUT: {completed_process.stdout}\nSTDERR: {completed_process.stderr}"
    except Exception as e:
        return f"Error: executing Python file: {e}"
