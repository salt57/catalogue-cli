import os
from git import Repo
from typing import List

class VersionControl:
    def __init__(self, path: str):
        self.path = path
        self.repo = None

    def init(self):
        """Initialize a Git repository."""
        if not os.path.exists(os.path.join(self.path, '.git')):
            self.repo = Repo.init(self.path)
            if os.path.exists(os.path.join(self.path, 'manifest.jsonl')):
                self.repo.index.add(['manifest.jsonl'])
                self.repo.index.commit("Initial commit")
        else:
            self.repo = Repo(self.path)

    def commit(self, message: str):
        """Commit changes."""
        if self.repo and os.path.exists(os.path.join(self.path, 'manifest.jsonl')):
            self.repo.index.add(['manifest.jsonl'])
            self.repo.index.commit(message)

    def checkout(self, version: str):
        """Checkout a specific version."""
        if self.repo:
            self.repo.git.checkout(version)

    def get_history(self) -> List[str]:
        """Get commit history."""
        if self.repo:
            commits = []
            try:
                for commit in self.repo.iter_commits():
                    commits.append(f"{commit.hexsha[:8]} - {commit.message.strip()} ({commit.committed_datetime})")
            except ValueError:
                # Handle case where there are no commits
                return []
            return commits
        return []