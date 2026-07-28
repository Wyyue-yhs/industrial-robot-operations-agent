from enum import Enum

class TaskStatus(str ,Enum):
    PENDING = 'PENDING'
    RUNNING = 'RUNNING'

status = TaskStatus.PENDING
status2=TaskStatus('PENDING')

if __name__ == '__main__':
    status = TaskStatus.PENDING
    status2=TaskStatus('PENDING')
    print(status)
    print(status2)
    print(status.value)
    print(status.name)
    print(status2 is TaskStatus.PENDING)