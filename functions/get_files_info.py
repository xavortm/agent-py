import os.path

from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory. Note, working directory is already set to `calculator`, so you don't have to set it again.",
            ),
        },
    ),
)


def get_files_info(working_directory, directory="."):
    working_dir_abs = os.path.abspath(working_directory)
    full_path = os.path.join(working_dir_abs, directory)
    target_dir = os.path.normpath(full_path)

    # Finds the longest string from start in the path that matches (common ancestor)
    valid_target_dir = (
        os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
    )

    if not valid_target_dir:
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

    if not os.path.isdir(target_dir):
        return f'Error: "{directory}" is not a directory'

    # List the directory items:
    files_info = []
    for file in os.listdir(target_dir):
        file_size = os.path.getsize(os.path.join(target_dir, file))
        is_dir = os.path.isdir(os.path.join(target_dir, file))
        files_info.append(f" - {file}: file_size={file_size} bytes, is_dir={is_dir}")

    return "\n".join(files_info)
