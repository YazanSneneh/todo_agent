def format_current_task_context(task: dict) -> str:
    """Build a context string for the current task, if available."""

    current_task_context = f"""
    CURRENT TASK DATA:
    - Title: {task.get('title')}
    - Description: {task.get('description')}
    - Status: {task.get('status')}
    """
    return current_task_context
