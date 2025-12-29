import os


def write_file(working_directory, file_path, content) -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        absolute_file_path = os.path.join(working_dir_abs, file_path)
        target_dir = os.path.normpath(absolute_file_path)

        # Finds the longest string from start in the path that matches (common ancestor)
        valid_target_dir = (
            os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        )

        if not valid_target_dir:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

        if os.path.isdir(file_path):
            return f'Error: Cannot write to "{file_path}" as it is a directory'

        # Ensure all directories parent of target_dir exist.
        os.makedirs(os.path.dirname(absolute_file_path), exist_ok=True)

        # Writes to the file. To check what is and how to work with "with".
        with open(file_path, "w") as file:
            file.write(content)

        return (
            f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
        )
    except Exception as e:
        return f"Error: {e}"
