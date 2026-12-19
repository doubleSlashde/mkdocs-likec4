import logging
import shutil
import subprocess
from pathlib import Path

from .parser import LikeC4Parser

log = logging.getLogger(f"mkdocs.plugins.{__name__}")


class WebComponentGenerator:
    """Generates LikeC4 web component JavaScript files."""

    ASSETS_DIR = "assets/mkdocs_likec4"

    @classmethod
    def get_viewer_path(cls, project: str | None) -> str:
        """Get the site-relative path for a project's LikeC4 viewer page."""
        if project is None:
            return f"{cls.ASSETS_DIR}/viewer/index.html"
        return f"{cls.ASSETS_DIR}/viewer_{project}/index.html".lower()

    @classmethod
    def get_script_path(cls, project: str | None) -> str:
        """Get the site-relative path for a project's web component JS file."""
        if project is None:
            return f"{cls.ASSETS_DIR}/likec4_views.js"
        return f"{cls.ASSETS_DIR}/likec4_views_{project}.js".lower()

    @classmethod
    def generate(
        cls,
        project_name: str | None,
        project_dir: str | None,
        build_dir: str,
        site_dir: Path,
        *,
        use_dot: bool = False,
    ) -> None:
        """Generate web component JS file for a LikeC4 project."""
        if project_name is not None and not LikeC4Parser.is_valid_identifier(
            project_name
        ):
            log.error(
                "mkdocs-likec4: Invalid project name '%s': must start with a letter "
                "and contain only letters, numbers, hyphens, and underscores",
                project_name,
            )
            return

        site_dir.joinpath(cls.ASSETS_DIR).mkdir(parents=True, exist_ok=True)
        dest_file = site_dir.joinpath(cls.get_script_path(project_name))

        project_path = (
            build_dir
            if project_name is None
            else str(Path(build_dir) / (project_dir or project_name))
        )
        log.info(
            "mkdocs-likec4: Generating web component for %s from %s",
            f"project '{project_name}'" if project_name else "default project",
            project_path,
        )

        npx = shutil.which("npx")
        if not npx:
            log.error(
                "mkdocs-likec4: 'npx' or 'likec4' command not found. "
                "Ensure Node.js and likec4 are installed."
            )
        cmd = [npx, "likec4", "codegen", "webcomponent"]
        if not use_dot:
            cmd.append("--no-use-dot")
        if project_name is not None:
            cmd.extend(["--webcomponent-prefix", project_name.lower()])
        cmd.extend([project_path, "-o", str(dest_file)])

        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError as e:
            log.error(
                "mkdocs-likec4: Failed to generate web component for project '%s': %s",
                project_name or "default",
                e,
            )
        except FileNotFoundError:
            log.error(
                "mkdocs-likec4: 'npx' or 'likec4' command not found. "
                "Ensure Node.js and likec4 are installed."
            )

    @classmethod
    def generate_viewer(
        cls,
        project_name: str | None,
        project_dir: str | None,
        build_dir: str,
        site_dir: Path,
        *,
        use_dot: bool = False,
    ) -> None:
        """Build the full LikeC4 viewer (static site) of a LikeC4 project.

        The viewer uses a relative base and hash history, so it works from any
        sub-path of the site.
        """
        if project_name is not None and not LikeC4Parser.is_valid_identifier(
            project_name
        ):
            log.error(
                "mkdocs-likec4: Invalid project name '%s': must start with a letter "
                "and contain only letters, numbers, hyphens, and underscores",
                project_name,
            )
            return

        dest_dir = site_dir.joinpath(cls.get_viewer_path(project_name)).parent
        project_path = (
            build_dir
            if project_name is None
            else str(Path(build_dir) / (project_dir or project_name))
        )

        log.info(
            "mkdocs-likec4: Building viewer for %s from %s",
            f"project '{project_name}'" if project_name else "default project",
            project_path,
        )

        npx = shutil.which("npx")
        if not npx:
            log.error(
                "mkdocs-likec4: 'npx' or 'likec4' command not found. "
                "Ensure Node.js and likec4 are installed."
            )
            return

        cmd = [
            npx,
            "likec4",
            "build",
            "--base",
            "./",
            "--use-hash-history",
            "--no-build-webcomponent",
        ]
        if not use_dot:
            cmd.append("--no-use-dot")
        cmd.extend(["-o", str(dest_dir), project_path])

        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError as e:
            log.error(
                "mkdocs-likec4: Failed to build viewer for project '%s': %s",
                project_name or "default",
                e,
            )
        except FileNotFoundError:
            log.error(
                "mkdocs-likec4: 'npx' or 'likec4' command not found. "
                "Ensure Node.js and likec4 are installed."
            )
