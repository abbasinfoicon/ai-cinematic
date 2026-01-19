"""
Project Manager Service
Manages project data and state.
"""

import json
import os
from typing import Dict, List, Optional

PROJECTS_FILE = "data/projects.json"


class ProjectManager:
    """Manages project storage and retrieval"""

    def __init__(self):
        os.makedirs("data", exist_ok=True)
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        """Ensure projects.json file exists"""
        if not os.path.exists(PROJECTS_FILE):
            with open(PROJECTS_FILE, "w") as f:
                json.dump([], f)

    async def get_all_projects(self) -> List[Dict]:
        """Get all projects"""
        with open(PROJECTS_FILE, "r") as f:
            return json.load(f)

    async def get_project(self, project_id: str) -> Optional[Dict]:
        """Get a specific project by ID"""
        projects = await self.get_all_projects()
        return next((p for p in projects if p["id"] == project_id), None)

    async def save_project(self, project: Dict):
        """Save or update a project"""
        projects = await self.get_all_projects()

        # Check if project exists
        existing_idx = next(
            (idx for idx, p in enumerate(projects) if p["id"] == project["id"]), None
        )

        if existing_idx is not None:
            projects[existing_idx] = project
        else:
            projects.append(project)

        with open(PROJECTS_FILE, "w") as f:
            json.dump(projects, f, indent=2)

    async def delete_project(self, project_id: str) -> bool:
        """Delete a project"""
        projects = await self.get_all_projects()
        original_count = len(projects)
        projects = [p for p in projects if p["id"] != project_id]

        if len(projects) < original_count:
            with open(PROJECTS_FILE, "w") as f:
                json.dump(projects, f, indent=2)
            return True
        return False
