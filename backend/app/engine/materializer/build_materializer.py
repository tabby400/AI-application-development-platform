import os
from typing import Dict, Any


# take all artifacts generated and turn into a folder that can be deployed
class BuildMaterializer:

    def materialize(
        self,
        *,
        assembled: Dict[str, Any],
        build_path: str,
    ) -> str:

        os.makedirs(build_path, exist_ok=True)

        artifacts = assembled.get("artifacts", {})

        ui = artifacts.get("ui", {}).get("files", {})
        backend = artifacts.get("backend", {}).get("files", {})
        database = artifacts.get("database", {}).get("files", {})

        # -------------------------------------------------
        # Write generated files
        # -------------------------------------------------
        self._write_files(build_path, ui)
        self._write_files(build_path, backend)
        self._write_files(build_path, database)

        # -------------------------------------------------
        # Generate Dockerfile
        # -------------------------------------------------
        self._write_dockerfile(build_path, assembled)

        return build_path


    # =====================================================
    # Supports BOTH dict and list formats
    # =====================================================
    def _write_files(self, root: str, files):

        if not files:
            return

        if isinstance(files, dict):
            iterable = files.items()

        elif isinstance(files, list):
            iterable = [
                (
                    f.get("path"),
                    f.get("content"),
                )
                for f in files
                if isinstance(f, dict)
            ]

        else:
            return


        for path, content in iterable:

            if not path or content is None:
                continue


            # ---------------------------------------------
            # Clean generated requirements
            # ---------------------------------------------
            if path == "requirements.txt":
                content = self._sanitize_requirements(content)


            full_path = os.path.join(root, path)


            os.makedirs(
                os.path.dirname(full_path),
                exist_ok=True,
            )


            with open(full_path, "w", encoding="utf-8") as f:
                f.write(content)



    # =====================================================
    # Remove invalid AI-generated dependencies
    # =====================================================
    def _sanitize_requirements(self, content: str) -> str:

        blocked_packages = [
            "pygmy-settings",
            "pymg",
        ]


        cleaned_lines = []

        for line in content.splitlines():

            package = line.strip().lower()

            if not package:
                continue


            if any(
                blocked in package
                for blocked in blocked_packages
            ):
                continue


            cleaned_lines.append(line)


        return "\n".join(cleaned_lines)



    # =====================================================
    # Dockerfile
    # =====================================================
    def _write_dockerfile(
        self,
        root: str,
        assembled: Dict[str, Any],
    ):

        port = assembled.get("env", {}).get("PORT", 8000)


        dockerfile = f"""
FROM python:3.11-slim

WORKDIR /app

COPY . .


# Install dependencies if provided,
# otherwise install minimum requirements
RUN if [ -f requirements.txt ]; then \\
        pip install --no-cache-dir -r requirements.txt; \\
    else \\
        pip install --no-cache-dir fastapi uvicorn; \\
    fi


ENV PORT={port}

EXPOSE {port}


CMD ["python", "app/main.py"]
"""


        dockerfile_path = os.path.join(
            root,
            "Dockerfile",
        )


        with open(
            dockerfile_path,
            "w",
            encoding="utf-8",
        ) as f:
            f.write(dockerfile.strip())


materializer = BuildMaterializer()