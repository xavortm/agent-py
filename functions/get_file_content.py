import os

from google.genai import types

import consts

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads the contents of a file if it's inside the working_directory (first param)",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to read.",
            ),
        },
    ),
)


def get_file_content(working_directory, file_path) -> str:
    content = ""

    try:
        working_dir = os.path.abspath(working_directory)
        full_path = os.path.join(working_dir, file_path)
        target_dir = os.path.normpath(full_path)

        if os.path.commonpath([working_dir, target_dir]) != working_dir:
            return f'Error: Cannot read "{target_dir}" as it is outside the permitted working directory'

        if not os.path.isfile(target_dir):
            return f'Error: File not found or is not a regular file: "{target_dir}"'

        with open(target_dir, "r") as f:
            content = f.read(consts.MAX_CHARS)
            if f.read(1):
                content += f'[...File "{target_dir}" truncated at {consts.MAX_CHARS} characters] '

    except Exception as e:
        print(f"Error in get_file_content(): {e}")

    return content
