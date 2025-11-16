import tempfile
import subprocess
import os

def check_with_clang(code, warning_level='-Wall'):
    with tempfile.NamedTemporaryFile(suffix=".c", delete=False, mode='w') as tmp:
        tmp.write(code)
        tmp_path = tmp.name

    # Compile command with sanitizers and debug flags
    cmd = [
        "clang",
        warning_level,
        "-fsanitize=address,undefined",
        "-fno-omit-frame-pointer",
        "-g",
        tmp_path,
        "-o", tmp_path + ".out"
    ]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        output = result.stderr.strip() or "✅ No syntax or semantic errors found."
    except Exception as e:
        output = f"Clang execution failed: {e}"
    finally:
        # Clean up
        os.remove(tmp_path)
        if os.path.exists(tmp_path + ".out"):
            os.remove(tmp_path + ".out")

    return output
