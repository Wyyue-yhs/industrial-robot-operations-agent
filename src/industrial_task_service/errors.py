
class TaskError(Exception):
    """Base class for stable task application errors."""

class TaskNotFound(TaskError):
    """Requested task does not exist."""

class DuplicateTask(TaskError):
    """Task identifier already exists."""

class TaskConflict(TaskError):
    """Stored state conflicts with the requested transition."""

class RepositoryFailure(TaskError):
    """Unexpected infrastructure failure."""